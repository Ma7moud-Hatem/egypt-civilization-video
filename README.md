# حين استيقظ القناع — فيديو الحضارة المصرية

خطة الفيديو كاملة: ٨ مشاهد، ٢١٦ لقطة، نحو ٢٩ دقيقة — موزعة على ٨ منفذين.

**ابدأ من [`production/README.md`](production/README.md).**

## المجلدات

| المجلد | المحتوى |
|---|---|
| `01_script/` | السيناريو `script.md`، الخطة `plan.md`، قائمة اللقطات `shotlist.json` |
| `02_prompts/` | الشخصيات، الخلفيات، وبرومبتات المشاهد ١–٨ |
| `03_assets/` | `manifest.csv` لتتبع اللقطات + مجلدات الصور والمقاطع |
| `04_audio/` | التعليق الصوتي والموسيقى والمؤثرات |
| `05_edit/` | المونتاج والنسخة النهائية |
| `production/` | مجلد لكل منفذ (P1–P8)، التسجيل الصوتي، الموشن جرافيك |
| `shared/` | الشخصيات والخلفيات والمراجع الحقيقية وصور المشروعات |
| `claude-skills/` | مهارات Claude Code الأربع للمشروع |
| `source/` | المسرحية الأصلية (PDF ونص)، ووصف المشروعات `PROJECTS.md` |
| `tools/` | `story.py` (السيناريو كبيانات) و`build.py` (يولّد كل الملفات: `python3 tools/build.py`) |

## على جهاز جديد

```bash
gh repo clone asaadzx/egypt-civilization-video
cd egypt-civilization-video
mkdir -p ~/.claude/skills && cp -r claude-skills/egypt-video-* ~/.claude/skills/
```

ثم افتح المجلد في Claude Code وأكمل من حيث توقفت.
