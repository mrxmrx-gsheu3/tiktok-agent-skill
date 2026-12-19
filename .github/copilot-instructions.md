# GitHub Copilot Instructions — TikTok Agent Skill

Whenever the user asks to analyze, summarize, or download a TikTok link or `@username`:

1. Run `python3 scripts/tiktok_tool.py --url "<TIKTOK_URL>" --posts 5 --json` (or `--user "@<USERNAME>" --posts 10 --json`).
2. For video links, run `python3 scripts/video_vision.py --url "<TIKTOK_URL>" --frames 12 --out ./tiktok_analysis --json`.
3. Inspect `./tiktok_analysis/storyboard.jpg` and read `analysis.json` to summarize both the full visual/audio content and creator profile. Never invent missing stats or transcript lines.
