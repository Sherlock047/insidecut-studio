# Offline voice models (optional)

The app works out of the box with Edge TTS voices (internet, no key) and with
your own recorded voice. For fully offline AI voices, download model files
into this folder:

- **Kokoro Hindi** — `kokoro-v1.0.onnx` + `voices-v1.0.bin`
  from the `thewh1teagle/kokoro-onnx` GitHub releases (~354 MB total).
- **Piper Hindi** — `hi_IN-pratham-medium.onnx` (+ `.json`) and/or
  `hi_IN-priyamvada-medium.onnx` (+ `.json`)
  from Hugging Face `rhasspy/piper-voices` under `hi/hi_IN` (~63 MB each).

Model files are git-ignored on purpose — they are large and have their own
upstream licenses. Check those licenses before redistributing them.
