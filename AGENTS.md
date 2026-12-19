# AGENTS.md — TikTok Agent Skill Instructions

Whenever the user shares a TikTok URL (`tiktok.com`, `vt.tiktok.com`, `vm.tiktok.com`) or `@username`:

## Mode 1 — Local Shell & Network Available
1. Run **both** scripts in order:
   - `python3 scripts/tiktok_tool.py --url "<URL>" --posts 5 --json`
   - `python3 scripts/video_vision.py --url "<URL>" --frames 12 --out ./tiktok_analysis --json`
   (For a profile or `@username`, run `python3 scripts/tiktok_tool.py --user "@<USERNAME>" --posts 10 --json`.)
2. Visually inspect `./tiktok_analysis/storyboard.jpg` (and individual images under `./tiktok_analysis/frames/` if needed) plus `transcript.text` from `analysis.json`.
3. Respond with:
   - Complete visual & spoken summary of the video from start to finish
   - Video caption, stats, duration, publish date, region, and audio track
   - Full creator profile (name, `@username`, bio, followers, likes, videos, account age, recent posts)
   - Honest note if `ffmpeg` or `faster-whisper` is missing on the machine.

## Mode 2 — Cloud / No-Terminal Fallback
If shell execution, `pip install`, or direct internet access is disabled in your environment:
1. Do **not** simply stop after saying you can't run the script. Use your **built-in web search / browsing tools** (e.g., Google Search) to search for the TikTok URL, video ID, `@username`, caption keywords, and public mentions of the creator/video.
2. Summarize everything verified from search results, clearly separating verified web findings from parts that require local frame/audio inspection via `tiktok_tool.py` and `video_vision.py`.
3. Never fabricate stats, quotes, or unseen video frames.
