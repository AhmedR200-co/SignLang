"""Central configuration for the sign-language project."""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "datasets")
MODEL_FILE = os.path.join(HERE, "models", "hand_landmarker.task")
LOG_DIR = os.path.join(HERE, "logs")

# ── camera ───────────────────────────────────────────────────────────────────
CAMERA_INDEX = 0
FRAME_W, FRAME_H = 640, 480

# ── hand model ───────────────────────────────────────────────────────────────
NUM_HANDS = 2
MIN_DETECTION_CONF = 0.6
MIN_TRACKING_CONF = 0.5

# A gesture is only announced once the same code has been held this long,
# which stops a wave of the hand from firing every intermediate combination.
HOLD_FRAMES = 4
HOLD_SECONDS = 0.45
SPEAK_COOLDOWN = 1.8          # seconds between repeats of the same word

# ── fingers-up geometry ──────────────────────────────────────────────────────
# An angle at a finger's middle joint above this = the finger is straight.
EXTENDED_ANGLE_DEG = 150.0
# Thumb needs a wider gate: it rotates sideways instead of bending up.
THUMB_ANGLE_DEG = 120.0

# ── goodbye wave ─────────────────────────────────────────────────────────────
MOTION_WINDOW = 25
MOTION_MIN_PX = 100

# ── datasets ─────────────────────────────────────────────────────────────────
# Only WORD sets exist on this machine. The letter files were missing/empty,
# so letters mode is switched off rather than silently showing nothing.
DATASETS = {
    "ar": os.path.join(DATA_DIR, "dataset_ar_words.csv"),
    "en": os.path.join(DATA_DIR, "dataset_en_words.csv"),
}
LETTERS_MODE_AVAILABLE = False

DEFAULT_LANGUAGE = "ar"

# ── speech ───────────────────────────────────────────────────────────────────
TTS_LANG = {"ar": "ar", "en": "en"}
GTTS_TIMEOUT = 6.0            # seconds to decide whether the internet is usable
