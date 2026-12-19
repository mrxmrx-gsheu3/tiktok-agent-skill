#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="tiktok-agent-skill"
REPO_URL="https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---all}"

install_into() {
  local dest="$1"
  local label="$2"
  mkdir -p "$dest"
  cp -f "$SRC_DIR/SKILL.md" "$dest/SKILL.md"
  cp -f "$SRC_DIR/AGENTS.md" "$dest/AGENTS.md"
  rm -rf "$dest/scripts"
  cp -r "$SRC_DIR/scripts" "$dest/scripts"
  echo "[+] Installed for $label -> $dest"
}

echo "=========================================="
echo " Installing $SKILL_NAME ($TARGET)"
echo " Repo: $REPO_URL"
echo "=========================================="

case "$TARGET" in
  --claude)
    install_into "$HOME/.claude/skills/$SKILL_NAME" "Claude Code"
    ;;
  --gemini)
    install_into "$HOME/.gemini/skills/$SKILL_NAME" "Gemini CLI / Gemini Agents"
    ;;
  --codex)
    install_into "$HOME/.codex/skills/$SKILL_NAME" "OpenAI Codex CLI"
    ;;
  --cursor)
    install_into "$PWD/.cursor/skills/$SKILL_NAME" "Cursor"
    mkdir -p "$PWD/.cursor/rules"
    cp -f "$SRC_DIR/.cursor/rules/tiktok-agent-skill.mdc" "$PWD/.cursor/rules/"
    echo "[+] Copied Cursor rule -> $PWD/.cursor/rules/tiktok-agent-skill.mdc"
    ;;
  --windsurf)
    install_into "$PWD/.windsurf/skills/$SKILL_NAME" "Windsurf"
    mkdir -p "$PWD/.windsurf/rules"
    cp -f "$SRC_DIR/.windsurf/rules/tiktok-agent-skill.md" "$PWD/.windsurf/rules/"
    echo "[+] Copied Windsurf rule -> $PWD/.windsurf/rules/tiktok-agent-skill.md"
    ;;
  --copilot)
    mkdir -p "$PWD/.github"
    cp -f "$SRC_DIR/.github/copilot-instructions.md" "$PWD/.github/copilot-instructions.md"
    install_into "$PWD/.github/skills/$SKILL_NAME" "GitHub Copilot"
    ;;
  --opencode)
    install_into "$HOME/.config/opencode/skills/$SKILL_NAME" "OpenCode"
    ;;
  --all|*)
    install_into "$HOME/.claude/skills/$SKILL_NAME" "Claude Code"
    install_into "$HOME/.gemini/skills/$SKILL_NAME" "Gemini CLI / Gemini Agents"
    install_into "$HOME/.codex/skills/$SKILL_NAME" "OpenAI Codex CLI"
    install_into "$HOME/.config/opencode/skills/$SKILL_NAME" "OpenCode"
    install_into "$PWD/.cursor/skills/$SKILL_NAME" "Cursor (current project)"
    mkdir -p "$PWD/.cursor/rules"
    cp -f "$SRC_DIR/.cursor/rules/tiktok-agent-skill.mdc" "$PWD/.cursor/rules/"
    install_into "$PWD/.windsurf/skills/$SKILL_NAME" "Windsurf (current project)"
    mkdir -p "$PWD/.windsurf/rules"
    cp -f "$SRC_DIR/.windsurf/rules/tiktok-agent-skill.md" "$PWD/.windsurf/rules/"
    ;;
esac

echo ""
echo "[*] Installing core Python dependencies..."
if command -v python3 >/dev/null 2>&1; then
  python3 -m pip install --quiet -r "$SRC_DIR/requirements.txt" || true
fi

echo ""
echo "[✓] Done! Optional for full video frames & speech transcript:"
echo "    - ffmpeg: pkg install ffmpeg  (Termux) | brew install ffmpeg  (macOS) | sudo apt install ffmpeg  (Linux)"
echo "    - Whisper: pip install faster-whisper"
