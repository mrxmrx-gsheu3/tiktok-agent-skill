#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
TikTok Video Vision & Transcript Pipeline (video_vision.py)
------------------------------------------------------------------------------
Complements `tiktok_tool.py` so ANY AI agent (even image-only vision models
like Claude, Cursor, Windsurf, Codex, or Gemini) can "watch" and understand
the entire TikTok video end-to-end:

  1) Downloads the no-watermark TikTok video (or accepts a local .mp4 file)
  2) Inspects video technical metadata via ffprobe (resolution, fps, codec)
  3) Extracts evenly spaced keyframes across the full duration via ffmpeg
  4) Builds a single contact-sheet storyboard image (grid) via Pillow or ffmpeg
  5) Transcribes the full audio track with timestamps using faster-whisper or
     openai-whisper (if installed)
  6) Outputs a single JSON manifest linking everything together

Usage:
    python3 scripts/video_vision.py --url "https://vt.tiktok.com/..." --frames 12 --json
    python3 scripts/video_vision.py --file ./video.mp4 --frames 9 --json
==============================================================================
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ensure sibling import works whether invoked from repo root or scripts/
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    from tiktok_tool import (
        MediaDownloader,
        TikTokClient,
        detect_input_type,
        sanitize_filename,
    )
except ImportError:
    TikTokClient = None  # type: ignore
    MediaDownloader = None  # type: ignore


def run_cmd(cmd: List[str], timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def check_dependencies() -> Dict[str, Any]:
    has_ffmpeg = shutil.which("ffmpeg") is not None
    has_ffprobe = shutil.which("ffprobe") is not None
    has_pillow = False
    has_faster_whisper = False
    has_whisper = False

    try:
        import PIL  # noqa: F401
        has_pillow = True
    except ImportError:
        pass

    try:
        import faster_whisper  # noqa: F401
        has_faster_whisper = True
    except ImportError:
        pass

    if not has_faster_whisper:
        try:
            import whisper  # noqa: F401
            has_whisper = True
        except ImportError:
            pass

    return {
        "ffmpeg": has_ffmpeg,
        "ffprobe": has_ffprobe,
        "pillow": has_pillow,
        "faster_whisper": has_faster_whisper,
        "openai_whisper": has_whisper,
    }


def probe_video(video_path: Path) -> Dict[str, Any]:
    if not shutil.which("ffprobe"):
        return {}
    cmd = [
        "ffprobe",
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    res = run_cmd(cmd, timeout=30)
    if res.returncode != 0 or not res.stdout.strip():
        return {}
    try:
        raw = json.loads(res.stdout)
    except ValueError:
        return {}

    fmt = raw.get("format") or {}
    streams = raw.get("streams") or []
    video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})

    fps = 0.0
    rate = video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate") or ""
    if "/" in rate:
        num, den = rate.split("/", 1)
        try:
            fps = round(float(num) / float(den), 2) if float(den) else 0.0
        except ValueError:
            fps = 0.0

    try:
        duration = round(float(fmt.get("duration") or video_stream.get("duration") or 0.0), 2)
    except ValueError:
        duration = 0.0

    return {
        "duration_seconds": duration,
        "size_bytes": int(fmt.get("size") or video_path.stat().st_size),
        "width": video_stream.get("width"),
        "height": video_stream.get("height"),
        "fps": fps,
        "video_codec": video_stream.get("codec_name"),
        "has_audio": bool(audio_stream),
        "audio_codec": audio_stream.get("codec_name"),
    }


def extract_frames(video_path: Path, frames_dir: Path, num_frames: int, duration: float) -> List[Dict[str, Any]]:
    if not shutil.which("ffmpeg"):
        return []
    frames_dir.mkdir(parents=True, exist_ok=True)
    num_frames = max(1, min(num_frames, 36))

    extracted: List[Dict[str, Any]] = []
    if duration > 0.5:
        step = duration / (num_frames + 1)
        timestamps = [round(step * i, 2) for i in range(1, num_frames + 1)]
        for idx, ts in enumerate(timestamps, start=1):
            out_file = frames_dir / f"frame_{idx:02d}_{int(ts):03d}s.jpg"
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(ts),
                "-i", str(video_path),
                "-frames:v", "1",
                "-q:v", "3",
                str(out_file),
            ]
            res = run_cmd(cmd, timeout=30)
            if res.returncode == 0 and out_file.exists():
                extracted.append({"index": idx, "timestamp_sec": ts, "path": str(out_file)})
    else:
        pattern = str(frames_dir / "frame_%02d.jpg")
        cmd = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-vf", f"fps=1,scale=720:-2",
            "-frames:v", str(num_frames),
            "-q:v", "3",
            pattern,
        ]
        run_cmd(cmd, timeout=60)
        for idx, p in enumerate(sorted(frames_dir.glob("frame_*.jpg")), start=1):
            extracted.append({"index": idx, "timestamp_sec": None, "path": str(p)})

    return extracted


