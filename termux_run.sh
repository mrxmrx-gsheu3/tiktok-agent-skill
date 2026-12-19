#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=========================================="
echo "   TikTok Easy Engine (Termux Edition)"
echo "=========================================="

# Ensure Python & requests are ready
if ! command -v python3 >/dev/null 2>&1; then
  echo "[*] Installing Python..."
  pkg install -y python 2>/dev/null || true
fi

if ! python3 -c "import requests" >/dev/null 2>&1; then
  echo "[*] Installing requirements..."
  python3 -m pip install -r "$DIR/requirements.txt"
fi

echo ""
echo "اختر العملية:"
echo "  [1] تحليل/تحميل فيديو أو حساب (واجهة تفاعلية)"
echo "  [2] تحليل فيديو كامل + استخراج إطارات وصوت (video_vision.py)"
echo "  [3] تحليل حساب باليوزر @username (JSON)"
echo "  [0] خروج"
echo ""
read -rp "اختيارك: " CHOICE

case "$CHOICE" in
  1)
    python3 "$DIR/scripts/tiktok_tool.py"
    ;;
  2)
    read -rp "الصق رابط فيديو تيك توك: " URL
    python3 "$DIR/scripts/tiktok_tool.py" --url "$URL" --posts 5 --save-json
    python3 "$DIR/scripts/video_vision.py" --url "$URL" --frames 12 --out "$DIR/tiktok_analysis"
    ;;
  3)
    read -rp "اكتب اليوزر (مثال @tiktok): " USER
    python3 "$DIR/scripts/tiktok_tool.py" --user "$USER" --posts 10 --json
    ;;
  0)
    echo "مع السلامة!"
    ;;
  *)
    echo "[!] خيار غير صحيح."
    ;;
esac
