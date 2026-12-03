# حين استيقظ القناع — دليل Claude Code لهذا المشروع

فيديو تعليمي (~٢٩ دقيقة، ٢١٦ لقطة، ٨ مشاهد) لطلاب **الكوزن المصرية اليابانية** (آيسف): الملك توت عنخ آمون يستيقظ في المتحف المصري الكبير ويحاور ستة طلاب عن ثلاثة مشروعات: **Vasco Bot** (كشف الأوردة)، **FlexiDamp** (عزل الاهتزاز)، **Solar-Guard** (تنظيف الألواح الشمسية).

## أين كل شيء
| المسار | المحتوى |
|---|---|
| `tools/story.py` | **المصدر الوحيد للسيناريو**. أي تعديل في القصة يكون هنا، ثم `python tools/build.py` يعيد توليد `01_script/` و`production/` |
| `01_script/shotlist.json` | كل لقطة: id، المدة، النوع (`ingredients`/`frames`/`text`/`mg`/`card`)، الحوار، العنوان على الشاشة، الانتقال |
| `king_shots/` | ٨٨ لقطة للملك بشكله الجديد (**تمثال ذهبي حي**، المرجع `shared/characters/king_statue.png`) |
| `production/P1…P8/` | توزيع اللقطات على المنفذين · `RECORDING/` نصوص التسجيل المشكولة · `MG/` خطة الموشن والبطاقات |
| `tools/mg/` | مُصيِّر الموشن جرافيك (HTML ← Chromium ← ffmpeg) للمساحات الـ٢٣ ← `03_assets/clips/S0x-xx.mp4` |
| `tools/edit/master.py` | **المونتاج الآلي الكامل** (Python + ffmpeg فقط) ← `05_edit/final.mp4` |
| `tools/edit/cards.py` | يصنع البطاقات المتحركة `05_edit/cards/` والعناوين السفلية `05_edit/overlays/` (يحتاج Playwright) |
| `shared/projects/` | صور وفيديوهات المشروعات الحقيقية بالأسماء المحددة في `production/MG/README.md` |

## الأوامر
```bash
python tools/edit/master.py inventory --src "C:\Users\kosen\Desktop\ai video"          # ماذا وُجد وماذا ينقص
python tools/edit/master.py build --src "C:\Users\kosen\Desktop\ai video" --draft      # مسودة 720p سريعة
python tools/edit/master.py build --src "C:\Users\kosen\Desktop\ai video"              # النهائي 1080p
python tools/mg/render.py --status                                                     # حالة مواد الموشن
python tools/mg/render.py S05-20 --preview                                             # ٣ صور ثابتة لمساحة
python tools/mg/render.py --final --allow-illustrated                                  # إعادة تصيير الموشن الـ٢٣
python tools/edit/cards.py [OPEN|CH1..CH8|END|LT]                                      # إعادة صنع البطاقات
```
التجهيز على ويندوز: `powershell -ExecutionPolicy Bypass -File tools\setup_windows.ps1`.

## قواعد لا تُكسر
- **اسم كل ملف فيديو أو صوت يحتوي رقم اللقطة** (`S05-06`). `master.py` يطابق بالرقم ويقبل `s5_6` و`S05 06` وما شابه، وعند التكرار يفضّل ما فيه `final` ثم الأحدث.
- **الصوت الحقيقي يستبدل صوت فلو** في كل لقطة حوار (لا يُخلط صوتان). لا ترجمة على الشاشة؛ فقط العناوين المعلَّمة 🔤 (`onscreen_text`).
- الملك **تمثال ذهبي** في كل اللقطات (ليس إنسانًا ولا يشبه الدكتور). الطلاب **بالغون في معهد** (لا «مدرسة» ولا «تلاميذ»). الاسم على الشاشة: «الكوزن المصرية اليابانية».
- مساحات الموشن الـ٢٣ لا تُولَّد في فلو؛ تأتي من `tools/mg`. البوستر `vasco_bot_poster.jpg` بديل مؤقت فقط.
- أي جملة علمية عن مشروع تُراجَع مع فريقه قبل التسجيل (انظر أسئلة `production/MG/cards/`). معلّق حاليًا: صورة Solar-Guard فيها **Arduino UNO + LCD** بينما النص يقول **ESP32 + L298N**.

## الحالة (٣ ديسمبر ٢٠٢٦)
- ✅ السيناريو، والبرومبتات، ولقطات الملك الجديدة، والتسجيل الصوتي (حسب المستخدم: كل الأصوات جاهزة).
- ✅ الموشن الـ٢٣ مصيَّرة نسخة ١ (صامتة، ورسوم توضيحية حيث تنقص المواد الحقيقية) في `03_assets/clips/`.
- ✅ المونتاج الآلي والبطاقات والعناوين مختبرة (مدة الصوت والصورة متطابقة، والصوت −14.9 LUFS).
- ⏳ صور حقيقية لـ Vasco Bot وSolar-Guard ← توضع في `shared/projects/vasco_bot_01.jpg` و`solar_guard_01.jpg` ثم `python tools/mg/render.py S05-20 S05-26 S07-22 S08-36 --final --allow-illustrated`.
- ⏳ ملف موسيقى (بلا رقم لقطة في اسمه) داخل مجلد المصدر، أو `--music`.

## طريقة العمل المفضلة
اعرض نتيجة `inventory` على المستخدم قبل التصيير النهائي، وابدأ دائمًا بـ `--draft`. بعد التصيير خذ لقطات من الفيديو (`ffmpeg -ss T -i 05_edit/final.mp4 -frames:v 1 x.jpg`) وافحصها بنفسك: العناوين، والانتقالات، ومساحات المشروعات، والختام. وتأكد من الصوت: `ffmpeg -i 05_edit/final.mp4 -af ebur128 -f null -`.