def build_storyboard(frames: List[Dict[str, Any]], out_path: Path) -> Optional[str]:
    """Combine extracted keyframes into one crisp contact-sheet grid image."""
    if not frames:
        return None
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None

    imgs = []
    labels = []
    for f in frames:
        p = Path(f["path"])
        if p.exists():
            im = Image.open(p).convert("RGB")
            imgs.append(im)
            ts = f.get("timestamp_sec")
            labels.append(f"{int(ts // 60):02d}:{int(ts % 60):02d}" if ts is not None else f"#{f['index']}")

    if not imgs:
        return None

    count = len(imgs)
    cols = min(4, max(2, math.ceil(math.sqrt(count))))
    rows = math.ceil(count / cols)

    thumb_w = 320
    ratio = imgs[0].height / max(1, imgs[0].width)
    thumb_h = max(180, min(560, int(thumb_w * ratio)))
    pad = 8

    sheet_w = cols * thumb_w + (cols + 1) * pad
    sheet_h = rows * thumb_h + (rows + 1) * pad
    canvas = Image.new("RGB", (sheet_w, sheet_h), (12, 12, 16))
    draw = ImageDraw.Draw(canvas)

    for idx, (im, label) in enumerate(zip(imgs, labels)):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + pad)
        resized = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        canvas.paste(resized, (x, y))
        draw.rectangle([x + 6, y + 6, x + 64, y + 28], fill=(0, 0, 0))
        draw.text((x + 12, y + 10), label, fill=(37, 244, 238))

    canvas.save(out_path, quality=88)
    return str(out_path)


def extract_audio_wav(video_path: Path, wav_path: Path) -> bool:
    if not shutil.which("ffmpeg"):
        return False
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        str(wav_path),
    ]
    res = run_cmd(cmd, timeout=60)
    return res.returncode == 0 and wav_path.exists()


def transcribe_audio(audio_path: Path, model_size: str = "base") -> Dict[str, Any]:
    """Transcribe video speech using faster-whisper or openai-whisper if installed."""
    if not audio_path.exists():
        return {"status": "no_audio", "text": "", "segments": []}

    # Try faster-whisper first (much faster on CPU)
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments_iter, info = model.transcribe(str(audio_path), beam_size=1)
        segments = []
        full_text_parts = []
        for seg in segments_iter:
            txt = seg.text.strip()
            if txt:
                segments.append({
                    "start": round(seg.start, 2),
                    "end": round(seg.end, 2),
                    "text": txt,
                })
                full_text_parts.append(txt)
        return {
            "status": "ok",
            "engine": "faster-whisper",
            "language": getattr(info, "language", ""),
            "text": " ".join(full_text_parts),
            "segments": segments,
        }
    except ImportError:
        pass
    except Exception as exc:
        return {"status": "error", "engine": "faster-whisper", "error": str(exc), "text": "", "segments": []}

    # Fallback to openai-whisper
    try:
        import whisper
        model = whisper.load_model(model_size)
        result = model.transcribe(str(audio_path))
        segments = [
            {
                "start": round(float(s["start"]), 2),
                "end": round(float(s["end"]), 2),
                "text": str(s["text"]).strip(),
            }
            for s in (result.get("segments") or [])
        ]
        return {
            "status": "ok",
            "engine": "openai-whisper",
            "language": result.get("language", ""),
            "text": str(result.get("text") or "").strip(),
            "segments": segments,
        }
    except ImportError:
        return {
            "status": "missing_dependency",
            "text": "",
            "segments": [],
            "install_hint": "pip install faster-whisper",
        }
    except Exception as exc:
        return {"status": "error", "engine": "openai-whisper", "error": str(exc), "text": "", "segments": []}


