# إشعارات وتراخيص (Notices)

## بيانات التصريف في بطاقة الكلمة — Quranic Arabic Corpus

يحتوي هذا التطبيق على بيانات مأخوذة من **Quranic Arabic Corpus** (مدونة القرآن العربي):

> Copyright © Kais Dukes, 2009-2017. Maintained by the quran.com team.
> https://corpus.quran.com

- الترخيص: **GNU General Public License الإصدار ٣** (٢٩ يونيو ٢٠٠٧). النص الكامل في الملف `licenses/GPL-3.0.txt`.
- **تنبيه بالتعديل:** البيانات الأصلية عُدّلت لهذا التطبيق؛ حُوّلت إلى صيغة مضغوطة مرتبطة بترتيب كلمات المصحف المستعمل هنا، واقتُصر منها على حقول التصريف (الوجه الصرفي والأصل). التعديل في ١٢ ديسمبر ٢٠٢٦. أداة التحويل: `tools/import-words.py`.
- الملفات الناتجة: `data/w/NNN.json.gz`، وهي نفسها صيغة البيانات المستعملة في التطبيق، وهي متاحة مع المستودع.
- لا يتضمن التطبيق أي إعراب آلي؛ أُزيل إعراب Quranic Treebank من البيانات.
- لا ضمان: تُقدَّم هذه البيانات كما هي، دون أي ضمان، كما تنص رخصة GPL.

---

## English

This application contains data derived from the **Quranic Arabic Corpus** (morphology),
Copyright © Kais Dukes, 2009-2017. Maintained by the quran.com team. https://corpus.quran.com

It is licensed under the GNU General Public License, version 3 (29 June 2007); the full text is in `licenses/GPL-3.0.txt`.
**The data has been modified** (12 December 2026): it was converted into a compact per-word format keyed to this app's Mushaf word order and reduced to the morphology fields. The converted files are `data/w/NNN.json.gz` and the conversion script is `tools/import-words.py`.
The data is provided without warranty of any kind.

---

## إعراب الكلمات في بطاقة الكلمة — مركز تفسير للدراسات القرآنية

إعراب كل كلمة مأخوذ من «إعراب القرآن الكريم (على مستوى الكلمة)»، إعداد الفريق العلمي بمركز تفسير للدراسات القرآنية (https://tafsir.net).

- الترخيص: **Creative Commons Attribution 4.0 International (CC BY 4.0)** كما يعلنه المركز في حزمة tafsir-mcp: https://creativecommons.org/licenses/by/4.0/
- **تنبيه بالتعديل:** نُظِّمت البيانات في ملفات `data/w/NNN.json.gz` مربوطة بكلمات المصحف المستعمل في هذا التطبيق (دمج الكلمتين المقابلتين لكلمة واحدة وبالعكس)، دون تغيير نصوص الإعراب. أداة الاستيراد: `tools/import-tafsir-irab.py`.
- هذا الإسناد لا يعني أن المركز يزكّي هذا التطبيق أو يرعاه.

## English (Irab data)

Per-word i'rab data is derived from "I'rab of the Holy Quran (word level)", prepared by the scientific team of the Center for Quranic Studies — Tafsir (https://tafsir.net), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) as declared by the center's tafsir-mcp package. Changes: restructured into per-word files aligned to this app's Mushaf word order (`tools/import-tafsir-irab.py`); the i'rab texts are not altered. This attribution does not imply endorsement by the center.
