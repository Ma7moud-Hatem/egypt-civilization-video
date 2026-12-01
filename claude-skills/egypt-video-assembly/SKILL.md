---
name: egypt-video-assembly
description: المرحلة ٤ (Assembly & Audio) لفيديو الحضارة المصرية وطلاب كوزن — مونتاج مقاطع فلو المعتمدة بـ ffmpeg، الانتقالات، التعليق الصوتي، الموسيقى مع خفضها تحت الكلام، الترجمة والعناوين العربية، وضبط الصوت وتصدير النسخة النهائية. استخدمها عند طلب مونتاج، تجميع المقاطع، إضافة صوت أو موسيقى أو ترجمة عربية، edit، export، أو تعديل النسخة النهائية.
---

# المرحلة ٤: المونتاج والصوت

المدخل: `01_script/shotlist.json`، المقاطع المعتمدة `03_assets/clips/<ID>_final.mp4`، والصوتيات في `04_audio/`.
الأداة: [scripts/assemble.py](scripts/assemble.py) (يحتاج ffmpeg مع libass). كل النصوص الظاهرة عربية.

## ١. تأكد أن كل شيء جاهز

```bash
python3 ~/.claude/skills/egypt-video-assembly/scripts/assemble.py status 01_script/shotlist.json 03_assets/clips
```

إن بقيت لقطات ناقصة، اسأل المستخدم: ننتظرها أم نصدّر نسخة أولية بدونها؟

## ٢. الصوت

- **التعليق الصوتي:** الأفضل تسجيله بصوت طالب أو معلم (موبايل في غرفة هادئة، WAV أو M4A). ملف لكل مشهد:
  `04_audio/vo/S05.wav`. إن طُلب صوت مولَّد، اكتب للمستخدم نص كل ملف جاهزًا للنسخ في أداة TTS عربية.
- **الحوار:** إن لم ينجح نطق فلو، سجّل السطر بصوت الطالب نفسه وضعه في `voiceover` بتوقيت اللقطة.
- **الموسيقى:** مقطوعة ملحمية بطابع مصري (عود، ناي، طبول) خالية من حقوق النشر، يختارها المستخدم ← `04_audio/music/`.
  لا تنزّل ملفات من الإنترنت دون إذن المستخدم.
- قِس مدة كل ملف تعليق قبل التوقيت: `ffprobe -v error -show_entries format=duration -of csv=p=0 FILE`.
  إن كان التعليق أطول من لقطاته، مدّد `out` أو أضف لقطة — لا تسرّع الصوت.

## ٣. اكتب `05_edit/edit.json`

رتّب اللقطات حسب shotlist.json، واستخدم `transition_in` من كل لقطة:

```json
{
  "output": "05_edit/final.mp4",
  "width": 1920, "height": 1080, "fps": 30,
  "clip_volume": 0.6,
  "clips": [
    {"shot": "S01-01", "file": "03_assets/clips/S01-01_final.mp4", "in": 0, "out": 8},
    {"shot": "S01-02", "file": "03_assets/clips/S01-02_final.mp4", "in": 0.3, "out": 7.2, "transition": "fade", "td": 0.6}
  ],
  "voiceover": [{"file": "04_audio/vo/S01.wav", "start": 0.8, "volume": 1.0}],
  "music": {"file": "04_audio/music/theme.mp3", "volume": 0.3, "duck": true},
  "subtitles": "05_edit/subs.ass",
  "loudness": -14
}
```

- `transition` = الانتقال **إلى** هذه اللقطة من السابقة: `cut` (افتراضي) أو أي انتقال xfade: `fade`, `fadeblack`, `dissolve`, `fadewhite`, `circleopen`...
  - `fadewhite` + `td` ≈ 1.0 لحظة تحول الدكتور إلى الملك (المشهد ٣).
  - `fadeblack` بين المشاهد الكبرى، و`dissolve` لجسور الماضي ← المستقبل.
