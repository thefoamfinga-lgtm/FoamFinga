"""Settings for the Foam Finger Facts pipeline. Most can be overridden with environment variables."""
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("FFF_CACHE", ROOT / ".cache"))
OUT = Path(os.environ.get("FFF_OUT", ROOT / "out"))
HISTORY_FILE = ROOT / "history" / "posted.json"
ANALYTICS_FILE = ROOT / "history" / "analytics.csv"
FONTS = ROOT / "assets" / "fonts"
for p in (CACHE, OUT):
    p.mkdir(parents=True, exist_ok=True)


def env_flag(name, default):
    v = os.environ.get(name)
    return default if v is None else v.strip().lower() in ("1", "true", "yes", "on")


# --- behaviour switches ---------------------------------------------------
# REVIEW_MODE: upload as private (and send TikTok as a Buffer reminder) so you can check each video first.
# Off by default since 12/2/2026: videos publish on their own. Set the repo variable REVIEW_MODE=true to turn review back on.
REVIEW_MODE = env_flag("REVIEW_MODE", False)
DRY_RUN = env_flag("DRY_RUN", False)          # build the video but never upload
LABEL_SYNTHETIC = env_flag("LABEL_SYNTHETIC", True)

# --- channel / brand -------------------------------------------------------
CHANNEL_NAME = os.environ.get("CHANNEL_NAME", "Foam Finga")
# Light look for every video (12/2: the user wants off-white backgrounds and orange only as a single highlight).
BG, FG, MUTED, GRID, CARD = "#F2EFE8", "#15181F", "#6B6F78", "#DDD9D0", "#FFFFFF"
LINE, FADED, MARKER = "#CDC8BD", "#B9B4AA", "#FFE98A"   # panel borders, de-emphasized marks, highlighter behind key captions
ACCENT = os.environ.get("ACCENT", "#E2600B")   # the one highlight per scene (brand orange, deepened to read on white)
BRAND_ORANGE = "#FB720E"                       # the logo's orange

# --- catchphrases (added by code, never by the AI) ---------------------------
# Each line is (caption shown on screen, words spoken). Set repo variable CATCHPHRASES=off to drop them.
CATCHPHRASES = env_flag("CATCHPHRASES", True)
# Opens every video (before the hook): the "award". One opener is picked per video.
_GOES = ("goes to...", "goes to...")
CATCH_INTROS = [
    [("Today's Foam Finga", "Today's foam finger"), _GOES],
    [("The Foam Finga", "The foam finger"), _GOES],
    [("And the Foam Finga", "And the foam finger"), _GOES],
]
CATCH_INTRO = [("This week's Foam Finga", "This week's foam finger"), _GOES]   # the weekly episode
OPENER = False    # 12/4: the user asked to drop the "...Foam Finga goes to..." opener; videos start straight on the data
# Closer(s): one is picked per video. Add more lists here to rotate between them.
_FF = ("Facts get the Foam Finga.", "Facts get the foam finger.")
CATCH_OUTROS = [
    [_FF, ("The eye test?", "The eye test?"), ("Gets the middle one.", "Gets the middle one.")],
]

# --- voice (free, open-source Kokoro) ---------------------------------------
# VOICE_ACCENT=none (standard American, the default) or boston (drops r's: "pahk the cah").
VOICE_ACCENT = os.environ.get("VOICE_ACCENT", "none")
VOICE = os.environ.get("VOICE", "am_michael:0.6,am_fenrir:0.4")   # "voice 4": a blend
VOICE_SPEED = float(os.environ.get("VOICE_SPEED", "1.06"))
# "Studio polish" on the narration: low cut, warmth, presence, light compression, a touch of room.
VOICE_POLISH = os.environ.get("VOICE_POLISH",
    "highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=3,"
    "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aecho=0.8:0.6:28:0.06")
COMMA_PAUSE = float(os.environ.get("COMMA_PAUSE", "0.30"))         # seconds of silence at , ; :
SENTENCE_PAUSE = float(os.environ.get("SENTENCE_PAUSE", "0.45"))   # seconds of silence at . ! ?
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

# --- script writer ----------------------------------------------------------
# Uses Gemini's free tier if GEMINI_API_KEY is set; Claude if ANTHROPIC_API_KEY is set;
# otherwise (or if the AI output fails the fact check twice) a built-in template.
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "")     # blank = pick newest Flash model automatically
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")

# --- data -------------------------------------------------------------------
NFLVERSE = "https://github.com/nflverse/nflverse-data/releases/download/"
FIRST_SEASON = 1999


def current_season(now=None):
    now = now or datetime.now(timezone.utc)
    return now.year if now.month >= 8 else now.year - 1
