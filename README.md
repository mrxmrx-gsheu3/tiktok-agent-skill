<div align="center">

<img src="./assets/banner.jpg" alt="tiktok-agent-skill banner" width="100%" />

# tiktok-agent-skill

**Universal AI agent skill to analyze TikTok videos, full profiles, captions, stats, keyframes & audio — across every AI assistant.**

[English](./README.md) · [العربية](./README.ar.md)

[![GitHub Stars](https://img.shields.io/github/stars/mrxmrx-gsheu3/tiktok-agent-skill?style=for-the-badge&color=25F4EE&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/mrxmrx-gsheu3/tiktok-agent-skill?style=for-the-badge&color=FE2C55&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/network/members)
[![License: MIT](https://img.shields.io/badge/License-MIT-white?style=for-the-badge&labelColor=09090B)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=09090B)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-25F4EE?style=for-the-badge&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/pulls)

<br/>

![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?style=flat-square&logo=anthropic&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_CLI-4285F4?style=flat-square&logo=googlegemini&logoColor=white)
![Cursor](https://img.shields.io/badge/Cursor-000000?style=flat-square&logo=cursor&logoColor=white)
![Codex](https://img.shields.io/badge/OpenAI_Codex-10A37F?style=flat-square&logo=openai&logoColor=white)
![Windsurf](https://img.shields.io/badge/Windsurf-09B6A2?style=flat-square)
![GitHub Copilot](https://img.shields.io/badge/GitHub_Copilot-181717?style=flat-square&logo=githubcopilot&logoColor=white)
![Termux](https://img.shields.io/badge/Termux_Android-000000?style=flat-square&logo=android&logoColor=3DDC84)

</div>

---

## Why `tiktok-agent-skill`?

Most AI agents can't open a TikTok link, inspect the actual video frames, read the spoken audio, or pull full creator metrics. **`tiktok-agent-skill`** solves that in one drop-in package:

- **Full Video Vision (`video_vision.py`)** — Downloads the no-watermark video, extracts evenly spaced keyframes across the entire timeline, merges them into a single timestamped `storyboard.jpg` contact sheet, and transcribes speech with Whisper so **any** multimodal AI sees and hears the entire clip.
- **Complete Metadata & Profile (`tiktok_tool.py`)** — Resolves short links (`vt.tiktok.com`, `vm.tiktok.com`), grabs captions, duration, publish date, region, views/likes/comments/shares/saves, music info, slideshow images, and the creator's full public profile + recent posts as clean JSON.
- **Dual Mode** — Runs non-interactively (`--url ... --json`) for AI agents **and** keeps a full interactive Termux / terminal downloader UI.
- **Works Everywhere** — Ships with ready-made configurations for `SKILL.md`, `AGENTS.md`, Cursor `.mdc`, Windsurf rules, GitHub Copilot instructions, plus one-line installers for macOS, Linux, Termux, and Windows.

---

## How It Works

<p align="center">
  <img src="./assets/architecture.jpg" alt="tiktok-agent-skill architecture pipeline" width="100%" />
</p>

## Live Preview

<p align="center">
  <img src="./assets/preview.jpg" alt="tiktok-agent-skill analysis preview" width="100%" />
</p>

---

## Quick Install (Click the Copy Button on Any Block)

### Universal — Skills CLI (`npx`)
Works with Claude Code, Gemini CLI, Codex, Cursor, OpenCode, and more:

```bash
npx skills add mrxmrx-gsheu3/tiktok-agent-skill
```

### All AI Agents at Once (Linux / macOS / WSL)

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git && cd tiktok-agent-skill && bash install.sh --all
```

### Windows (PowerShell)

```powershell
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git; cd tiktok-agent-skill; powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target all
```

---

## Install Per AI Assistant

### Claude Code

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.claude/skills/tiktok-agent-skill && pip install -r ~/.claude/skills/tiktok-agent-skill/requirements.txt
```

### Gemini CLI / Gemini Agents

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.gemini/skills/tiktok-agent-skill && pip install -r ~/.gemini/skills/tiktok-agent-skill/requirements.txt
```

### OpenAI Codex CLI

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.codex/skills/tiktok-agent-skill && pip install -r ~/.codex/skills/tiktok-agent-skill/requirements.txt
```

### Cursor (Project Rule + Skill)

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --cursor
```

### Windsurf

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --windsurf
```

### GitHub Copilot

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --copilot
```

### OpenCode

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.config/opencode/skills/tiktok-agent-skill && pip install -r ~/.config/opencode/skills/tiktok-agent-skill/requirements.txt
```

### Termux (Android)

```bash
pkg update -y && pkg install -y python git ffmpeg && git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git && cd tiktok-agent-skill && pip install -r requirements.txt && python3 scripts/tiktok_tool.py
```

### Cloud Chat Apps (Gemini App / ChatGPT Web)
Cloud chat apps block `git clone` and `pip install` inside their sandbox. Download this repository as a **ZIP** (or upload `SKILL.md` directly to your assistant's Skills / Knowledge section). When local execution isn't available, the skill automatically switches to **Mode 2 (Web Search Fallback)** so the assistant uses its built-in web/Google search to look up public details about the TikTok video, link, and `@username` instead of stopping.

---

## Optional: Enable Full Video Frames & Speech Transcript

To let AI agents extract video keyframes and transcribe spoken words locally:

**macOS:**
```bash
brew install ffmpeg && pip install faster-whisper
```

**Ubuntu / Debian / WSL:**
```bash
sudo apt update && sudo apt install -y ffmpeg && pip install faster-whisper
```

**Windows (PowerShell):**
```powershell
winget install Gyan.FFmpeg && pip install faster-whisper
```

**Backup downloader (optional):**
```bash
pip install yt-dlp
```

---

## Direct CLI Usage

Analyze a video + full creator profile + recent posts as JSON:
```bash
python3 scripts/tiktok_tool.py --url "https://vt.tiktok.com/XXXXXXXX/" --posts 5 --json
```

Inspect a creator account by `@username`:
```bash
python3 scripts/tiktok_tool.py --user "@tiktok" --posts 10 --json
```

Download video, extract 12 evenly spaced keyframes, build `storyboard.jpg`, and transcribe audio:
```bash
python3 scripts/video_vision.py --url "https://vt.tiktok.com/XXXXXXXX/" --frames 12 --out ./tiktok_analysis --json
```

Download no-watermark HD video or MP3 audio only:
```bash
python3 scripts/tiktok_tool.py --url "https://vt.tiktok.com/XXXXXXXX/" --download-video --download-audio --out ./downloads --json
```

Launch interactive Termux / terminal mode:
```bash
python3 scripts/tiktok_tool.py
```

---

## Features Matrix

| Feature | `tiktok_tool.py` | `video_vision.py` |
| --- | :---: | :---: |
| Resolve short links (`vt.tiktok.com`, `vm.tiktok.com`) | ✅ | ✅ |
| Caption, hashtags, duration, region, publish date | ✅ | ✅ |
| Views, likes, comments, shares, saves, music track | ✅ | ✅ |
| Full creator profile + bio + account age (API / Snowflake est.) | ✅ | ✅ |
| Recent posts listing (`--posts N`) | ✅ | — |
| No-watermark HD/SD video, MP3 & slideshow download | ✅ | ✅ |
| Interactive Termux UI + Batch mode | ✅ | — |
| `ffprobe` codec, resolution & FPS inspection | — | ✅ |
| Adaptive keyframe extraction + `storyboard.jpg` contact sheet | — | ✅ |
| Local speech-to-text transcript (`faster-whisper` / `whisper`) | — | ✅ |
| Clean JSON output for AI agents & APIs (Flask / FastAPI) | ✅ | ✅ |

---

## Repository Structure

```text
tiktok-agent-skill/
├── assets/
│   ├── banner.jpg
│   ├── architecture.jpg
│   └── preview.jpg
├── scripts/
│   ├── tiktok_tool.py       # Metadata, profile, recent posts & downloader (CLI + Termux UI)
│   └── video_vision.py      # Full-video keyframes, storyboard grid & Whisper transcript
├── .cursor/rules/           # Cursor rule (.mdc)
├── .windsurf/rules/         # Windsurf rule
├── .github/                 # GitHub Copilot instructions
├── SKILL.md                 # Universal Agent Skill spec
├── AGENTS.md                # Codex / Cline / Roo Code / universal agent instructions
├── install.sh               # Linux / macOS / Termux / WSL installer
├── install.ps1              # Windows PowerShell installer
├── requirements.txt
└── LICENSE                  # MIT
```

---

## Contributing & Support

If `tiktok-agent-skill` saves you time or helps your AI agents understand TikTok videos better, **please give it a star ⭐ on GitHub** — it helps more developers discover the project!

Pull requests, bug reports, and feature ideas are always welcome in [Issues](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/issues).

---

## Disclaimer

This tool only reads publicly available TikTok data and is intended for research, content analysis, and personal archival. Please respect TikTok's Terms of Service and creator copyrights.

<div align="center">
  <sub>Made with ❤️ by <a href="https://github.com/mrxmrx-gsheu3">mrxmrx-gsheu3</a> · Licensed under MIT</sub>
</div>
