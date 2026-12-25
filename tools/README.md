# أدوات المستودع

تُشغَّل كلها من **جذر المستودع** (مثل: `python3 tools/pack-data.py`). لم تُنقل الملفات إلى مجلدات فرعية لأن بعضها يستدعي بعضًا بمساراتها، وقواعد العمل تشير إليها.

## الأدوات اليومية (بعد أي تغيير في البيانات)
| الأداة | عملها |
|---|---|
| `build-search-index.py` | يعيد بناء فهرس البحث `data/sidx.json` بعد أي تعديل على `data/sNNN.json`. |
| `pack-data.py` | يضغط ملفات البيانات إلى `.json.gz` ويحدّث `files.json`. يعمل على ويندوز. |

ثم أضف الملفات المتغيرة إلى قائمة `STALE` في `sw.js` (لا ترفع رقم `DATA`) وارفع.

## استيراد المواد
| الأداة | عملها |
|---|---|
| `import-tafsir-irab.py` | إعراب كل كلمة من مركز تفسير (CC BY 4.0) إلى `data/w`. |
| `import-quranpedia-book.py` | تفسير من ملف الموسوعة القرآنية (`tafsir-book-NNN.json.gz`) إلى `src[<مفتاح>]` في `data/sNNN.json` (استُعمل لـ «نظم الدرر» بالمفتاح `nazm` ولـ «التحرير والتنوير» بالمفتاح `tahrir` مع `--skip=108:6206`). بعده: فهرس البحث ثم الضغط. |
| `import-tafsir-qiraat.py` | قراءات كل كلمة من قاعدة tafsir-mcp (مركز تفسير، CC BY 4.0) إلى `data/q`. يستعمل مطابقة `import-tafsir-irab.py`. |
| `import-qiraat-ayah.py` | القراءات تحت الآية (الموسوعة القرآنية والنشر) من spa5k/tafsir_api إلى `src.qiraat` و`src.nashr`، مع رد تسع كتل إلى آياتها. |
| `import-words.py` | التصريف من Quranic Arabic Corpus (GPL) إلى `data/w`. بعد تشغيله أعد استيراد الإعراب. لا يُرفع منه إعراب آلي. |
| `import-irab.py` | كتب الإعراب القديمة (الجدول والدعاس والمجتبى) إلى `data/sNNN.json`. غير ظاهرة في التطبيق الآن. |
| `import-fatiha.py` | نص ابن عثيمين للفاتحة من ملف نصي. |
| `import-qcf4.py` | خط مصحف المدينة QCF4. |
| `extract-surah-intro.py` | مقدمات السور من ملف docx. |

## تنظيف نصوص التفاسير (استُعملت مرة وقد تُعاد)
| الأداة | عملها |
|---|---|
| `merge-after-comma.py` · `merge-comma-paragraphs.py` · `merge-cut-lines.py` · `merge-saadi-lines.py` | دمج الأسطر والفقرات المقطوعة. |
| `split-verse-stars.py` | فصل الآيات المفصولة بنجمة داخل ﴿ ﴾. |
| `fix-ayah-seams.py` | إصلاح تداخل التفسير عند حدود الآيات. |

## نص ابن عثيمين: الآيات والأحاديث
| الأداة | عملها |
|---|---|
| `fix-uthaymeen.py` · `fix-uthaymeen-brackets.py` · `fix-uthaymeen-ayat.py` | بنية النص وأقواس الآيات وتشكيلها. |
| `vocalize-uthaymeen-verses.py` · `vocalize-bare-words.py` | تشكيل الآيات والكلمات بلا حركات (الأول يستدعي `fix-uthaymeen-brackets.py` بمساره). |
| `extract-hadith-spans.py` · `apply-hadith-vocal.py` · `apply-hadith-tashkeel.py` | استخراج الأحاديث وتشكيلها وتطبيقه. |

## التحقق
| الأداة | عملها |
|---|---|
| `verify-tafsir-placement.py` | يتحقق من وضع كل تفسير في مكانه الصحيح. |
