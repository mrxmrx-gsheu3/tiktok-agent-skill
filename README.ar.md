<div align="center" dir="rtl">

<img src="./assets/banner.jpg" alt="tiktok-agent-skill banner" width="100%" />

# tiktok-agent-skill

**مهارة ذكاء اصطناعي شاملة لتحليل فيديوهات تيك توك والحسابات الكاملة والوصف والإحصائيات وإطارات الفيديو والصوت — تعمل مع جميع أدوات الذكاء الاصطناعي.**

[English](./README.md) · [العربية](./README.ar.md)

[![GitHub Stars](https://img.shields.io/github/stars/mrxmrx-gsheu3/tiktok-agent-skill?style=for-the-badge&color=25F4EE&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/mrxmrx-gsheu3/tiktok-agent-skill?style=for-the-badge&color=FE2C55&labelColor=09090B)](https://github.com/mrxmrx-gsheu3/tiktok-agent-skill/network/members)
[![License: MIT](https://img.shields.io/badge/License-MIT-white?style=for-the-badge&labelColor=09090B)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=09090B)](https://www.python.org/)

</div>

---

<div dir="rtl">

## وش تسوي المهارة؟

أول ما ترسل رابط فيديو تيك توك (أو يوزر `@username`) لأي ذكاء اصطناعي مثبتة عنده المهارة، يشغّل **السكربتين تلقائياً**:

1. **`scripts/tiktok_tool.py`** — يفك الروابط المختصرة (`vt.tiktok.com` و`vm.tiktok.com`)، يجيب الوصف، المدة، الدولة، تاريخ النشر، المشاهدات، الإعجابات، التعليقات، المشاركات، الحفظ، الصوت، ومعلومات **الحساب كامل** + آخر الفيديوهات بصيغة JSON نظيفة (مع دعم واجهة Termux التفاعلية).
2. **`scripts/video_vision.py`** — يحمّل الفيديو بدون علامة مائية، يستخرج إطارات موزعة على كامل مدة الفيديو، يجمعها في صورة شبكة واحدة (`storyboard.jpg`)، ويفرّغ الكلام الصوتي بنص مؤقت عبر Whisper عشان الذكاء الاصطناعي **يشوف ويفهم الفيديو كامل**.

## كيف تشتغل؟

</div>

<p align="center">
  <img src="./assets/architecture.jpg" alt="architecture" width="100%" />
</p>

<p align="center">
  <img src="./assets/preview.jpg" alt="preview" width="100%" />
</p>

---

<div dir="rtl">

## التثبيت بضغطة واحدة (اضغط زر النسخ أعلى كل مربع)

### تثبيت عالمي عبر Skills CLI
</div>

```bash
npx skills add mrxmrx-gsheu3/tiktok-agent-skill
```

<div dir="rtl">

### تثبيت لجميع أدوات الذكاء الاصطناعي دفعة واحدة (Linux / macOS / WSL)
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git && cd tiktok-agent-skill && bash install.sh --all
```

<div dir="rtl">

### Windows (PowerShell)
</div>

```powershell
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git; cd tiktok-agent-skill; powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target all
```

---

<div dir="rtl">

## تثبيت مخصص لكل ذكاء اصطناعي

### Claude Code
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.claude/skills/tiktok-agent-skill && pip install -r ~/.claude/skills/tiktok-agent-skill/requirements.txt
```

<div dir="rtl">

### Gemini CLI / وكلاء Gemini
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.gemini/skills/tiktok-agent-skill && pip install -r ~/.gemini/skills/tiktok-agent-skill/requirements.txt
```

<div dir="rtl">

### OpenAI Codex CLI
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.codex/skills/tiktok-agent-skill && pip install -r ~/.codex/skills/tiktok-agent-skill/requirements.txt
```

<div dir="rtl">

### Cursor
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --cursor
```

<div dir="rtl">

### Windsurf
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --windsurf
```

<div dir="rtl">

### GitHub Copilot
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git /tmp/tiktok-agent-skill && bash /tmp/tiktok-agent-skill/install.sh --copilot
```

<div dir="rtl">

### OpenCode
</div>

```bash
git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git ~/.config/opencode/skills/tiktok-agent-skill && pip install -r ~/.config/opencode/skills/tiktok-agent-skill/requirements.txt
```

<div dir="rtl">

### Termux (أندرويد)
</div>

```bash
pkg update -y && pkg install -y python git ffmpeg && git clone https://github.com/mrxmrx-gsheu3/tiktok-agent-skill.git && cd tiktok-agent-skill && pip install -r requirements.txt && python3 scripts/tiktok_tool.py
```

<div dir="rtl">

### تطبيقات السحابة (تطبيق Gemini / ChatGPT ويب)
تطبيقات السحابة تمنع `git clone` و`pip install` داخل بيئتها. ارفع ملف `SKILL.md` أو الملفات مباشرة إلى المهارات/المحادثة — وفي حال ما قدر المساعد يشغّل الكود محلياً، يفعّل تلقائياً **الوضع الثاني (البحث في جوجل/الويب)** عشان يبحث عن كل المعلومات العامة المتوفرة عن رابط الفيديو و`@username` بدل ما يوقف.
</div>

---

<div dir="rtl">

## تفعيل مشاهدة الإطارات وتفريغ الصوت (اختياري ومُوصى به)
</div>

**Termux:**
```bash
pkg install ffmpeg -y && pip install faster-whisper
```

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

---

<div dir="rtl">

## أمثلة التشغيل المباشر

تحليل فيديو + الحساب كامل + آخر 5 منشورات بصيغة JSON:
</div>

```bash
python3 scripts/tiktok_tool.py --url "https://vt.tiktok.com/XXXXXXXX/" --posts 5 --json
```

<div dir="rtl">

تحليل حساب عبر اليوزر فقط:
</div>

```bash
python3 scripts/tiktok_tool.py --user "@tiktok" --posts 10 --json
```

<div dir="rtl">

تحليل الفيديو كامل (إطارات + صورة `storyboard.jpg` + تفريغ الصوت):
</div>

```bash
python3 scripts/video_vision.py --url "https://vt.tiktok.com/XXXXXXXX/" --frames 12 --out ./tiktok_analysis --json
```

<div dir="rtl">

إذا أعجبتك المهارة لا تنسَ تعطينا **نجمة ⭐** على GitHub عشان توصل لأكبر عدد من المطورين!

</div>
