# حين استيقظ القناع — فيديو الحضارة المصرية

خطة الفيديو كاملة: ٨ مشاهد، ٢٥٢ لقطة، نحو ٣٣٫٥ دقيقة، ببرومبتات جيمني وفلو.

## المجلدات

| المجلد | المحتوى |
|---|---|
| `01_script/` | السيناريو `script.md`، الخطة `plan.md`، قائمة اللقطات `shotlist.json` |
| `02_prompts/` | الشخصيات، الخلفيات، وبرومبتات المشاهد ١–٨ |
| `03_assets/` | `manifest.csv` لتتبع اللقطات + مجلدات الصور والمقاطع |
| `04_audio/` | التعليق الصوتي والموسيقى والمؤثرات |
| `05_edit/` | المونتاج والنسخة النهائية |
| `claude-skills/` | مهارات Claude Code الأربع للمشروع |
| `source/` | المسرحية الأصلية (PDF) |
| `tools/` | سكربتات توليد ملفات المشاهد ونص المسرحية المستخرج |

## على جهاز جديد

```bash
gh repo clone asaadzx/egypt-civilization-video
cd egypt-civilization-video
mkdir -p ~/.claude/skills && cp -r claude-skills/egypt-video-* ~/.claude/skills/
```

ثم افتح المجلد في Claude Code وأكمل من حيث توقفت.