def analyze_video_pipeline(args: argparse.Namespace) -> Dict[str, Any]:
    deps = check_dependencies()
    out_dir = Path(args.out).expanduser().resolve() if args.out else Path(tempfile.mkdtemp(prefix="tiktok_vision_"))
    out_dir.mkdir(parents=True, exist_ok=True)

    result: Dict[str, Any] = {
        "ok": False,
        "output_dir": str(out_dir),
        "dependencies": deps,
        "video_metadata": None,
        "author_profile": None,
        "media_info": {},
        "frames": [],
        "storyboard_path": None,
        "transcript": {"status": "skipped", "text": "", "segments": []},
        "notes": [],
    }

    if not deps["ffmpeg"]:
        result["notes"].append(
            "ffmpeg is not installed — install it (Termux: pkg install ffmpeg | macOS: brew install ffmpeg | Ubuntu: sudo apt install ffmpeg) to extract frames & audio."
        )

    video_path: Optional[Path] = None

    if args.file:
        candidate = Path(args.file).expanduser().resolve()
        if not candidate.exists():
            result["error"] = f"Local file not found: {candidate}"
            return result
        video_path = candidate
    elif args.url:
        if TikTokClient is None or MediaDownloader is None:
            result["error"] = "Could not import tiktok_tool.py from scripts/."
            return result

        kind, cleaned_url = detect_input_type(args.url)
        if kind != "video_url":
            result["error"] = f"Expected a TikTok video URL, got: {kind}"
            return result

        client = TikTokClient()
        info, status = client.get_video_info(cleaned_url, fetch_full_author=True)
        if not info:
            result["error"] = status
            return result

        info_dict = info.to_dict()
        result["video_metadata"] = info_dict
        result["author_profile"] = info_dict.get("author")

        downloader = MediaDownloader(out_dir, quiet=args.json)
        base = sanitize_filename(f"tiktok_{info.video_id or 'video'}")

        if info.images:
            img_paths = []
            for idx, img_url in enumerate(info.images, start=1):
                p = out_dir / f"{base}_slide_{idx:02d}.jpg"
                ok, msg = downloader.download_file(img_url, p)
                if ok:
                    img_paths.append({"index": idx, "timestamp_sec": None, "path": msg})
            result["frames"] = img_paths
            storyboard = build_storyboard(img_paths, out_dir / "storyboard.jpg")
            result["storyboard_path"] = storyboard
            result["notes"].append("Post is a photo slideshow; all slides were downloaded for visual inspection.")
            result["ok"] = True
            if info.music_url and not args.no_transcript:
                audio_file = out_dir / f"{base}.mp3"
                ok, _ = downloader.download_file(info.music_url, audio_file)
                if ok:
                    result["transcript"] = transcribe_audio(audio_file, model_size=args.whisper_model)
            return result

        target_mp4 = out_dir / f"{base}.mp4"
        dl_ok, dl_msg = downloader.download_file(info.hd_play_url or info.play_url, target_mp4)
        if not dl_ok:
            dl_ok, dl_msg = downloader.download_with_ytdlp(info.resolved_url or info.original_url, info.video_id)
        if not dl_ok:
            result["error"] = f"Failed to download video: {dl_msg}"
            return result
        video_path = Path(dl_msg)
        result["video_path"] = str(video_path)
    else:
        result["error"] = "Provide either --url or --file."
        return result

    # Inspect video metadata
    media_info = probe_video(video_path)
    result["media_info"] = media_info
    duration = float(media_info.get("duration_seconds") or 0.0)

    # Extract keyframes across the entire video
    if deps["ffmpeg"]:
        frames_dir = out_dir / "frames"
        frames = extract_frames(video_path, frames_dir, args.frames, duration)
        result["frames"] = frames

        storyboard = build_storyboard(frames, out_dir / "storyboard.jpg")
        result["storyboard_path"] = storyboard
        if not storyboard and frames:
            result["notes"].append("Install Pillow (pip install pillow) to generate a single combined storyboard.jpg grid.")

        # Extract audio & transcribe
        if not args.no_transcript and media_info.get("has_audio", True):
            wav_path = out_dir / "audio.wav"
            if extract_audio_wav(video_path, wav_path):
                result["transcript"] = transcribe_audio(wav_path, model_size=args.whisper_model)
                if result["transcript"].get("status") == "missing_dependency":
                    result["notes"].append("Install faster-whisper (pip install faster-whisper) for full speech transcription.")

    # Save JSON manifest
    manifest_path = out_dir / "analysis.json"
    result["manifest_path"] = str(manifest_path)
    result["ok"] = True
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Full TikTok video vision & transcript extractor for AI agents."
    )
    parser.add_argument("--url", help="TikTok video URL.")
    parser.add_argument("--file", help="Local MP4 video file path.")
    parser.add_argument("--frames", type=int, default=12, help="Number of evenly spaced keyframes to extract (default: 12).")
    parser.add_argument("--out", help="Directory to store video, frames, storyboard, and analysis.json.")
    parser.add_argument("--no-transcript", action="store_true", help="Skip audio transcription.")
    parser.add_argument("--whisper-model", default="base", help="Whisper model size: tiny, base, small, medium (default: base).")
    parser.add_argument("--json", action="store_true", help="Print clean JSON manifest to stdout.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    result = analyze_video_pipeline(args)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result.get("ok"):
            print(f"[+] Done! Output saved to: {result['output_dir']}")
            print(f"    Frames extracted : {len(result.get('frames', []))}")
            if result.get("storyboard_path"):
                print(f"    Storyboard grid  : {result['storyboard_path']}")
            tr = result.get("transcript") or {}
            if tr.get("text"):
                print(f"    Transcript ({tr.get('language','?')}): {tr['text'][:300]}...")
            for note in result.get("notes", []):
                print(f"[i] {note}")
        else:
            print(f"[!] Error: {result.get('error', 'Unknown error')}", file=sys.stderr)

    sys.exit(0 if result.get("ok") else 1)


if __name__ == "__main__":
    main()
