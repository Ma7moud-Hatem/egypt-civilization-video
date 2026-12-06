# حين استيقظ القناع — فيديو الحضارة المصرية

## ⭐ النسخة الثانية (V2) — هي المرجع الوحيد للتنفيذ

٩ مشاهد · ١٣٩ لقطة · **٩:٣٥** (الحد الأقصى ٩:٥٠) · ٨ منفذين (P0 ← P7) · Solar Guard (أنس وفاطمة) · Vascu Bot (مريم ورقية) · زيارة معهد كوزن.

**ابدأ من [`V2/00_MASTER_PLAN.md`](V2/00_MASTER_PLAN.md)** ← ثم [`V2/05_NEEDS.md`](V2/05_NEEDS.md) (ما نحتاجه منكم) ← ثم [`V2/flow/README.md`](V2/flow/README.md) (التنفيذ).

**للفريق (من غير GitHub):** فولدر [`FLOW_TEAM/`](FLOW_TEAM/00_START_HERE.txt): لكل واحد فولدر باسمه (P0 ← P7) فيه دليله بزرار نسخ لكل برومبت، والبرومبتات كملفات نصية، وصوره، ومكان يسلّم فيه (`4_DELIVER_HERE`). ارفعوه على Google Drive وشاركوه. يُبنى بالأمر `python3 tools/v2/pack.py`.

كل ملفات V2 تُولَّد من `tools/v2/story.py` بالأمر `python3 tools/v2/build.py`.

**الموشن جرافيك** (٢٢ عنصرًا): [`tools/v2/remotion/`](tools/v2/remotion/README.md) ← `node tools/v2/remotion/scripts/render.mjs`، وما ينقصه في [`V2/edit/MG_STATUS.md`](V2/edit/MG_STATUS.md).

> النسخة الأولى (`production/`، `01_script/`، `02_prompts/`، `tools/story.py`) باقية للرجوع إليها فقط — **لا تنفذوا منها**.

## المجلدات

| المجلد | المحتوى |
|---|---|
| `01_script/` | السيناريو `script.md`، الخطة `plan.md`، قائمة اللقطات `shotlist.json` |
| `02_prompts/` | الشخصيات، الخلفيات، وبرومبتات المشاهد ١–٨ |
| `03_assets/` | `manifest.csv` لتتبع اللقطات + مجلدات الصور والمقاطع |
| `04_audio/` | التعليق الصوتي والموسيقى والمؤثرات |
| `05_edit/` | المونتاج والنسخة النهائية |
| `V2/` | **الخطة الحالية**: السيناريو المشكول، الشخصيات والخلفيات، التوقيت، المونتاج، الاحتياجات، ومجلد فلو لكل منفذ |
| `production/` | (النسخة الأولى — مرجع فقط) |
| `shared/` | الشخصيات والخلفيات والمراجع الحقيقية وصور المشروعات |
| `claude-skills/` | مهارات Claude Code الأربع للمشروع |
| `source/` | المسرحية الأصلية (PDF ونص)، ووصف المشروعات `PROJECTS.md` |
| `tools/` | `v2/story.py` + `v2/build.py` (النسخة الثانية) · `v2/remotion/` (الموشن جرافيك) · `v2/edit/cut.py` (المونتاج الآلي الكامل: `cut.py all CLIPS_DIR`) · `story.py` + `build.py` (النسخة الأولى) |

## على جهاز جديد

```bash
gh repo clone asaadzx/egypt-civilization-video
cd egypt-civilization-video
mkdir -p ~/.claude/skills && cp -r claude-skills/egypt-video-* ~/.claude/skills/
```

ثم افتح المجلد في Claude Code وأكمل من حيث توقفت.
