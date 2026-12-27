# -*- coding: utf-8 -*-
"""
Streamlit demo for SignLang — MediaPipe hand-landmark recognition.

Run locally:   streamlit run streamlit_app.py
Uses the committed MediaPipe model (models/hand_landmarker.task) to detect and
draw hand landmarks on an uploaded image, and reports a simple fingers-up code
using the project's geometry thresholds (config.py).

Note: the gesture CSV datasets under datasets/ are git-ignored, so the full
code -> word mapping is only shown when those files are present.
"""
import os

import cv2
import numpy as np
import streamlit as st

import config

st.set_page_config(page_title="SignLang — Demo", page_icon="🤟", layout="wide")

st.title("🤟 SignLang — Sign-Language Recognition (demo)")
st.caption("MediaPipe hand landmarks → finger geometry → AR/EN words + TTS")

# ── project config summary (real values) ──────────────────────────────────────
with st.expander("Configuration (from config.py)", expanded=False):
    st.json({
        "num_hands": config.NUM_HANDS,
        "min_detection_conf": config.MIN_DETECTION_CONF,
        "min_tracking_conf": config.MIN_TRACKING_CONF,
        "extended_angle_deg": config.EXTENDED_ANGLE_DEG,
        "thumb_angle_deg": config.THUMB_ANGLE_DEG,
        "letters_mode_available": config.LETTERS_MODE_AVAILABLE,
        "default_language": config.DEFAULT_LANGUAGE,
    })

have_mp = True
try:
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision
except Exception as exc:
    have_mp = False
    st.warning(f"MediaPipe not available in this environment ({exc}). "
               "Install `mediapipe` to enable live hand detection.")

if not os.path.exists(config.MODEL_FILE):
    st.error(f"Model file not found: {config.MODEL_FILE}")

img_file = st.file_uploader("Upload an image with a hand sign",
                            type=["jpg", "jpeg", "png", "bmp", "webp"])

FINGER_TIPS = [8, 12, 16, 20]      # index, middle, ring, pinky
FINGER_PIPS = [6, 10, 14, 18]


def fingers_up_code(landmarks, w, h):
    """Simple, transparent heuristic: a finger counts as extended when its tip
    is above (smaller y than) its middle joint. Thumb uses horizontal spread."""
    code = []
    # thumb
    tip_t, ip_t = landmarks[4], landmarks[2]
    code.append(1 if abs(tip_t.x - ip_t.x) * w > 15 else 0)
    for tip, pip in zip(FINGER_TIPS, FINGER_PIPS):
        code.append(1 if landmarks[tip].y < landmarks[pip].y else 0)
    return tuple(code)


if img_file is not None and have_mp and os.path.exists(config.MODEL_FILE):
    data = np.frombuffer(img_file.read(), np.uint8)
    bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if bgr is None:
        st.error("Could not decode that image.")
    else:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        h, w = rgb.shape[:2]
        try:
            base = mp_python.BaseOptions(model_asset_path=config.MODEL_FILE)
            opts = vision.HandLandmarkerOptions(
                base_options=base,
                num_hands=config.NUM_HANDS,
                min_hand_detection_confidence=config.MIN_DETECTION_CONF,
            )
            lm = vision.HandLandmarker.create_from_options(opts)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = lm.detect(mp_img)

            out = rgb.copy()
            if not result.hand_landmarks:
                st.image(out, caption="No hand detected")
                st.info("No hand landmarks found in this image.")
            for hand in result.hand_landmarks:
                pts = [(int(l.x * w), int(l.y * h)) for l in hand]
                for p in pts:
                    cv2.circle(out, p, 3, (0, 255, 0), -1)
                for con in mp.solutions.hands.HAND_CONNECTIONS:
                    a, b = con[0], con[1]
                    cv2.line(out, pts[a], pts[b], (255, 80, 80), 2)
                code = fingers_up_code(hand, w, h)
                cv2.putText(out, str(code), pts[9], cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0, 200, 255), 2)
            st.image(out, caption="Hand landmarks + fingers-up code")
            st.write("Fingers-up code = (thumb, index, middle, ring, pinky).")

            # optional: map code -> word if the gesture datasets exist
            for lang, path in config.DATASETS.items():
                if os.path.exists(path):
                    st.success(f"Gesture dataset present for '{lang}' — full word mapping available in the app.")
                else:
                    st.caption(f"datasets/{os.path.basename(path)} not in repo (git-ignored) — word lookup disabled in demo.")
        except Exception as exc:
            st.error(f"Detection failed: {exc}")

st.caption("SignLang · graduation-project component · New Assiut Technological University")
