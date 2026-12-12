#!/usr/bin/env python3
"""يضع إعراب كل كلمة من «إعراب القرآن الكريم (على مستوى الكلمة)» — إعداد الفريق العلمي بمركز تفسير
للدراسات القرآنية (tafsir.net / surahpedia.com، ترخيص CC BY 4.0 كما تعلنه حزمة tafsir-mcp) —
في data/w/NNN.json مكان الإعراب الآلي السابق، ويُبقي التصريف كما هو.

الاستعمال (من جذر المستودع):
    python3 tools/import-tafsir-irab.py <إعراب-كلمات-القرآن.json> [تقرير.txt]
ثم: python3 tools/pack-data.py

الملف المدخل: {"words":[{"surah","ayah","word_no","word","irab"}, ...]} مصدَّر من جدول word_content_irab
في قاعدة tafsir-mcp. يُربط كل إعراب بكلمة المصحف (mushaf/pNNN.json) برقمها في الآية بعد مطابقة رسمها؛
وعلامة السجدة (۩) ليست كلمة. الآية التي لا تتطابق كلماتها تُترك بلا إعراب وتُذكر في التقرير.

بنية data/w/NNN.json: {"<آية>": [[نص الكلمة, الإعراب أو 0, التصريف أو 0], ...]} بترتيب كلمات المصحف،
والإعراب قائمة [[الكلمة كما في كتاب الإعراب, نص إعرابها], ...] — غالبًا عنصر واحد، وعنصران حين تجمع
كلمةُ المصحف كلمتين («بَعْدَ مَا»)."""
import collections, difflib, glob, gzip, json, os, re, sys

DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')
SAJDA = '۩'

def skel(t):
    """هيكل الكلمة: الحروف الصامتة فقط، فلا يضر اختلاف الرسم العثماني والإملائي."""
    t = DIAC.sub('', t or '').replace('ٱ', 'ا').replace('ة', 'ت').replace('ص', 'س')   # يبصط/يبسط
    t = re.sub('[أإآؤئءاوىيۥۦ]', '', t)
    t = re.sub(r'[^ء-ي]', '', t)
    return re.sub(r'(.)\1+', r'\1', t)   # لله/لِلَّهِ، بالله/بِٱللَّهِ

def same(a, b):
    if '/' in b: return True   # كلمة مركّبة في الإعراب: «يا/أيها»، «وأن/لو»
    a, b = skel(a), skel(b)
    if a == b: return True
    return len(a) >= 3 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.75

def letters(t):
    return re.sub(r'[^ء-ي]', '', DIAC.sub('', t or '').replace('ٱ', 'ا'))

def clean(w):
    """نص كلمة المصحف دون رقم الآية وعلامات الوقف المنفصلة."""
    return w.split()[0] if w.split() else w

def mushaf_words():
    mw = collections.defaultdict(dict)
    for f in sorted(glob.glob('mushaf/p[0-9][0-9][0-9].json')):
        for ln in json.load(open(f, encoding='utf-8'))['lines']:
            for w in ln.get('words', []):
                s, a, i = map(int, w['location'].split(':'))
                mw[(s, a)][i] = w['word']
    return mw

