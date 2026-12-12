#!/usr/bin/env python3
"""يبني data/q/NNN.json: قراءات كل كلمة من جدول qeraat_info في قاعدة حزمة tafsir-mcp
(مركز تفسير للدراسات القرآنية، tafsir.net — البيانات CC BY 4.0 كما تعلنها الحزمة).

الاستعمال (من جذر المستودع):
    python3 tools/import-tafsir-qiraat.py [مسار quran.db] [تقرير.txt]
ثم: python3 tools/pack-data.py
المسار الافتراضي: ~/.cache/tafsir-mcp/quran.db (تنشئه الحزمة عند أول تشغيل: uvx --with "mcp<2" tafsir-mcp).

الجدول فيه صف لكل كلمة (٧٧٬٤٣٢ صفًّا) بترتيب كلمات الإعراب نفسه، فتُربط الكلمات بكلمات المصحف
(mushaf/pNNN.json) بالمطابقة نفسها المستعملة في import-tafsir-irab.py.

نص الصف: مقطع أول (الأصل)، ثم «---{عند الوصل}---» ومقطع ثانٍ (وصلًا)، وفي بعض المواضع «عند وصل السورة».
كل مقطع إما «لا خلاف بين القراء في هذا الموضع» أو روايات بصيغة @القارئ أو القراء/نص القراءة@ — تُحفظ كما هي دون تلخيص.

بنية data/q/NNN.json: {"<آية>": {"<رقم الكلمة في المصحف>": [[كلمة الإعراب, [[العنوان, [[القراء, النص], ...]], ...], الملاحظة أو 0], ...]}}
لا تُكتب إلا الكلمات التي فيها خلاف أو ملاحظة؛ وما عداها فلا خلاف فيه (يُعرض ذلك في التطبيق).
العنوان: "" للمقطع الأول، و"عند الوصل" أو "عند وصل السورة" للثاني.

تصحيح معروف في قاعدة البيانات: صفّان بمفتاح (50،35،3) أحدهما ٧٦٢٦١ وهو في آخر الجدول؛ والثاني قراءة «شَآءَ»
في (43،20،3) الذي لا صف له. يُنقل الصف الثاني إلى (43،20،3) بعد التحقق من أن الكلمة «شاء»."""
import collections, importlib.util, json, os, re, sqlite3, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('irab', os.path.join(here, 'import-tafsir-irab.py'))
irab = importlib.util.module_from_spec(spec); spec.loader.exec_module(irab)

NO = 'لا خلاف بين القراء في هذا الموضع'
HDR = re.compile(r'^---\s*[\{\[﴿\(]?\s*(.*?)\s*[\}\]\)﴾]?\s*---$')

def parse(text):
    """→ [[العنوان, [[القراء, النص], ...]], ...] للمقاطع التي فيها روايات فقط."""
    secs = [['', []]]
    for line in text.split('\n'):
        line = line.strip().strip('"“”').strip()
        if not line: continue
        m = HDR.match(line)
        if m:
            secs.append([m.group(1), []]); continue
        if line.startswith(NO): continue
        if not line.startswith('@'):   # سطر بلا @: شرح حر (مثل ٢٣:٤٤:٤) يُحفظ كما هو بلا قارئ
            secs[-1][1].append(['', line]); continue
        for it in line.split('@')[1:]:
            it = it.strip()
            if not it: continue
            if '/' in it: r, t = it.split('/', 1)
            elif ':' in it: r, t = it.split(':', 1)   # بضع روايات كُتبت بنقطتين بدل الشرطة المائلة
            else: r, t = '', it
            secs[-1][1].append([r.strip(), t.strip()])
    return [s for s in secs if s[1]]

def main(db, report):
    sys.stdout.reconfigure(encoding='utf-8')
    c =sqlite3.connect('file:' + db.replace('\\', '/') + '?mode=ro', uri=True)
    words = {(s, a, w): t for s, a, w, t in c.execute('select surahNo,ayahNo,wordNo,word from word_content_rasm')}
    q, fixed = {}, []
    for rid, s, a, w, t, n in c.execute('select rowid,surahNo,ayahNo,wordNo,content,note from qeraat_info order by rowid'):
        k = (s, a, w)
        if k in q:   # مفتاح مكرر
            if k == (50, 35, 3) and (43, 20, 3) not in q and words[(43, 20, 3)] == 'شاء':
                k = (43, 20, 3); fixed.append(f'الصف {rid}: (50،35،3) المكرر ← (43،20،3)')
            else:
                sys.exit(f'مفتاح مكرر غير معروف: {k}')
        q[k] = (t, n)
    missing = [k for k in words if k not in q]
    if missing: sys.exit(f'كلمات بلا صف: {missing[:5]}')
    by = collections.defaultdict(list)
    for (s, a, w) in sorted(words):
        t, n = q[(s, a, w)]
        secs = parse(t)
        by[(s, a)].append((words[(s, a, w)], [secs, n or 0] if (secs or n) else 0))
    mw = irab.mushaf_words()
    os.makedirs('data/q', exist_ok=True)
    stat = collections.Counter(); skipped = []
    for s in range(1, 115):
        out = {}
        for (ss, a) in sorted(k for k in mw if k[0] == s):
            m = mw[(s, a)]
            amap = irab.align(m, by.get((s, a), []))
            if amap is None:
                stat['ayah_skip'] += 1; skipped.append(f'{s}:{a}'); continue
            stat['ayah_ok'] += 1
            ay = {}
            for i in sorted(amap):
                ents = [[wd, d[0], d[1]] for wd, d in amap[i] if d]
                if ents: ay[str(i)] = ents; stat['word_with_data'] += 1
            if ay: out[str(a)] = ay
        open(f'data/q/{s:03d}.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print(dict(stat)); print('تصحيحات:', fixed)
    if report:
        open(report, 'w', encoding='utf-8').write(f'آيات لم تتطابق: {len(skipped)}\n' + '\n'.join(skipped) + '\n')

if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0] if a else os.path.join(os.path.expanduser('~'), '.cache', 'tafsir-mcp', 'quran.db'), a[1] if len(a) > 1 else None)
