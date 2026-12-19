#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
TikTok All-in-One Analyzer & Downloader (CLI + Termux Edition)
------------------------------------------------------------------------------
Analyzes TikTok video URLs, downloads media (no-watermark HD/SD, audio, cover,
slideshow images), and fetches public account profiles + recent posts.

Supports two modes:
  1) Interactive Termux/Terminal UI:
       python3 scripts/tiktok_tool.py
  2) Non-interactive AI Agent / Automation CLI:
       python3 scripts/tiktok_tool.py --url "https://vt.tiktok.com/..." --json
       python3 scripts/tiktok_tool.py --user "@tiktok" --posts 5 --json
       python3 scripts/tiktok_tool.py --url "https://..." --download-video --out ./out --json

Requirements:
    pip install requests
    (Optional fallback): pip install yt-dlp
==============================================================================
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

try:
    import requests
except ImportError:
    print(
        "[!] The 'requests' library is not installed. Run: pip install requests",
        file=sys.stderr,
    )
    sys.exit(1)


# ==============================================================================
# Constants & Configuration
# ==============================================================================

DEFAULT_TIMEOUT = 25
CHUNK_SIZE = 1024 * 128  # 128 KB

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 13; SM-G991B) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Mobile Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json;q=0.8,*/*;q=0.7",
    "Accept-Language": "ar,en-US;q=0.9,en;q=0.8",
}

API_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.tikwm.com/",
}

COUNTRY_NAMES_AR: Dict[str, str] = {
    "SA": "السعودية",
    "AE": "الإمارات",
    "EG": "مصر",
    "KW": "الكويت",
    "QA": "قطر",
    "BH": "البحرين",
    "OM": "عُمان",
    "JO": "الأردن",
    "IQ": "العراق",
    "SY": "سوريا",
    "LB": "لبنان",
    "PS": "فلسطين",
    "YE": "اليمن",
    "SD": "السودان",
    "LY": "ليبيا",
    "TN": "تونس",
    "DZ": "الجزائر",
    "MA": "المغرب",
    "MR": "موريتانيا",
    "TR": "تركيا",
    "US": "الولايات المتحدة",
    "GB": "المملكة المتحدة",
    "DE": "ألمانيا",
    "FR": "فرنسا",
    "CA": "كندا",
    "ES": "إسبانيا",
    "IT": "إيطاليا",
    "RU": "روسيا",
    "IN": "الهند",
    "PK": "باكستان",
    "ID": "إندونيسيا",
    "MY": "ماليزيا",
    "JP": "اليابان",
    "KR": "كوريا الجنوبية",
    "CN": "الصين",
    "BR": "البرازيل",
    "MX": "المكسيك",
}


# ==============================================================================
# Data Models (JSON-ready Dataclasses)
# ==============================================================================

@dataclass
class UserProfile:
    username: str = ""
    nickname: str = ""
    user_id: str = ""
    sec_uid: str = ""
    bio: str = ""
    avatar_url: str = ""
    region: str = ""
    region_name_ar: str = ""
    language: str = ""
    verified: bool = False
    private_account: bool = False
    commerce_user: bool = False
    follower_count: int = 0
    following_count: int = 0
    heart_count: int = 0
    video_count: int = 0
    digg_count: int = 0
    friend_count: int = 0
    create_time_unix: Optional[int] = None
    create_time_iso: str = ""
    create_time_source: str = ""  # "api", "web_rehydration", or "snowflake_estimated"
    profile_url: str = ""
    source: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class VideoInfo:
    video_id: str = ""
    original_url: str = ""
    resolved_url: str = ""
    title: str = ""
    duration_seconds: int = 0
    region: str = ""
    region_name_ar: str = ""
    create_time_unix: Optional[int] = None
    create_time_iso: str = ""
    create_time_source: str = ""
    # Download URLs
    play_url: str = ""             # No watermark (SD)
    hd_play_url: str = ""          # No watermark (HD)
    watermark_play_url: str = ""   # With watermark
    music_url: str = ""
    music_title: str = ""
    music_author: str = ""
    cover_url: str = ""
    origin_cover_url: str = ""
    images: List[str] = field(default_factory=list)  # Slideshow photo posts
    # Metrics
    play_count: int = 0
    digg_count: int = 0
    comment_count: int = 0
    share_count: int = 0
    download_count: int = 0
    collect_count: int = 0
    # Author
    author: Optional[UserProfile] = None
    source: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ==============================================================================
# Utilities
# ==============================================================================

def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def safe_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == "":
            return default
        return int(float(value))
    except (ValueError, TypeError):
        return default


def fix_tikwm_url(url: Any) -> str:
    if not url:
        return ""
    s = str(url).strip()
    if s.startswith("http://") or s.startswith("https://"):
        return s
    if s.startswith("//"):
        return f"https:{s}"
    if s.startswith("/"):
        return f"https://www.tikwm.com{s}"
    return s


def format_number(n: Any) -> str:
    num = safe_int(n, 0)
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.2f}B ({num:,})"
    if num >= 1_000_000:
        return f"{num / 1_000_000:.2f}M ({num:,})"
    if num >= 1_000:
        return f"{num / 1_000:.1f}K ({num:,})"
    return f"{num:,}"


def format_duration(seconds: int) -> str:
    seconds = max(0, safe_int(seconds, 0))
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(mins, 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def unix_to_iso(ts: Optional[int]) -> str:
    if not ts or ts <= 0:
        return ""
    try:
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except (OSError, ValueError, OverflowError):
        return ""


def decode_snowflake_timestamp(entity_id: str) -> Optional[int]:
    """Estimate account or video creation Unix timestamp from a TikTok Snowflake ID."""
    if not entity_id or not str(entity_id).isdigit():
        return None
    try:
        ts = int(entity_id) >> 32
        if 1388534400 <= ts <= 2051222400:  # 2014-01-01 to 2035-01-01
            return ts
    except (ValueError, OverflowError):
        return None
    return None


def get_country_name(code: str) -> str:
    if not code:
        return ""
    upper = code.strip().upper()
    return COUNTRY_NAMES_AR.get(upper, upper)


def sanitize_filename(name: str, max_len: int = 80) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|\r\n\t]+', "_", name).strip(" ._")
    cleaned = re.sub(r"_+", "_", cleaned)
    if not cleaned:
        cleaned = "tiktok_media"
    return cleaned[:max_len]


def detect_input_type(raw: str) -> Tuple[str, str]:
    """
    Detect input kind:
      - ("video_url", url)
      - ("profile_url", url)
      - ("username", clean_username)
      - ("unknown", raw)
    """
    text = raw.strip()
    if not text:
        return ("unknown", "")

    url_match = re.search(r"https?://[^\s\"'<>]+", text)
    if url_match:
        url = url_match.group(0).rstrip(".,;)!؟،]")
        parsed = urlparse(url)
        host = parsed.netloc.lower()
        path = parsed.path

        if "tiktok.com" in host or "douyin.com" in host:
            if any(x in host for x in ("vt.tiktok.com", "vm.tiktok.com")):
                return ("video_url", url)
            if any(seg in path for seg in ("/t/", "/video/", "/photo/", "/v/")):
                return ("video_url", url)
            if re.match(r"^/@[^/]+/?$", path):
                return ("profile_url", url)
            return ("video_url", url)

    candidate = text.lstrip("@").strip().split("?")[0].strip("/")
    if re.match(r"^[A-Za-z0-9._]{2,32}$", candidate):
        return ("username", candidate)

    return ("unknown", text)


def extract_username_from_url(url: str) -> Optional[str]:
    match = re.search(r"tiktok\.com/@([A-Za-z0-9._]+)", url)
    return match.group(1) if match else None


def extract_video_id_from_url(url: str) -> Optional[str]:
    match = re.search(r"/(?:video|photo)/(\d+)", url)
    return match.group(1) if match else None


def get_default_output_dir() -> Path:
    """Automatically pick the best save directory on Termux or desktop."""
    termux_download = Path("/sdcard/Download/TikTokTool")
    if Path("/sdcard/Download").exists() and os.access("/sdcard/Download", os.W_OK):
        termux_download.mkdir(parents=True, exist_ok=True)
        return termux_download

    home_storage = Path.home() / "storage" / "downloads" / "TikTokTool"
    if (Path.home() / "storage" / "downloads").exists():
        home_storage.mkdir(parents=True, exist_ok=True)
        return home_storage

    local_dir = Path.cwd() / "tiktok_downloads"
    local_dir.mkdir(parents=True, exist_ok=True)
    return local_dir


# ==============================================================================
# Core Client (Importable in Flask / FastAPI / Agent Scripts)
# ==============================================================================

class TikTokClient:
    """
    Fetches TikTok video metadata & public account profiles using layered fallbacks:
      1) tikwm.com API (fast, provides direct no-watermark video & audio URLs)
      2) Public TikTok web page (__UNIVERSAL_DATA_FOR_REHYDRATION__ / SIGI_STATE)
      3) Snowflake ID timestamp estimation fallback
    """

    TIKWM_BASE = "https://www.tikwm.com/api/"

    def __init__(self, timeout: int = DEFAULT_TIMEOUT) -> None:
        self.timeout = timeout
        self.session = requests.Session()

    def resolve_url(self, url: str) -> str:
        """Expand shortened URLs such as vt.tiktok.com and vm.tiktok.com."""
        try:
            resp = self.session.get(
                url,
                headers=DEFAULT_HEADERS,
                allow_redirects=True,
                timeout=self.timeout,
                stream=True,
            )
            final_url = resp.url or url
            resp.close()
            return final_url
        except requests.RequestException:
            return url

    def _safe_json_get(self, url: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = self.session.get(
                url,
                params=params,
                headers=API_HEADERS,
                timeout=self.timeout,
            )
            if resp.status_code != 200:
                return None
            return resp.json()
        except (requests.RequestException, ValueError):
            return None

    def _safe_json_post(self, url: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            resp = self.session.post(
                url,
                data=data,
                headers=API_HEADERS,
                timeout=self.timeout,
            )
            if resp.status_code != 200:
                return None
            return resp.json()
        except (requests.RequestException, ValueError):
            return None

    def _fetch_rehydration_json(self, url: str) -> Optional[Dict[str, Any]]:
        """Extract embedded JSON state from a public TikTok HTML page."""
        try:
            resp = self.session.get(url, headers=DEFAULT_HEADERS, timeout=self.timeout)
            if resp.status_code != 200:
                return None
            html = resp.text

            match = re.search(
                r'<script[^>]*id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
                html,
                re.DOTALL,
            )
            if match:
                return json.loads(match.group(1))

            sigi_match = re.search(
                r'<script[^>]*id="SIGI_STATE"[^>]*>(.*?)</script>',
                html,
                re.DOTALL,
            )
            if sigi_match:
                return json.loads(sigi_match.group(1))

            return None
        except (requests.RequestException, ValueError):
            return None

    # ------------------------------------------------------------------
    # User Profile
    # ------------------------------------------------------------------

    def get_user_profile(self, username_or_url: str) -> Tuple[Optional[UserProfile], str]:
        """Fetch public TikTok account information."""
        input_type, cleaned = detect_input_type(username_or_url)
        if input_type == "profile_url":
            username = extract_username_from_url(cleaned) or ""
        elif input_type == "username":
            username = cleaned
        else:
            username = username_or_url.strip().lstrip("@").split("?")[0].strip("/")

        if not username:
            return None, "Invalid username."

        profile = self._get_user_from_tikwm(username)
        web_profile = self._get_user_from_web(username)

        if profile and web_profile:
            profile = self._merge_profiles(profile, web_profile)
        elif not profile and web_profile:
            profile = web_profile

        if not profile:
            return None, f"Could not fetch @{username} (account may not exist, be private, or rate-limited)."

        if not profile.profile_url and profile.username:
            profile.profile_url = f"https://www.tiktok.com/@{profile.username}"
        if profile.region and not profile.region_name_ar:
            profile.region_name_ar = get_country_name(profile.region)
        if not profile.create_time_unix and profile.user_id:
            estimated = decode_snowflake_timestamp(profile.user_id)
            if estimated:
                profile.create_time_unix = estimated
                profile.create_time_iso = unix_to_iso(estimated)
                profile.create_time_source = "snowflake_estimated"

        return profile, "OK"

    def _get_user_from_tikwm(self, username: str) -> Optional[UserProfile]:
        payload = self._safe_json_get(
            f"{self.TIKWM_BASE}user/info",
            {"unique_id": username},
        )
        if not payload or payload.get("code") != 0:
            return None

        data = payload.get("data") or {}
        user = data.get("user") or {}
        stats = data.get("stats") or {}
        if not user and not stats:
            return None

        create_time = safe_int(user.get("createTime"), 0) or None
        region = str(user.get("region") or "").strip().upper()
        uid_str = str(user.get("uniqueId") or username)

        return UserProfile(
            username=uid_str,
            nickname=str(user.get("nickname") or ""),
            user_id=str(user.get("id") or ""),
            sec_uid=str(user.get("secUid") or ""),
            bio=str(user.get("signature") or ""),
            avatar_url=fix_tikwm_url(
                user.get("avatarLarger")
                or user.get("avatarMedium")
                or user.get("avatarThumb")
            ),
            region=region,
            region_name_ar=get_country_name(region),
            language=str(user.get("language") or ""),
            verified=bool(user.get("verified", False)),
            private_account=bool(user.get("privateAccount", False)),
            commerce_user=bool((user.get("commerceUserInfo") or {}).get("commerceUser", False)),
            follower_count=safe_int(stats.get("followerCount")),
            following_count=safe_int(stats.get("followingCount")),
            heart_count=safe_int(stats.get("heartCount") or stats.get("heart")),
            video_count=safe_int(stats.get("videoCount")),
            digg_count=safe_int(stats.get("diggCount")),
            friend_count=safe_int(stats.get("friendCount")),
            create_time_unix=create_time,
            create_time_iso=unix_to_iso(create_time),
            create_time_source="api" if create_time else "",
            profile_url=f"https://www.tiktok.com/@{uid_str}",
            source="tikwm_api",
        )

    def _get_user_from_web(self, username: str) -> Optional[UserProfile]:
        data = self._fetch_rehydration_json(f"https://www.tiktok.com/@{username}")
        if not data:
            return None

        user: Dict[str, Any] = {}
        stats: Dict[str, Any] = {}

        default_scope = data.get("__DEFAULT_SCOPE__") or {}
        user_detail = default_scope.get("webapp.user-detail") or {}
        user_info = user_detail.get("userInfo") or {}
        if user_info:
            user = user_info.get("user") or {}
            stats = user_info.get("stats") or {}
        elif "UserModule" in data:
            users_map = (data.get("UserModule") or {}).get("users") or {}
            stats_map = (data.get("UserModule") or {}).get("stats") or {}
            for key, u_obj in users_map.items():
                if str(u_obj.get("uniqueId", "")).lower() == username.lower():
                    user = u_obj
                    stats = stats_map.get(key) or {}
                    break

        if not user:
            return None

        create_time = safe_int(user.get("createTime"), 0) or None
        region = str(user.get("region") or "").strip().upper()
        uid_str = str(user.get("uniqueId") or username)

        return UserProfile(
            username=uid_str,
            nickname=str(user.get("nickname") or ""),
            user_id=str(user.get("id") or ""),
            sec_uid=str(user.get("secUid") or ""),
            bio=str(user.get("signature") or ""),
            avatar_url=str(
                user.get("avatarLarger")
                or user.get("avatarMedium")
                or user.get("avatarThumb")
                or ""
            ),
            region=region,
            region_name_ar=get_country_name(region),
            language=str(user.get("language") or ""),
            verified=bool(user.get("verified", False)),
            private_account=bool(user.get("privateAccount", False)),
            commerce_user=bool((user.get("commerceUserInfo") or {}).get("commerceUser", False)),
            follower_count=safe_int(stats.get("followerCount")),
            following_count=safe_int(stats.get("followingCount")),
            heart_count=safe_int(stats.get("heartCount") or stats.get("heart")),
            video_count=safe_int(stats.get("videoCount")),
            digg_count=safe_int(stats.get("diggCount")),
            friend_count=safe_int(stats.get("friendCount")),
            create_time_unix=create_time,
            create_time_iso=unix_to_iso(create_time),
            create_time_source="web_rehydration" if create_time else "",
            profile_url=f"https://www.tiktok.com/@{uid_str}",
            source="tiktok_web",
        )

    @staticmethod
    def _merge_profiles(primary: UserProfile, secondary: UserProfile) -> UserProfile:
        """Merge two profiles keeping the richest non-empty value for each field."""
        for attr in (
            "nickname", "user_id", "sec_uid", "bio", "avatar_url",
            "region", "region_name_ar", "language", "profile_url",
        ):
            if not getattr(primary, attr) and getattr(secondary, attr):
                setattr(primary, attr, getattr(secondary, attr))

        for attr in (
            "follower_count", "following_count", "heart_count",
            "video_count", "digg_count", "friend_count",
        ):
            if getattr(primary, attr, 0) == 0 and getattr(secondary, attr, 0) > 0:
                setattr(primary, attr, getattr(secondary, attr))

        if not primary.create_time_unix and secondary.create_time_unix:
            primary.create_time_unix = secondary.create_time_unix
            primary.create_time_iso = secondary.create_time_iso
            primary.create_time_source = secondary.create_time_source

        primary.verified = primary.verified or secondary.verified
        primary.private_account = primary.private_account or secondary.private_account
        primary.commerce_user = primary.commerce_user or secondary.commerce_user
        if primary.source != secondary.source:
            primary.source = f"{primary.source}+{secondary.source}"
        return primary

    # ------------------------------------------------------------------
    # Recent User Posts
    # ------------------------------------------------------------------

    def get_user_posts(self, username: str, count: int = 10) -> List[VideoInfo]:
        clean = username.strip().lstrip("@")
        payload = self._safe_json_get(
            f"{self.TIKWM_BASE}user/posts",
            {"unique_id": clean, "count": max(1, min(count, 35))},
        )
        if not payload or payload.get("code") != 0:
            return []

        videos_raw = ((payload.get("data") or {}).get("videos")) or []
        results: List[VideoInfo] = []
        for item in videos_raw:
            vid_id = str(item.get("video_id") or item.get("id") or "")
            author_data = item.get("author") or {}
            author_user = str(author_data.get("unique_id") or clean)
            create_ts = safe_int(item.get("create_time"), 0) or None
            region = str(item.get("region") or "").strip().upper()
            music_info = item.get("music_info") or {}
            images = [fix_tikwm_url(img) for img in (item.get("images") or []) if img]
            post_url = f"https://www.tiktok.com/@{author_user}/video/{vid_id}" if vid_id else ""

            results.append(
                VideoInfo(
                    video_id=vid_id,
                    original_url=post_url,
                    resolved_url=post_url,
                    title=str(item.get("title") or ""),
                    duration_seconds=safe_int(item.get("duration")),
                    region=region,
                    region_name_ar=get_country_name(region),
                    create_time_unix=create_ts,
                    create_time_iso=unix_to_iso(create_ts),
                    create_time_source="api" if create_ts else "",
                    play_url=fix_tikwm_url(item.get("play")),
                    hd_play_url=fix_tikwm_url(item.get("hdplay") or item.get("play")),
                    watermark_play_url=fix_tikwm_url(item.get("wmplay")),
                    music_url=fix_tikwm_url(item.get("music") or music_info.get("play")),
                    music_title=str(music_info.get("title") or ""),
                    music_author=str(music_info.get("author") or ""),
                    cover_url=fix_tikwm_url(item.get("cover")),
                    origin_cover_url=fix_tikwm_url(item.get("origin_cover")),
                    images=images,
                    play_count=safe_int(item.get("play_count")),
                    digg_count=safe_int(item.get("digg_count")),
                    comment_count=safe_int(item.get("comment_count")),
                    share_count=safe_int(item.get("share_count")),
                    download_count=safe_int(item.get("download_count")),
                    collect_count=safe_int(item.get("collect_count")),
                    source="tikwm_api",
                )
            )
        return results

    # ------------------------------------------------------------------
    # Video Info (+ Full Author Profile)
    # ------------------------------------------------------------------

    def get_video_info(
        self, url: str, fetch_full_author: bool = True
    ) -> Tuple[Optional[VideoInfo], str]:
        original_url = url.strip()
        resolved_url = self.resolve_url(original_url)

        video_info = self._get_video_from_tikwm(original_url, resolved_url)
        if not video_info and resolved_url != original_url:
            video_info = self._get_video_from_tikwm(resolved_url, resolved_url)

        if not video_info:
            video_info = self._get_video_from_web(original_url, resolved_url)

        if not video_info:
            return None, "Could not fetch video data. Link may be private, deleted, or temporarily unavailable."

        if not video_info.create_time_unix and video_info.video_id:
            est = decode_snowflake_timestamp(video_info.video_id)
            if est:
                video_info.create_time_unix = est
                video_info.create_time_iso = unix_to_iso(est)
                video_info.create_time_source = "snowflake_estimated"

        if video_info.region and not video_info.region_name_ar:
            video_info.region_name_ar = get_country_name(video_info.region)

        if fetch_full_author and video_info.author and video_info.author.username:
            full_profile, _ = self.get_user_profile(video_info.author.username)
            if full_profile:
                video_info.author = self._merge_profiles(full_profile, video_info.author)

        return video_info, "OK"

    def _get_video_from_tikwm(self, query_url: str, resolved_url: str) -> Optional[VideoInfo]:
        payload = self._safe_json_post(self.TIKWM_BASE, {"url": query_url, "hd": 1})
        if not payload or payload.get("code") != 0:
            payload = self._safe_json_get(self.TIKWM_BASE, {"url": query_url, "hd": 1})
        if not payload or payload.get("code") != 0:
            return None

        data = payload.get("data") or {}
        if not data:
            return None

        author_raw = data.get("author") or {}
        author_username = str(author_raw.get("unique_id") or "")
        author_id = str(author_raw.get("id") or "")
        author_est_ts = decode_snowflake_timestamp(author_id)

        author = UserProfile(
            username=author_username,
            nickname=str(author_raw.get("nickname") or ""),
            user_id=author_id,
            avatar_url=fix_tikwm_url(author_raw.get("avatar")),
            create_time_unix=author_est_ts,
            create_time_iso=unix_to_iso(author_est_ts),
            create_time_source="snowflake_estimated" if author_est_ts else "",
            profile_url=f"https://www.tiktok.com/@{author_username}" if author_username else "",
            source="tikwm_video_author",
        )

        music_info = data.get("music_info") or {}
        images = [fix_tikwm_url(img) for img in (data.get("images") or []) if img]
        region = str(data.get("region") or "").strip().upper()
        create_ts = safe_int(data.get("create_time"), 0) or None

        return VideoInfo(
            video_id=str(data.get("id") or extract_video_id_from_url(resolved_url) or ""),
            original_url=query_url,
            resolved_url=resolved_url,
            title=str(data.get("title") or ""),
            duration_seconds=safe_int(data.get("duration")),
            region=region,
            region_name_ar=get_country_name(region),
            create_time_unix=create_ts,
            create_time_iso=unix_to_iso(create_ts),
            create_time_source="api" if create_ts else "",
            play_url=fix_tikwm_url(data.get("play")),
            hd_play_url=fix_tikwm_url(data.get("hdplay") or data.get("play")),
            watermark_play_url=fix_tikwm_url(data.get("wmplay")),
            music_url=fix_tikwm_url(data.get("music") or music_info.get("play")),
            music_title=str(music_info.get("title") or ""),
            music_author=str(music_info.get("author") or ""),
            cover_url=fix_tikwm_url(data.get("cover")),
            origin_cover_url=fix_tikwm_url(data.get("origin_cover")),
            images=images,
            play_count=safe_int(data.get("play_count")),
            digg_count=safe_int(data.get("digg_count")),
            comment_count=safe_int(data.get("comment_count")),
            share_count=safe_int(data.get("share_count")),
            download_count=safe_int(data.get("download_count")),
            collect_count=safe_int(data.get("collect_count")),
            author=author,
            source="tikwm_api",
        )

    def _get_video_from_web(self, original_url: str, resolved_url: str) -> Optional[VideoInfo]:
        data = self._fetch_rehydration_json(resolved_url)
        if not data:
            return None

        default_scope = data.get("__DEFAULT_SCOPE__") or {}
        video_detail = default_scope.get("webapp.video-detail") or {}
        item = ((video_detail.get("itemInfo") or {}).get("itemStruct")) or {}
        if not item:
            return None

        author_raw = item.get("author") or {}
        author_stats = item.get("authorStats") or {}
        video_raw = item.get("video") or {}
        stats = item.get("stats") or {}
        music_raw = item.get("music") or {}

        author_username = str(author_raw.get("uniqueId") or "")
        author_id = str(author_raw.get("id") or "")
        author_ts = safe_int(author_raw.get("createTime"), 0) or None

        author = UserProfile(
            username=author_username,
            nickname=str(author_raw.get("nickname") or ""),
            user_id=author_id,
            sec_uid=str(author_raw.get("secUid") or ""),
            bio=str(author_raw.get("signature") or ""),
            avatar_url=str(author_raw.get("avatarLarger") or author_raw.get("avatarThumb") or ""),
            verified=bool(author_raw.get("verified", False)),
            private_account=bool(author_raw.get("privateAccount", False)),
            follower_count=safe_int(author_stats.get("followerCount")),
            following_count=safe_int(author_stats.get("followingCount")),
            heart_count=safe_int(author_stats.get("heartCount") or author_stats.get("heart")),
            video_count=safe_int(author_stats.get("videoCount")),
            create_time_unix=author_ts,
            create_time_iso=unix_to_iso(author_ts),
            create_time_source="web_rehydration" if author_ts else "",
            profile_url=f"https://www.tiktok.com/@{author_username}" if author_username else "",
            source="tiktok_web",
        )

        create_ts = safe_int(item.get("createTime"), 0) or None
        play_addr = str(video_raw.get("playAddr") or "")
        dl_addr = str(video_raw.get("downloadAddr") or "")
        region = str(item.get("locationCreated") or "").strip().upper()

        return VideoInfo(
            video_id=str(item.get("id") or extract_video_id_from_url(resolved_url) or ""),
            original_url=original_url,
            resolved_url=resolved_url,
            title=str(item.get("desc") or ""),
            duration_seconds=safe_int(video_raw.get("duration")),
            region=region,
            region_name_ar=get_country_name(region),
            create_time_unix=create_ts,
            create_time_iso=unix_to_iso(create_ts),
            create_time_source="web_rehydration" if create_ts else "",
            play_url=play_addr,
            hd_play_url=play_addr,
            watermark_play_url=dl_addr,
            music_url=str(music_raw.get("playUrl") or ""),
            music_title=str(music_raw.get("title") or ""),
            music_author=str(music_raw.get("authorName") or ""),
            cover_url=str(video_raw.get("cover") or ""),
            origin_cover_url=str(video_raw.get("originCover") or ""),
            play_count=safe_int(stats.get("playCount")),
            digg_count=safe_int(stats.get("diggCount")),
            comment_count=safe_int(stats.get("commentCount")),
            share_count=safe_int(stats.get("shareCount")),
            collect_count=safe_int(stats.get("collectCount")),
            author=author,
            source="tiktok_web",
        )


# ==============================================================================
# Downloader (with Progress Bar & yt-dlp Fallback)
# ==============================================================================

class MediaDownloader:
    def __init__(self, output_dir: Path, quiet: bool = False) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.quiet = quiet
        self.session = requests.Session()

    def download_file(self, url: str, target_path: Path, retries: int = 2) -> Tuple[bool, str]:
        if not url:
            return False, "Download URL is not available."

        headers = {
            "User-Agent": DEFAULT_HEADERS["User-Agent"],
            "Referer": "https://www.tiktok.com/",
        }

        for attempt in range(1, retries + 1):
            try:
                with self.session.get(url, headers=headers, stream=True, timeout=60) as resp:
                    resp.raise_for_status()
                    total = safe_int(resp.headers.get("content-length"), 0)
                    downloaded = 0
                    start_t = time.time()

                    with open(target_path, "wb") as f:
                        for chunk in resp.iter_content(chunk_size=CHUNK_SIZE):
                            if not chunk:
                                continue
                            f.write(chunk)
                            downloaded += len(chunk)
                            if not self.quiet:
                                self._print_progress(downloaded, total, start_t)

                if not self.quiet:
                    print()
                return True, str(target_path)
            except requests.RequestException as exc:
                if attempt == retries:
                    if target_path.exists():
                        try:
                            target_path.unlink()
                        except OSError:
                            pass
                    return False, f"Download failed: {exc}"
                time.sleep(1.5)
        return False, "Download failed."

    @staticmethod
    def _print_progress(downloaded: int, total: int, start_t: float) -> None:
        elapsed = max(0.001, time.time() - start_t)
        speed_mb = (downloaded / (1024 * 1024)) / elapsed
        dl_mb = downloaded / (1024 * 1024)
        if total > 0:
            pct = min(100.0, (downloaded / total) * 100.0)
            total_mb = total / (1024 * 1024)
            bar_len = 22
            filled = int(bar_len * pct / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            sys.stdout.write(
                f"\r[{bar}] {pct:5.1f}% | {dl_mb:.2f}/{total_mb:.2f} MB | {speed_mb:.2f} MB/s"
            )
        else:
            sys.stdout.write(f"\rDownloading... {dl_mb:.2f} MB | {speed_mb:.2f} MB/s")
        sys.stdout.flush()

    def download_with_ytdlp(self, video_url: str, video_id: str) -> Tuple[bool, str]:
        """Fallback downloader using yt-dlp if installed."""
        if not shutil.which("yt-dlp"):
            return False, "yt-dlp is not installed (install with: pip install yt-dlp)."

        safe_id = sanitize_filename(video_id) if video_id else "%(id)s"
        out_template = str(self.output_dir / f"tiktok_{safe_id}.%(ext)s")
        cmd = ["yt-dlp", "-o", out_template, video_url]
        try:
            res = subprocess.run(
                cmd,
                check=False,
                stdout=subprocess.DEVNULL if self.quiet else None,
                stderr=subprocess.DEVNULL if self.quiet else None,
            )
            if res.returncode == 0:
                matched = sorted(self.output_dir.glob(f"tiktok_{safe_id}.*"))
                return True, str(matched[0]) if matched else str(self.output_dir)
            return False, f"yt-dlp exited with status code {res.returncode}"
        except OSError as exc:
            return False, str(exc)

    def save_json(self, data: Dict[str, Any], filename_prefix: str) -> Path:
        json_dir = self.output_dir / "json_reports"
        json_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = json_dir / f"{sanitize_filename(filename_prefix)}_{stamp}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path


# ==============================================================================
# Interactive Termux UI
# ==============================================================================

class TermuxUI:
    def __init__(self) -> None:
        self.client = TikTokClient()
        self.output_dir = get_default_output_dir()
        self.downloader = MediaDownloader(self.output_dir)

    def banner(self) -> None:
        print("=" * 62)
        print("   TikTok Analyzer & Downloader - Agent & Termux Edition")
        print("=" * 62)
        print(f" مجلد الحفظ: {self.output_dir}")
        print("-" * 62)

    def print_profile(self, p: UserProfile, title: str = "معلومات الحساب") -> None:
        print(f"\n┌─── {title} {'─' * max(1, 45 - len(title))}")
        print(f"│ الاسم (Nickname)    : {p.nickname or 'غير متوفر'}")
        print(f"│ اليوزر (Username)   : @{p.username}" if p.username else "│ اليوزر (Username)   : غير متوفر")
        print(f"│ معرّف الحساب (ID)   : {p.user_id or 'غير متوفر'}")
        if p.region:
            label = f"{p.region_name_ar} ({p.region})" if p.region_name_ar != p.region else p.region
            print(f"│ الدولة / المنطقة    : {label}")
        else:
            print("│ الدولة / المنطقة    : غير ظاهرة في البيانات العامة")

        if p.create_time_iso:
            note = " (تقديري من ID)" if p.create_time_source == "snowflake_estimated" else ""
            print(f"│ تاريخ إنشاء الحساب  : {p.create_time_iso}{note}")
        else:
            print("│ تاريخ إنشاء الحساب  : غير متوفر")

        print(f"│ الحساب موثّق        : {'نعم ✓' if p.verified else 'لا'}")
        print(f"│ الحساب خاص          : {'نعم' if p.private_account else 'لا (عام)'}")
        if p.follower_count or p.video_count or p.heart_count:
            print(f"│ عدد الفيديوهات      : {format_number(p.video_count)}")
            print(f"│ المتابعون           : {format_number(p.follower_count)}")
            print(f"│ يتابع               : {format_number(p.following_count)}")
            print(f"│ إجمالي الإعجابات    : {format_number(p.heart_count)}")
        if p.bio:
            bio_clean = p.bio.replace("\n", " | ")
            print(f"│ النبذة (Bio)        : {bio_clean}")
        if p.profile_url:
            print(f"│ رابط الحساب         : {p.profile_url}")
        if p.avatar_url:
            print(f"│ صورة الحساب         : {p.avatar_url}")
        print(f"│ المصدر              : {p.source}")
        print("└" + "─" * 54)

    def print_video(self, v: VideoInfo) -> None:
        print("\n┌─── معلومات الفيديو " + "─" * 35)
        print(f"│ معرّف الفيديو (ID)  : {v.video_id or 'غير متوفر'}")
        print(f"│ الوصف / العنوان     : {(v.title or 'بدون وصف').replace(chr(10), ' ')}")
        print(f"│ المدة               : {format_duration(v.duration_seconds)}")
        if v.region:
            label = f"{v.region_name_ar} ({v.region})" if v.region_name_ar != v.region else v.region
            print(f"│ دولة النشر          : {label}")
        if v.create_time_iso:
            note = " (تقديري من ID)" if v.create_time_source == "snowflake_estimated" else ""
            print(f"│ تاريخ النشر         : {v.create_time_iso}{note}")
        print(f"│ المشاهدات           : {format_number(v.play_count)}")
        print(f"│ الإعجابات           : {format_number(v.digg_count)}")
        print(f"│ التعليقات           : {format_number(v.comment_count)}")
        print(f"│ المشاركات           : {format_number(v.share_count)}")
        if v.collect_count:
            print(f"│ الحفظ               : {format_number(v.collect_count)}")
        if v.music_title or v.music_author:
            print(f"│ الصوت               : {v.music_title} - {v.music_author}")
        print(f"│ النوع               : {'ألبوم صور (' + str(len(v.images)) + ' صورة)' if v.images else 'فيديو'}")
        print(f"│ الرابط الكامل       : {v.resolved_url}")
        print(f"│ رابط بدون علامة HD  : {'متوفر ✓' if v.hd_play_url else 'غير متوفر'}")
        print(f"│ رابط الصوت MP3      : {'متوفر ✓' if v.music_url else 'غير متوفر'}")
        print(f"│ المصدر              : {v.source}")
        print("└" + "─" * 54)

        if v.author:
            self.print_profile(v.author, title="صاحب الفيديو")

    def handle_video_download_menu(self, v: VideoInfo) -> None:
        base_name = sanitize_filename(
            f"{v.author.username if v.author and v.author.username else 'tiktok'}_{v.video_id or int(time.time())}"
        )

        while True:
            print("\nخيارات الإجراء لهذا الفيديو:")
            if v.images:
                print("  [1] تحميل جميع الصور (Slideshow)")
                print("  [2] تحميل الصوت فقط (MP3)")
                print("  [3] تحميل صورة الغلاف (Cover)")
                print("  [4] حفظ جميع البيانات في ملف JSON")
                print("  [5] عرض الروابط المباشرة (للمطور / الموقع)")
                print("  [6] تحميل احتياطي عبر yt-dlp")
            else:
                print("  [1] تحميل الفيديو بدون علامة مائية (HD)")
                print("  [2] تحميل الفيديو بدون علامة مائية (SD)")
                print("  [3] تحميل الفيديو بعلامة مائية")
                print("  [4] تحميل الصوت فقط (MP3)")
                print("  [5] تحميل صورة الغلاف (Cover)")
                print("  [6] حفظ جميع البيانات في ملف JSON")
                print("  [7] عرض الروابط المباشرة (للمطور / الموقع)")
                print("  [8] تحميل احتياطي عبر yt-dlp")
            print("  [0] رجوع")

            choice = input("\nاختر رقماً: ").strip()

            if choice == "0":
                break
            if v.images:
                if choice == "1":
                    for idx, img_url in enumerate(v.images, start=1):
                        path = self.output_dir / f"{base_name}_img{idx:02d}.jpg"
                        print(f"\n[*] تحميل الصورة {idx}/{len(v.images)}...")
                        ok, msg = self.downloader.download_file(img_url, path)
                        print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "2":
                    path = self.output_dir / f"{base_name}_audio.mp3"
                    ok, msg = self.downloader.download_file(v.music_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "3":
                    path = self.output_dir / f"{base_name}_cover.jpg"
                    ok, msg = self.downloader.download_file(v.origin_cover_url or v.cover_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "4":
                    saved = self.downloader.save_json(v.to_dict(), f"slideshow_{base_name}")
                    print(f"[+] تم حفظ ملف JSON في: {saved}")
                elif choice == "5":
                    print("\n--- الروابط المباشرة ---")
                    for idx, img_url in enumerate(v.images, start=1):
                        print(f"Image {idx:02d}  : {img_url}")
                    print(f"Music MP3 : {v.music_url or 'غير متوفر'}")
                    print(f"Cover     : {v.cover_url or 'غير متوفر'}")
                elif choice == "6":
                    ok, msg = self.downloader.download_with_ytdlp(v.resolved_url or v.original_url, v.video_id)
                    print(f"[{'+' if ok else '!'}] {msg}")
                else:
                    print("[!] خيار غير صحيح.")
            else:
                if choice == "1":
                    path = self.output_dir / f"{base_name}_hd.mp4"
                    url = v.hd_play_url or v.play_url
                    print(f"\n[*] جارٍ تحميل HD إلى: {path}")
                    ok, msg = self.downloader.download_file(url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "2":
                    path = self.output_dir / f"{base_name}_sd.mp4"
                    print(f"\n[*] جارٍ تحميل SD إلى: {path}")
                    ok, msg = self.downloader.download_file(v.play_url or v.hd_play_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "3":
                    path = self.output_dir / f"{base_name}_wm.mp4"
                    print(f"\n[*] جارٍ تحميل الفيديو بعلامة مائية إلى: {path}")
                    ok, msg = self.downloader.download_file(v.watermark_play_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "4":
                    path = self.output_dir / f"{base_name}_audio.mp3"
                    print(f"\n[*] جارٍ تحميل الصوت إلى: {path}")
                    ok, msg = self.downloader.download_file(v.music_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "5":
                    path = self.output_dir / f"{base_name}_cover.jpg"
                    print(f"\n[*] جارٍ تحميل الغلاف إلى: {path}")
                    ok, msg = self.downloader.download_file(v.origin_cover_url or v.cover_url, path)
                    print(f"[{'+' if ok else '!'}] {msg}")
                elif choice == "6":
                    saved = self.downloader.save_json(v.to_dict(), f"video_{base_name}")
                    print(f"[+] تم حفظ ملف JSON في: {saved}")
                elif choice == "7":
                    print("\n--- الروابط المباشرة ---")
                    print(f"HD No-WM  : {v.hd_play_url or 'غير متوفر'}")
                    print(f"SD No-WM  : {v.play_url or 'غير متوفر'}")
                    print(f"Watermark : {v.watermark_play_url or 'غير متوفر'}")
                    print(f"Music MP3 : {v.music_url or 'غير متوفر'}")
                    print(f"Cover     : {v.cover_url or 'غير متوفر'}")
                elif choice == "8":
                    print("\n[*] تشغيل yt-dlp...")
                    ok, msg = self.downloader.download_with_ytdlp(v.resolved_url or v.original_url, v.video_id)
                    print(f"[{'+' if ok else '!'}] {msg}")
                else:
                    print("[!] خيار غير صحيح.")

    def handle_user_mode(self, raw_input: str) -> None:
        print("\n[*] جارٍ جلب معلومات الحساب...")
        profile, status = self.client.get_user_profile(raw_input)
        if not profile:
            print(f"[!] {status}")
            return

        self.print_profile(profile)

        while True:
            print("\nخيارات الحساب:")
            print("  [1] جلب آخر الفيديوهات للحساب")
            print("  [2] حفظ معلومات الحساب في ملف JSON")
            print("  [3] تحميل صورة الحساب (Avatar)")
            print("  [0] رجوع")

            choice = input("\nاختر رقماً: ").strip()
            if choice == "0":
                break
            elif choice == "1":
                count_str = input("عدد الفيديوهات (1-20، الافتراضي 10): ").strip()
                count = safe_int(count_str, 10)
                print("\n[*] جارٍ جلب آخر الفيديوهات...")
                posts = self.client.get_user_posts(profile.username, count=count)
                if not posts:
                    print("[!] لم يتم العثور على فيديوهات (قد يكون الحساب خاصاً أو بدون منشورات).")
                    continue
                for idx, post in enumerate(posts, start=1):
                    title_short = (post.title or "بدون وصف").replace("\n", " ")[:45]
                    print(
                        f"  [{idx:02d}] {title_short} | {format_duration(post.duration_seconds)} | "
                        f"مشاهدات: {format_number(post.play_count)}"
                    )
                pick = input("\nأدخل رقم فيديو لتحليله/تحميله (أو Enter للرجوع): ").strip()
                if pick.isdigit():
                    index = int(pick) - 1
                    if 0 <= index < len(posts):
                        selected = posts[index]
                        selected.author = profile
                        self.print_video(selected)
                        self.handle_video_download_menu(selected)
            elif choice == "2":
                saved = self.downloader.save_json(profile.to_dict(), f"user_{profile.username}")
                print(f"[+] تم حفظ ملف JSON في: {saved}")
            elif choice == "3":
                if not profile.avatar_url:
                    print("[!] لا توجد صورة حساب متاحة.")
                    continue
                path = self.output_dir / f"avatar_{sanitize_filename(profile.username)}.jpg"
                ok, msg = self.downloader.download_file(profile.avatar_url, path)
                print(f"[{'+' if ok else '!'}] {msg}")
            else:
                print("[!] خيار غير صحيح.")

    def handle_video_mode(self, url: str) -> None:
        print("\n[*] جارٍ فك الرابط وجلب تفاصيل الفيديو وحساب الناشر...")
        video, status = self.client.get_video_info(url, fetch_full_author=True)
        if not video:
            print(f"[!] {status}")
            return
        self.print_video(video)
        self.handle_video_download_menu(video)

    def handle_batch_mode(self) -> None:
        print("\nأدخل روابط الفيديوهات (سطر لكل رابط)، واكتب done عند الانتهاء:")
        urls: List[str] = []
        while True:
            line = input("> ").strip()
            if line.lower() == "done":
                break
            if line:
                urls.append(line)

        if not urls:
            print("[!] لم يتم إدخال أي روابط.")
            return

        results = []
        for idx, raw in enumerate(urls, start=1):
            print(f"\n[{idx}/{len(urls)}] معالجة: {raw}")
            video, status = self.client.get_video_info(raw, fetch_full_author=True)
            if not video:
                print(f"[!] {status}")
                continue
            dl_url = video.hd_play_url or video.play_url
            name = sanitize_filename(f"batch_{idx}_{video.video_id}")
            path = self.output_dir / f"{name}.mp4"
            ok, msg = self.downloader.download_file(dl_url, path)
            print(f"[{'+' if ok else '!'}] {msg}")
            results.append(video.to_dict())

        if results:
            saved = self.downloader.save_json({"count": len(results), "videos": results}, "batch_export")
            print(f"\n[+] تم حفظ تقرير الدفعة في: {saved}")

    def run(self) -> None:
        clear_screen()
        self.banner()

        while True:
            print("\nالقائمة الرئيسية:")
            print("  [1] إدخال رابط فيديو تيك توك أو يوزر تلقائياً")
            print("  [2] تحليل وتحميل فيديو من رابط")
            print("  [3] البحث عن حساب باليوزر (@username)")
            print("  [4] تحميل عدة روابط دفعة واحدة (Batch)")
            print("  [5] تغيير مجلد الحفظ")
            print("  [0] خروج")

            choice = input("\nاختر رقماً (أو الصق الرابط/اليوزر مباشرة): ").strip()

            if choice == "0":
                print("مع السلامة!")
                break
            elif choice == "1":
                raw = input("الصق رابط الفيديو أو @username: ").strip()
                kind, value = detect_input_type(raw)
                if kind == "video_url":
                    self.handle_video_mode(value)
                elif kind in ("profile_url", "username"):
                    self.handle_user_mode(value)
                else:
                    print("[!] لم يتم التعرف على المدخل.")
            elif choice == "2":
                raw = input("أدخل رابط الفيديو: ").strip()
                self.handle_video_mode(raw)
            elif choice == "3":
                raw = input("أدخل اليوزر (مثال: @tiktok): ").strip()
                self.handle_user_mode(raw)
            elif choice == "4":
                self.handle_batch_mode()
            elif choice == "5":
                new_dir = input("أدخل مسار مجلد الحفظ الجديد: ").strip()
                if new_dir:
                    try:
                        p = Path(new_dir).expanduser()
                        p.mkdir(parents=True, exist_ok=True)
                        self.output_dir = p
                        self.downloader = MediaDownloader(p)
                        print(f"[+] تم التغيير إلى: {p}")
                    except OSError as exc:
                        print(f"[!] تعذّر استخدام المسار: {exc}")
            else:
                kind, value = detect_input_type(choice)
                if kind == "video_url":
                    self.handle_video_mode(value)
                elif kind in ("profile_url", "username"):
                    self.handle_user_mode(value)
                else:
                    print("[!] خيار غير معروف.")


# ==============================================================================
# Non-Interactive CLI Mode (For AI Agents & Automation)
# ==============================================================================

def run_cli(args: argparse.Namespace) -> int:
    client = TikTokClient()
    out_dir = Path(args.out).expanduser().resolve() if args.out else get_default_output_dir()
    downloader = MediaDownloader(out_dir, quiet=args.json)

    target = (args.url or args.user or "").strip()
    kind, value = detect_input_type(target)

    if args.user and kind == "unknown":
        kind, value = "username", args.user.strip().lstrip("@")

    result: Dict[str, Any] = {
        "ok": False,
        "input": target,
        "type": kind,
        "output_dir": str(out_dir),
    }

    if kind == "video_url":
        video, status = client.get_video_info(value, fetch_full_author=True)
        if not video:
            result["error"] = status
            print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else f"[!] {status}")
            return 1

        data = video.to_dict()
        downloads: Dict[str, Any] = {}
        base_name = sanitize_filename(
            f"{video.author.username if video.author and video.author.username else 'tiktok'}_{video.video_id or int(time.time())}"
        )

        if args.download_video:
            if video.images:
                img_paths = []
                for idx, img_url in enumerate(video.images, start=1):
                    p = out_dir / f"{base_name}_img{idx:02d}.jpg"
                    ok, msg = downloader.download_file(img_url, p)
                    if ok:
                        img_paths.append(msg)
                downloads["images"] = img_paths
            else:
                p = out_dir / f"{base_name}.mp4"
                ok, msg = downloader.download_file(video.hd_play_url or video.play_url, p)
                if not ok:
                    ok, msg = downloader.download_with_ytdlp(video.resolved_url or video.original_url, video.video_id)
                downloads["video_path"] = msg if ok else None
                downloads["video_error"] = None if ok else msg

        if args.download_audio and video.music_url:
            p = out_dir / f"{base_name}.mp3"
            ok, msg = downloader.download_file(video.music_url, p)
            downloads["audio_path"] = msg if ok else None
            downloads["audio_error"] = None if ok else msg

        if args.posts > 0 and video.author and video.author.username:
            posts = client.get_user_posts(video.author.username, count=args.posts)
            data["author_recent_posts"] = [p.to_dict() for p in posts]

        result["ok"] = True
        result["video"] = data
        if downloads:
            result["downloads"] = downloads

        if args.save_json:
            saved = downloader.save_json(result, f"video_{base_name}")
            result["json_path"] = str(saved)

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            ui = TermuxUI()
            ui.print_video(video)
            if downloads:
                print("\nDownloads:", json.dumps(downloads, ensure_ascii=False, indent=2))
        return 0

    if kind in ("profile_url", "username"):
        username = extract_username_from_url(value) if kind == "profile_url" else value
        profile, status = client.get_user_profile(username or value)
        if not profile:
            result["error"] = status
            print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else f"[!] {status}")
            return 1

        result["ok"] = True
        result["profile"] = profile.to_dict()

        if args.posts > 0:
            posts = client.get_user_posts(profile.username, count=args.posts)
            result["recent_posts"] = [p.to_dict() for p in posts]

        if args.save_json:
            saved = downloader.save_json(result, f"user_{profile.username}")
            result["json_path"] = str(saved)

        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            ui = TermuxUI()
            ui.print_profile(profile)
            if args.posts > 0:
                print(f"\nRecent posts fetched: {len(result.get('recent_posts', []))}")
        return 0

    result["error"] = f"Unrecognized TikTok input: {target}"
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else f"[!] {result['error']}")
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="TikTok Analyzer & Downloader (interactive Termux UI or non-interactive AI agent CLI)."
    )
    parser.add_argument("--url", help="TikTok video or profile URL to analyze.")
    parser.add_argument("--user", help="TikTok @username to inspect.")
    parser.add_argument("--posts", type=int, default=0, help="Number of recent account posts to fetch (0-35).")
    parser.add_argument("--download-video", action="store_true", help="Download no-watermark video (or slideshow images).")
    parser.add_argument("--download-audio", action="store_true", help="Download audio track as MP3.")
    parser.add_argument("--out", help="Output directory for downloaded media and JSON.")
    parser.add_argument("--json", action="store_true", help="Emit clean JSON output to stdout (agent mode).")
    parser.add_argument("--save-json", action="store_true", help="Also write the JSON report to disk.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.url or args.user:
        sys.exit(run_cli(args))

    try:
        app = TermuxUI()
        app.run()
    except KeyboardInterrupt:
        print("\n[!] تم إيقاف الأداة بواسطة المستخدم.")


if __name__ == "__main__":
    main()
