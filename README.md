# SignLang

Sign-language recognition module built on **MediaPipe Hands** (`hand_landmarker.task`).
It maps finger-extended geometry to gesture codes and announces the matching word
(Arabic / English) with text-to-speech.

> This is a graduation-project component. It currently contains the configuration
> and gesture-mapping layers; the live camera loop and the `datasets/` CSVs are not
> part of this repository.

## Layout

- `config.py` — central settings: camera, hand-detection thresholds, hold/cooldown
  timing, finger-angle gates, dataset paths, language/TTS options.
- `gestures.py` — `GestureMap`: loads gesture CSVs and keeps **all** labels per code
  (so conflicting gestures are surfaced instead of silently overwritten).
- `models/hand_landmarker.task` — MediaPipe hand-landmarker model.

## Notes

- `LETTERS_MODE_AVAILABLE = False` — letter datasets were missing/empty, so letters
  mode is disabled rather than shown as blank.
- Heavy/local folders (`.venv/`, `datasets/`, `logs/`) are git-ignored.
