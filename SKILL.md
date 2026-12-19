---
name: tiktok-agent-skill
description: Analyze any TikTok video URL, slideshow, or profile (@username) end-to-end. Runs tiktok_tool.py to fetch full video metadata, caption, stats, music, region, creation timestamp, and complete creator profile, then runs video_vision.py to download the no-watermark video, extract keyframes + a storyboard contact sheet, and transcribe the full audio so the AI sees and understands the entire video. Includes an automatic web-search fallback for cloud chat assistants without local shell/network access.
---

# TikTok Agent Skill

Use this skill whenever the user sends a **TikTok video link** (`tiktok.com/@.../video/...`, `vt.tiktok.com/...`, `vm.tiktok.com/...`, `/photo/...`), a **TikTok profile link**, or a **`@username`** and wants it analyzed, summarized, inspected, or downloaded.

## Mode 1 — Local Agent / Terminal Environment (Full Power)

When you have shell/Python and internet access (Claude Code, Gemini CLI, Codex CLI, Cursor, Windsurf, OpenCode, Termux, WSL), always run **both scripts** for a TikTok video URL:

### Step 1 — Metadata & Full Account Profile (`tiktok_tool.py`)
```bash
python3 scripts/tiktok_tool.py --url "<TIKTOK_URL>" --posts 5 --json
```
For a profile URL or `@username` only:
```bash
python3 scripts/tiktok_tool.py --user "@<USERNAME>" --posts 10 --json
```

### Step 2 — Full Video Visuals & Audio Transcript (`video_vision.py`)
```bash
python3 scripts/video_vision.py --url "<TIKTOK_URL>" --frames 12 --out ./tiktok_analysis --json
```
(For very long videos, increase `--frames` up to `24`. If speech transcription isn't needed, pass `--no-transcript`.)

### Step 3 — Inspect Every Frame & Present a Structured Report
1. **Open and visually inspect** `storyboard.jpg` and key individual images inside `frames/` (if your environment supports image viewing) so you genuinely *see* the entire video from start to finish.
2. Read the full **audio transcript** from `analysis.json` (`transcript.text` and timestamped `transcript.segments`).
3. Combine visual findings + spoken words + metadata into a clean, concise answer covering:
   - **Video Summary**: Hook, scene-by-scene progression, on-screen text/actions, and conclusion.
   - **Audio / Speech**: Key spoken quotes or full summary (in the user's language).
   - **Video Stats & Details**: Caption, hashtags, duration, publish date, region, views, likes, comments, shares, saves, audio track.
   - **Creator Profile**: Display name, `@username`, verified/private status, followers, following, total likes, video count, bio, account age (mark Snowflake-derived dates as *estimated*), and highlights from recent posts.
   - **Download / File Paths**: Report saved media or JSON paths if requested.

## Mode 2 — Cloud / No-Terminal Fallback (Web Search Mode)

If you are running inside a cloud chat interface where `git clone`, `pip install`, direct Python network access, or local video downloads are unavailable:

1. **Use your built-in web search / browsing tools** (e.g., Google Search / web fetch) to gather public information about:
   - The exact TikTok video URL, video ID, and short link redirect mentions
   - The creator's `@username`, display name, bio, public follower/engagement stats, and related public profiles/pages
   - Captions, hashtags, news/articles, YouTube/Instagram mirrors, or cached snippets mentioning that video or creator
2. **Stay strictly truthful**: Clearly state which facts came from web search results vs. what could not be inspected (e.g., private video frames or full spoken audio when the video file cannot be downloaded in this environment).
3. Never fabricate views, follower counts, quotes, or visual details not present in retrieved outputs.
4. Briefly note that running `tiktok_tool.py` and `video_vision.py` locally (Claude Code, Gemini CLI, Codex, Cursor, or Termux) unlocks full no-watermark download, keyframes, `storyboard.jpg`, and Whisper audio transcription.

## Error & Dependency Handling
- If `tiktok_tool.py` returns an error for a private or deleted video, report the exact reason clearly without inventing details.
- If `ffmpeg` is missing, still deliver the full metadata & creator profile from `tiktok_tool.py` and show the one-line `ffmpeg` install command.
- If `faster-whisper` / `openai-whisper` is missing, still inspect the extracted frames and note that installing `faster-whisper` enables full speech transcription.

## Optional Media Downloads
- Download no-watermark HD video only:
  ```bash
  python3 scripts/tiktok_tool.py --url "<TIKTOK_URL>" --download-video --out ./downloads --json
  ```
- Download MP3 audio only:
  ```bash
  python3 scripts/tiktok_tool.py --url "<TIKTOK_URL>" --download-audio --out ./downloads --json
  ```
