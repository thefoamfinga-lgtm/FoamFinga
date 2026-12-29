"""Join frames + narration + background music into an MP4 with ffmpeg.

Music: tracks in assets/music (already loudness-matched at -20 LUFS). Shorts get one track (looped if needed, often
starting partway into long tracks); long videos get several tracks crossfaded together. The music ducks under the
voice automatically (sidechain compression) and comes back up in the pauses. The chosen tracks are returned as
credits for the description."""
import math, random, subprocess
from . import config as C
import os

MUSIC_DIR = C.ROOT / "assets" / "music"
MUSIC_VOLUME = float(os.environ.get("MUSIC_VOLUME", "1.3"))    # bed gain before ducking (raise for louder music)
XFADE = 3.0


def tracks():
    return sorted(p for ext in ("*.m4a", "*.mp3", "*.wav") for p in MUSIC_DIR.glob(ext))


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def credit(path):
    artist, _, title = path.stem.partition(" - ")
    return f"{artist} – {title}" if title else path.stem


def music_bed(length, seed, out_wav):
    """Write a music bed exactly `length` seconds long. Returns the credits, or [] if there's no music."""
    tr = tracks()
    if not tr:
        return []
    r = random.Random(seed)
    order = tr[:]
    r.shuffle(order)
    fade = f"atrim=0:{length:.3f},afade=t=in:d=0.4,afade=t=out:st={max(0, length - 2.5):.3f}:d=2.5"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if length <= 150:                                   # a Short: one track
        t = order[0]
        d = duration(t)
        start = r.uniform(15, d - length - 10) if d > 3 * length else 0.0   # long tracks: start somewhere inside
        cmd += ["-ss", f"{start:.2f}", "-stream_loop", "-1", "-i", str(t), "-af", fade]
        used = [t]
    else:                                               # a long video: crossfade tracks until it's covered
        used, total = [], 0.0
        while total < length + 1:
            for t in order:
                d = duration(t)
                reps = max(1, math.ceil(60 / d)) if "loop" in t.stem.lower() else 1   # short loops repeat seamlessly
                cmd += ["-stream_loop", str(reps - 1), "-i", str(t)]
                total += d * reps - (XFADE if used else 0)
                used.append(t)
                if total >= length + 1:
                    break
        if len(used) == 1:
            cmd += ["-af", fade]
        else:
            chain, last = [], "[0:a]"
            for i in range(1, len(used)):
                lab = f"[x{i}]"
                chain.append(f"{last}[{i}:a]acrossfade=d={XFADE}:c1=tri:c2=tri{lab}")
                last = lab
            chain.append(f"{last}{fade}[out]")
            cmd += ["-filter_complex", ";".join(chain), "-map", "[out]"]
    cmd += ["-ar", "48000", "-ac", "2", str(out_wav)]
    subprocess.run(cmd, check=True)
    seen = []
    for t in used:
        if credit(t) not in seen:
            seen.append(credit(t))
    return seen


def mix_audio(vo_wav, length, seed, out_wav):
    """Polished voice + ducked music bed, loudness-normalized, exactly `length` seconds. Returns music credits."""
    bed = out_wav.with_name("music_bed.wav")
    credits = music_bed(length, seed, bed)
    if credits:
        # voice is normalized on its own first; the music then sits at a fixed level under it: about 11 dB down while
        # he's talking (light 2:1 ducking) and 6 dB down in pauses. Normalizing the whole mix instead would pump the
        # music up in every pause.
        fc = (f"[0:a]{C.VOICE_POLISH},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={length:.3f},asplit=2[vo][sc];"
              f"[1:a]volume={MUSIC_VOLUME}[m];"
              f"[m][sc]sidechaincompress=threshold=0.1:ratio=2:attack=10:release=500[md];"
              f"[vo][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo_wav), "-i", str(bed), "-filter_complex", fc, "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(vo_wav),
               "-af", f"{C.VOICE_POLISH},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={length:.3f}"]
    subprocess.run(cmd + ["-ar", "48000", "-t", f"{length:.3f}", str(out_wav)], check=True)
    bed.unlink(missing_ok=True)
    return credits


def build(frames_dir, vo_wav, out_mp4, fps=30, seed=None):
    """Shorts: frames + audio. Returns the music credits."""
    n = len(list(frames_dir.glob("f*.png")))
    mix = out_mp4.with_name("mix.wav")
    credits = mix_audio(vo_wav, n / fps, seed, mix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames_dir / "f%05d.png"), "-i", str(mix),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out_mp4)], check=True)
    mix.unlink(missing_ok=True)
    return credits


def mux(video, vo_wav, out_mp4, seed=None):
    """Long videos: add audio to an already-encoded silent video without re-encoding it. Returns the music credits."""
    mix = out_mp4.with_name("mix.wav")
    credits = mix_audio(vo_wav, duration(video), seed, mix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(mix), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_mp4)], check=True)
    mix.unlink(missing_ok=True)
    return credits
