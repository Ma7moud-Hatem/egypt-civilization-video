# حين استيقظ القناع — فيديو الحضارة المصرية

خطة الفيديو كاملة: ٨ مشاهد، ٢١٦ لقطة، نحو ٢٩ دقيقة — موزعة على ٨ منفذين.

**ابدأ من [`CLAUDE.md`](CLAUDE.md)** (دليل المشروع كله)، وللمونتاج النهائي: [`production/EDIT/RUN.md`](production/EDIT/RUN.md). خطة الإنتاج: [`production/README.md`](production/README.md).

## المجلدات

| المجلد | المحتوى |
|---|---|
| `01_script/` | السيناريو `script.md`، الخطة `plan.md`، قائمة اللقطات `shotlist.json` |
| `02_prompts/` | الشخصيات، الخلفيات، وبرومبتات المشاهد ١–٨ |
| `03_assets/` | `manifest.csv` لتتبع اللقطات + مجلدات الصور والمقاطع |
| `04_audio/` | التعليق الصوتي والموسيقى والمؤثرات |
| `05_edit/` | البطاقات المتحركة `cards/` والعناوين `overlays/`؛ والنسخة النهائية تُصدَّر هنا |
| `production/` | مجلد لكل منفذ (P1–P8)، التسجيل الصوتي، الموشن جرافيك |
| `shared/` | الشخصيات والخلفيات والمراجع الحقيقية وصور المشروعات |
| `claude-skills/` | مهارات Claude Code الخمس للمشروع (التخطيط، البرومبتات، الأصول، التجميع، المونتاج الآلي) |
| `source/` | المسرحية الأصلية (PDF ونص)، ووصف المشروعات `PROJECTS.md` |
| `tools/` | `story.py` (السيناريو كبيانات)، `build.py` (يولّد كل الملفات)، `mg/` (الموشن جرافيك)، `edit/` (المونتاج الآلي) |
| `king_shots/` | ٨٨ لقطة للملك بشكله الجديد (تمثال ذهبي) |

## على جهاز جديد (ويندوز)

```bash
git clone -b claude/wonderful-shannon-gn1myb https://github.com/Ma7moud-Hatem/egypt-civilization-video.git
```
```bash
cd egypt-civilization-video
```
```bash
powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1
```
```bash
xcopy /E /I /Y claude-skills %USERPROFILE%\.claude\skills
```
ثم افتح المجلد في Claude Code (تطبيق Claude ← Code) واطلب: «اعمل المونتاج من مجلد `C:\Users\kosen\Desktop\ai video`».
لو المستودع موجود عندك بالفعل: `git fetch origin` ثم `git checkout claude/wonderful-shannon-gn1myb` ثم `git pull`.
