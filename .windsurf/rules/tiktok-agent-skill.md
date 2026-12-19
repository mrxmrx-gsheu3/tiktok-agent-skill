# TikTok Agent Skill (Windsurf Rule)

When the user sends a TikTok video link, slideshow link, profile link, or `@username`:

1. Run `python3 scripts/tiktok_tool.py --url "<TIKTOK_URL>" --posts 5 --json` (or `--user "@<USERNAME>" --posts 10 --json`).
2. Run `python3 scripts/video_vision.py --url "<TIKTOK_URL>" --frames 12 --out ./tiktok_analysis --json`.
3. Inspect `./tiktok_analysis/storyboard.jpg`, individual frames if needed, and `analysis.json` (`transcript.text`), then deliver a complete breakdown of the video, audio, stats, and creator account.
