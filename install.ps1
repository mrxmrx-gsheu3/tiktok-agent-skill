param(
    [ValidateSet("all", "claude", "gemini", "codex", "cursor", "windsurf", "copilot", "opencode")]
    [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
$SkillName = "tiktok-agent-skill"
$SrcDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Install-Into {
    param([string]$Dest, [string]$Label)
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    Copy-Item -Force "$SrcDir\SKILL.md" "$Dest\SKILL.md"
    Copy-Item -Force "$SrcDir\AGENTS.md" "$Dest\AGENTS.md"
    if (Test-Path "$Dest\scripts") { Remove-Item -Recurse -Force "$Dest\scripts" }
    Copy-Item -Recurse -Force "$SrcDir\scripts" "$Dest\scripts"
    Write-Host "[+] Installed for $Label -> $Dest" -ForegroundColor Green
}

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host " Installing $SkillName ($Target)" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

switch ($Target) {
    "claude"   { Install-Into "$HOME\.claude\skills\$SkillName" "Claude Code" }
    "gemini"   { Install-Into "$HOME\.gemini\skills\$SkillName" "Gemini CLI" }
    "codex"    { Install-Into "$HOME\.codex\skills\$SkillName" "OpenAI Codex CLI" }
    "opencode" { Install-Into "$HOME\.config\opencode\skills\$SkillName" "OpenCode" }
    "cursor" {
        Install-Into "$PWD\.cursor\skills\$SkillName" "Cursor"
        New-Item -ItemType Directory -Force -Path "$PWD\.cursor\rules" | Out-Null
        Copy-Item -Force "$SrcDir\.cursor\rules\tiktok-agent-skill.mdc" "$PWD\.cursor\rules\"
    }
    "windsurf" {
        Install-Into "$PWD\.windsurf\skills\$SkillName" "Windsurf"
        New-Item -ItemType Directory -Force -Path "$PWD\.windsurf\rules" | Out-Null
        Copy-Item -Force "$SrcDir\.windsurf\rules\tiktok-agent-skill.md" "$PWD\.windsurf\rules\"
    }
    "copilot" {
        New-Item -ItemType Directory -Force -Path "$PWD\.github" | Out-Null
        Copy-Item -Force "$SrcDir\.github\copilot-instructions.md" "$PWD\.github\copilot-instructions.md"
        Install-Into "$PWD\.github\skills\$SkillName" "GitHub Copilot"
    }
    default {
        Install-Into "$HOME\.claude\skills\$SkillName" "Claude Code"
        Install-Into "$HOME\.gemini\skills\$SkillName" "Gemini CLI"
        Install-Into "$HOME\.codex\skills\$SkillName" "OpenAI Codex CLI"
        Install-Into "$HOME\.config\opencode\skills\$SkillName" "OpenCode"
        Install-Into "$PWD\.cursor\skills\$SkillName" "Cursor (current project)"
        New-Item -ItemType Directory -Force -Path "$PWD\.cursor\rules" | Out-Null
        Copy-Item -Force "$SrcDir\.cursor\rules\tiktok-agent-skill.mdc" "$PWD\.cursor\rules\"
    }
}

Write-Host "`n[*] Installing Python dependencies..." -ForegroundColor Yellow
python -m pip install --quiet -r "$SrcDir\requirements.txt"

Write-Host "`n[OK] Installed! Optional for full video frames & speech transcript:" -ForegroundColor Green
Write-Host "    winget install Gyan.FFmpeg"
Write-Host "    pip install faster-whisper"
