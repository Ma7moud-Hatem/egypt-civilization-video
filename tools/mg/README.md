# مصيِّر الموشن جرافيك (MG)

يصنع مساحات المشروعات الـ٢٣ (فاسكو بوت، فليكسي دامب، سولار جارد + مونتاج الختام) كمقاطع 1080p/24fps.

```
stage.html            صفحة المسرح 1920×1080 + الأنماط
core.js               دوال مشتركة: photoSpot (تكبير+إبراز)، wave، solarRig، مشغل load/seek
scenes_vasco.js       S05-20 … S05-31
scenes_flexi.js       S06-23 … S06-31   (إحداثيات المكوّنات FR مضبوطة على flexidamp_labeled.jpg)
scenes_solar.js       S07-22 … S07-29 + S08-36
render.py             يقرأ 01_script/shotlist.json (المدة) ويصوّر الإطارات بـ Chromium ثم يرمّزها بـ ffmpeg
```

## الاستخدام
```bash
python3 tools/mg/render.py --status                 # ما الناقص؟ ← production/MG/STATUS.md
python3 tools/mg/render.py                          # مسودات ← 03_assets/mg_draft/
python3 tools/mg/render.py S06-26 --preview         # ٣ صور ثابتة للفحص السريع
python3 tools/mg/render.py --final                  # النهائي ← 03_assets/clips/
```
المتطلبات: `chromium`، `ffmpeg`، `playwright` و`opencv-python` و`Pillow` في بايثون، وخط Noto Kufi Arabic.

## كيف تعمل المواد الحقيقية
- ضع الملفات بأسمائها في `shared/projects/` (القائمة في `production/MG/README.md`). كل مساحة تستخدم الحقيقي إن وُجد، وإلا رسمًا توضيحيًا مع شارة «مسودة».
- الفيديوهات تُقسَّم إلى إطارات تلقائيًا؛ S05-30 تأخذ الثواني ٠–٨ من `vasco_bot_demo.mp4` وS05-31 الثواني ٨–١٦.
- الصوت: `04_audio/vo/<ID>.wav` يُدمج تلقائيًا.
- `--final` لا يصيّر مساحة ينقصها ملف حقيقي، فلا تدخل مسودة بالخطأ في المونتاج.

## التعديل
- نصوص الشاشة والتوقيتات داخل `scenes_*.js` (الأرقام بالثواني داخل `E(t, a, b)`).
- مدة كل مساحة تأتي من `tools/story.py` ← `python3 tools/build.py` ← `shotlist.json`.