def align(m, d):
    """m: {رقم: كلمة المصحف}، d: [(كلمة، إعراب)] بالترتيب.
    يعيد {رقم المصحف: [[كلمة، إعراب], ...]} أو None إن لم تتطابق الآية كلها.
    الحالات: كلمة بكلمة؛ كلمة مصحف = كلمتا إعراب («بَعْدَ مَا»)؛ كلمتا مصحف = كلمة إعراب («لَّوْ مَا» ← «لوما»)؛
    كلمتان بكلمتين على حد مختلف («فَمَالِ هَـٰٓؤُلَآءِ» ← «فما لهؤلاء»)؛ رمز بلا حروف (رقم الآية بعد علامة السجدة) يُتجاوز؛
    وكلمة مصحف تكرر سابقتها في البيانات تأخذ إعرابها."""
    M = sorted(m)
    n, k = len(M), len(d)
    S = lambda i: skel(m[M[i]])
    D = lambda j: skel(d[j][0])
    # prev[i][j] = (i0, j0, نوع) أفضل طريق يصل إلى i كلمة مصحف وj كلمة إعراب
    prev = {(0, 0): None}
    for i in range(n + 1):
        for j in range(k + 1):
            if (i, j) not in prev: continue
            steps = []
            if i < n and not letters(m[M[i]]): steps.append((i + 1, j, 'skip'))
            if i < n and j < k and same(m[M[i]], d[j][0]): steps.append((i + 1, j + 1, '1-1'))
            if i < n and j + 1 < k and S(i) == D(j) + D(j + 1): steps.append((i + 1, j + 2, '1-2'))
            both = i + 1 < n and S(i) and S(i + 1)   # لا يدخل رمز بلا حروف في كلمة مركبة
            if both and j < k and S(i) + S(i + 1) == D(j): steps.append((i + 2, j + 1, '2-1'))
            if both and j + 1 < k and S(i) + S(i + 1) == D(j) + D(j + 1) and S(i) != D(j):
                steps.append((i + 2, j + 2, '2-2'))
            if 0 < i < n and S(i) and (S(i) == S(i - 1) or (len(S(i)) >= 2 and S(i - 1).endswith(S(i)))) and j > 0:   # «إِلْ يَاسِينَ» ثم «يَاسِينَ»
                steps.append((i + 1, j, 'dup'))
            for st in steps:
                if st[:2] not in prev: prev[st[:2]] = (i, j, st[2])
    if (n, k) not in prev: return None
    out, cur = {}, (n, k)
    path = []
    while prev[cur]:
        i, j, kind = prev[cur]; path.append((i, j, kind)); cur = (i, j)
    for i, j, kind in reversed(path):
        if kind == '1-1': out[M[i]] = [list(d[j])]
        elif kind == '1-2': out[M[i]] = [list(d[j]), list(d[j + 1])]
        elif kind == '2-1': out[M[i]] = out[M[i + 1]] = [list(d[j])]
        elif kind == '2-2': out[M[i]] = [list(d[j])]; out[M[i + 1]] = [list(d[j + 1])]
        elif kind == 'dup' and M[i - 1] in out: out[M[i]] = out[M[i - 1]]
    return out

def main(src, report):
    data = json.load(open(src, encoding='utf-8'))
    by = collections.defaultdict(list)
    for w in sorted(data['words'], key=lambda x: (x['surah'], x['ayah'], x['word_no'])):
        by[(w['surah'], w['ayah'])].append((w['word'], w['irab']))
    mw = mushaf_words()
    stat = collections.Counter(); skipped = []
    for s in range(1, 115):
        p = f'data/w/{s:03d}.json'
        if os.path.exists(p): old = json.load(open(p, encoding='utf-8'))
        else: old = json.load(gzip.open(p + '.gz', 'rt', encoding='utf-8'))
        new = {}
        for (ss, a) in sorted(k for k in mw if k[0] == s):
            m = mw[(s, a)]
            prev = old.get(str(a)) or []
            # نص الكلمة والتصريف من الملف السابق، وهو مرتب بكلمات المصحف نفسها
            keep = {i: prev[n] for n, i in enumerate(sorted(m))} if len(prev) == len(m) else {}
            amap = align(m, by.get((s, a), []))
            if amap is None:
                stat['ayah_skip'] += 1
                skipped.append(f'{s}:{a}\tالمصحف: {" ".join(m[i] for i in sorted(m))}\n\tالإعراب: {" ".join(w for w, _ in by.get((s, a), []))}')
            else:
                stat['ayah_ok'] += 1
            words = []
            for i in sorted(m):
                k = keep.get(i)
                text = k[0] if k else (clean(m[i]) if letters(m[i]) else '')
                ir = amap.get(i, 0) if amap else 0
                tas = k[2] if k else 0
                if ir: stat['word_irab'] += 1
                words.append([text, ir, tas])
            new[str(a)] = words
        raw = json.dumps(new, ensure_ascii=False, separators=(',', ':'))
        open(p, 'w', encoding='utf-8').write(raw)
    print(dict(stat))
    if report:
        open(report, 'w', encoding='utf-8').write(
            f'آيات لم تتطابق كلماتها فبقيت بلا إعراب: {len(skipped)}\n\n' + '\n\n'.join(skipped) + '\n')
        print('التقرير:', report)

if __name__ == '__main__':
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
