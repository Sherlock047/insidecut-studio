# ◉ InsideCut Studio — Open Source

**One script in. One Short out.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Node 18+](https://img.shields.io/badge/Node-18%2B-green.svg)](https://nodejs.org/)
[![Runs locally](https://img.shields.io/badge/Runs-100%25%20locally-brightgreen.svg)](#quick-start)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-ff69b4.svg)](CONTRIBUTING.md)

A free, lightweight maker for animated YouTube Shorts. Write a script, pick
a voice (or record your own), and InsideCut renders a 1080×1920 MP4 with
word-synced captions, 2D/3D cutaway animation, background music, sound
effects, and a ready-to-paste title, description and hashtags — all on your
own computer. No account, no cloud render queue, no API key.

<p align="center">
  <img src="docs/assets/demo.gif" alt="A Short rendered with InsideCut Studio — pressure-cooker cutaway with HUD numbers and word-by-word captions" width="216">
</p>

<p align="center"><em>A real render: cutaway animation, HUD proof numbers, and captions that pop word by word.</em></p>

![InsideCut Studio — dark theme](docs/assets/app-dark.png)

| Light theme | Why creators use it |
|---|---|
| ![InsideCut Studio — light theme](docs/assets/app-light.png) | Faceless channels live or die on pace. InsideCut keeps the whole loop — script, voice, captions, animation, mix, metadata — in one local app, so a Short takes minutes, not an evening of tab-switching. |

## ✨ Features

- **Script to Short in one pass** — narration, captions, animation, audio
  mix and metadata from a single form (or a JSON job file).
- **Your own voice, no face needed** — record in the browser or upload
  audio; Whisper times every word so captions stay in sync, keeping your
  script's spelling.
- **AI voices** — Hindi and English neural voices via Edge TTS (online,
  free, no API key), plus optional offline Kokoro/Piper Hindi voices
  (see [`models/README.md`](models/README.md)).
- **Roman Hinglish support** — Hindi voices automatically speak a
  Devanagari conversion while captions keep your Roman spelling.
- **"What happens inside?" animation** — Three.js 3D cutaway scenes (jet
  engine, pressure cooker, rocket) with HUD labels and proof numbers, plus a
  2D kinetic-typography style that fits any topic.
- **Word-by-word captions** — animated pop-in captions in the lower-third
  safe area, synced to the voice, never static.
- **Music + SFX** — synthesized background pad and whoosh/thud/chime
  effects, ducked under the voice, loudness-normalized to −14 LUFS.
- **Metadata pack** — short title, description, hashtags and a
  pinned-comment question generated with every render.
- **Creator-friendly UI** — dark/light themes, sample scripts, live
  word/duration stats, Ctrl+Enter to generate, phone-frame preview.

> Rendered videos include a small "Made with InsideCut" watermark.
> This repository is the open-source basic maker; it does not include any
> hosted service, accounts or payments.

## 🚀 Quick start

### You need (one-time installs)

1. **Python 3.10+** — [python.org](https://www.python.org/) (on Windows,
   tick "Add to PATH")
2. **Node.js 18+** — [nodejs.org](https://nodejs.org/)
3. **ffmpeg** — Windows: `winget install ffmpeg` · macOS:
   `brew install ffmpeg` · Linux: `sudo apt install ffmpeg`
4. **Chrome or Edge** — already on most computers (used for rendering)

### Run it

```bash
git clone https://github.com/Sherlock047/insidecut-studio.git
cd insidecut-studio
```

**Windows:** double-click `start.bat`

**macOS / Linux:**

```bash
./start.sh
```

The first run creates a virtual environment and installs dependencies
(2–3 minutes). Then open **http://127.0.0.1:8765**, write a script, pick a
voice and style, and press **Generate Short**. Finished MP4s land in
`output/`.

### Your first Short in 60 seconds

1. Pick a sample chip (Jet engine / Pressure cooker / Rocket / 2D kinetic)
   or paste your own script — one line = one beat.
2. Choose a voice: an AI voice, or **your own recording** (mic or upload).
3. Pick an animation style and press **Generate Short** (Ctrl+Enter).
4. Download the MP4 and copy the title, description and hashtags.

### Command line (no UI)

```bash
.venv/bin/python pipeline.py examples/jet-engine.json   # macOS/Linux
.venv\Scripts\python pipeline.py examples\jet-engine.json   # Windows
```

Running `pipeline.py` with no arguments renders the built-in demo job.

## 🧠 How it works

| Piece | Tech |
|---|---|
| Web app | Python standard library only — no Flask, no build step |
| AI voice | Edge TTS (online) · Kokoro / Piper (offline, optional models) |
| Your voice | Browser recording / upload → faster-whisper word timestamps |
| Captions | Word boundaries or Whisper timing, script-spelling alignment |
| Animation | Three.js cutaway scenes + 2D canvas kinetic typography |
| Rendering | Headless Chrome frames → ffmpeg, 1080×1920 MP4 |
| Audio | Synthesized BGM/SFX, sidechain-ducked, −14 LUFS |

```
app.py              Local web server (stdlib only)
pipeline.py         Script -> voice -> captions -> render -> metadata
static/index.html   App UI (dark/light)
scenes/scene.html   Three.js + 2D animation renderer
tools/render.mjs    Headless Chrome frame renderer
tools/align.py      Caption timing fallback (speech-energy alignment)
examples/           Sample job JSON files
output/             Your rendered MP4s
models/             Optional offline voice models (not in git)
docs/assets/        README screenshots and demo GIF
```

## 🗺️ Roadmap

- [ ] More 3D cutaway kits (lift, dam, volcano, human body)
- [ ] One-click `.exe` installer for Windows
- [ ] Caption style presets and custom fonts
- [ ] Hook scoring and title variants in the free maker
- [ ] Batch rendering from a folder of scripts
- [ ] Community scene gallery

Ideas and votes are welcome in
[Issues](https://github.com/Sherlock047/insidecut-studio/issues).

## ⚠️ Honest notes

- Edge TTS needs internet. Your-voice mode and offline voices work without
  it.
- Whisper downloads its model on first use (~75–250 MB depending on size).
- The 3D subjects are stylized low-poly scenes, built for speed and
  clarity — not photoreal renders.
- A ~30 s Short takes roughly 1–2 minutes to render on a typical PC at
  24 fps. The 720p option is faster.
- Want a new 3D subject? Copy a kit in `scenes/scene.html` and make it
  yours. The 2D kinetic style already works for any topic.

## 🤝 Contributing

Issues and pull requests are welcome — new scenes, voices, caption styles
and bug fixes especially. New here? A sample script, a scene kit or a docs
fix is a great first PR. See [CONTRIBUTING.md](CONTRIBUTING.md).

If InsideCut saves you time, a ⭐ on the repo helps other creators find it.

## 📄 License

[MIT](LICENSE) — free to use, modify and share. If you make something with
it, a link back is appreciated but not required.
