"""Free narrator voices for the low-poly channel (Kokoro blends + pedalboard), made 12/22 as "Adam-like" options.
Deep American male, pitch near 120 Hz. Use: env $(python blender/voices.py A) python blender/assemble_episode.py ...
Picked by ear."""
import sys

PRESETS = {
    "A": dict(YL_VOICE="am_fenrir:0.6,am_onyx:0.4", YL_PITCH="-1.5", YL_SPEED="1.15", YL_DRIVE="6"),   # deep + gritty
    "B": dict(YL_VOICE="am_puck:0.5,am_echo:0.5", YL_PITCH="0", YL_SPEED="1.15", YL_DRIVE="4"),       # natural deep
    "C": dict(YL_VOICE="am_fenrir:0.5,am_puck:0.5", YL_PITCH="-2.5", YL_SPEED="1.12", YL_DRIVE="8"),  # lowest + roughest
}

if __name__ == "__main__":
    print(" ".join(f"{k}={v}" for k, v in PRESETS[sys.argv[1]].items()))