- **بطاقة الختام بالشعار** (آخر عنصر في clips دائمًا) — انسخ الشعار أولًا إلى المشروع:
  `mkdir -p 03_assets/cards && cp ~/.claude/skills/egypt-video-assembly/assets/ejkosen-logo.png 03_assets/cards/`
  ثم: `{"shot": "END", "file": "03_assets/cards/ejkosen-logo.png", "duration": 5, "bg": "white", "scale": 0.45, "transition": "fadewhite", "td": 1.0}`.
  أي صورة (png/jpg/webp) تصبح بطاقة ثابتة: `duration` إجباري، `scale` = ارتفاع الصورة كنسبة من ارتفاع الفيديو، `bg` لون الخلفية.
  الشعار بخلفية بيضاء، فأبقِ `bg` أبيض، واجعل الجملة الختامية في subs.ass قبل البطاقة لا فوقها.
- اقطع أول ٠٫٣ ثانية وآخر نصف ثانية من مقاطع فلو إن كان فيها تشوه (راجع notes في manifest.csv).
- توقيت `start` للتعليق محسوب على الخط الزمني **بعد** الانتقالات: كل انتقال بمدة `td` يقصّر الفيديو بقدرها.
  احسب بداية كل لقطة = مجموع (out−in) للسابقات − مجموع td للانتقالات قبلها.

## ٤. الترجمة والعناوين — `05_edit/subs.ass`

ابدأ من [assets/subs-template.ass](assets/subs-template.ass) واستبدل الأحداث. الأنماط الجاهزة:

| النمط | الاستخدام |
|---|---|
| `Title` | العنوان الافتتاحي والجملة الختامية «من أجداد صنعوا الحضارة... إلى أحفاد يصنعون المستقبل!» (ذهبي، منتصف الشاشة) |
| `Sub` | ترجمة التعليق والحوار أسفل الشاشة — سطر واحد ≤ ٤٢ حرفًا، ومدة ≥ ١٫٥ ثانية |
| `Label` | اسم الفريق والمشروع عند أول ظهور (أسفل اليمين) |
| `Fact` | معلومة تاريخية قصيرة (أعلى اليسار): «بردية إيبرس — نحو ١٥٥٠ ق.م» |

- الأرقام عربية مشرقية (١٢٣) في النصوص الظاهرة، والمصطلحات اللاتينية بين قوسين.
- الخطوط المثبتة: `Noto Naskh Arabic` و`Noto Kufi Arabic` — تحقق: `fc-list :lang=ar family`.

## ٥. التصدير والمراجعة

```bash
python3 ~/.claude/skills/egypt-video-assembly/scripts/assemble.py check 05_edit/edit.json
python3 ~/.claude/skills/egypt-video-assembly/scripts/assemble.py build 05_edit/edit.json
```

بعد التصدير راجع بنفسك قبل التسليم:
- المدة والمواصفات: `ffprobe -v error -show_entries format=duration:stream=width,height -of compact 05_edit/final.mp4`
- ارتفاع الصوت (المستهدف ≈ −14 LUFS): `ffmpeg -i 05_edit/final.mp4 -af ebur128 -f null - 2>&1 | grep -A3 Summary`
- لقطات شاشة عند العناوين والانتقالات المهمة واعرضها بأداة القراءة لتتأكد أن العربية متصلة الحروف وفي مكانها:
  `ffmpeg -v error -ss 2 -i 05_edit/final.mp4 -frames:v 1 -y 05_edit/review_title.png`

ثم أرسل الفيديو للمستخدم واسأله عن التعديلات؛ التعديل = تغيير edit.json أو subs.ass وإعادة `build` فقط.

## نسخ إضافية
- **عمودي 9:16 للريلز:** انسخ edit.json إلى `edit_vertical.json` مع `"width": 1080, "height": 1920` و`"output": "05_edit/final_vertical.mp4"` ونسخة من subs.ass بـ `PlayResX: 1080` و`PlayResY: 1920`.
  الأداة تضيف حواف سوداء؛ للقص بدل الحواف اطلب من المستخدم توليد اللقطات المهمة بمقاس 9:16 في فلو.
