#!/usr/bin/env python3
"""يستورد كتب إعراب القرآن من ملفات الموسوعة القرآنية (quranpedia.net/dumps) إلى data/sNNN.json
ويضعها في src تحت المفاتيح: irab_jadwal (الجدول) وirab_daas (إعراب القرآن للدعاس) وirab_mujtaba (المجتبى).
الاستعمال (من جذر المستودع):
    python3 tools/import-irab.py <مجلد فيه e3rab-book-1772.json.gz وغيرها>
ثم: python3 tools/build-search-index.py && python3 tools/pack-data.py
المصدر: الموسوعة القرآنية quranpedia.net — الاستعمال داخل التطبيق لا يشترط الإسناد، ونذكره في الواجهة تأدبًا."""
import sys, os, re, json, gzip, html, glob

AR = '٠١٢٣٤٥٦٧٨٩'
def num(s): return int(''.join(str(AR.index(c)) for c in s))
def ar(n): return ''.join(AR[int(c)] for c in str(n))

BOOKS = {  # رقم الكتاب في الموسوعة -> مفتاح src
    '1772': 'irab_jadwal',
    '316': 'irab_daas',
    '180': 'irab_mujtaba',
}

def load(d, book):
    p = os.path.join(d, f'e3rab-book-{book}.json.gz')
    return json.load(gzip.open(p, 'rt', encoding='utf-8'))

def chunks(data):
    seen, out = set(), []
    for x in data['ayahs']:
        for c in x.get('content') or []:
            if c['text'] in seen: continue
            seen.add(c['text']); out.append((x['surah'], x['ayah'], c))
    return out

def clean(t):
    t = t.replace('\r', '')
    t = re.sub(r"<table class=.poem.>(.*?)</table>",
               lambda m: ' '.join(re.sub(r'<[^>]+>', '', x) for x in re.findall(r'<td>(.*?)</td>', m.group(1), flags=re.S)), t, flags=re.S)
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'</?p[^>]*>', '\n', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    return PAGEHDR.sub('\n' + PB + '\n', t)

PAGEHDR = re.compile(r'(?:جدول في إعراب القرآن\s*[،,]\s*)?ج\s*[٠-٩]+\s*[،,]\s*ص\s*:\s*[٠-٩]+')
PB = '\u0002'   # علامة نهاية صفحة المطبوع: نصل ما انقطع بسببها
PAGEMARK = re.compile(r'\s*-\[[٠-٩]+\]-\s*')
FOOT = re.compile(r'^\s*\([٠-٩]+(?:\s*[،,\-–]\s*[٠-٩]+)*\)\s')
SURAH_HEAD = re.compile(r'^سورة\s+\S+(?:\s+\S+){0,3}$')
SURAH_SUB = re.compile(r'^(?:آياتها\s.{1,30}|من الآية\s.{1,140}|المقدمة|انتهى الجزء\s.{1,70}|الجزء\s\S+|بقية سورة\s.{1,60})$')
TERM = tuple('.:؟!»)]…؛')
HEAD = re.compile(r'^(الإعراب|الصرف|البلاغة|الفوائد|الفتح|اللغة|الحواشي)\s*:?\s*$')
MK = re.compile(r'\[?\s*سورة ([^\(\]\[\n]{1,40}?)\s*\(([٠-٩]+)\)\s*:\s*(?:آية|الآيات|آيات)\s*([٠-٩]+)(?:\s*(?:إلى|الى)\s*([٠-٩]+))?\s*\]')
FN = '\u0001'

def tidy(raw, to=None, verse_end=None):
    """ينظّف نص مقطع: يحذف ترويسات الصفحات وعناوين السور والآية المنقولة في أوله، ويجمع الحواشي في الآخر."""
    lines = [l.strip() for l in raw.split('\n')]
    lines = [l for l in lines if l]
    # عناوين السور (سورة X ثم «آياتها N» أو «من الآية ..») التي تتسلل من الصفحة التالية
    keep = []
    for i, l in enumerate(lines):
        nxt = next((m for m in lines[i + 1:] if not m.startswith(FN) and m != PB), None)
        if SURAH_SUB.match(l): continue
        if SURAH_HEAD.match(l) and (nxt is None or SURAH_SUB.match(nxt) or SURAH_HEAD.match(nxt)): continue
        keep.append(l)
    lines = keep
    # حذف نص الآية المنقول في أول المقطع
    if verse_end:
        body0 = [l for l in lines if l != PB]
        for i, l in enumerate(body0[:14]):
            if verse_end(l):
                cut = body0[i + 1:]
                lines = cut; break
    body, foot, join = [], [], False
    for l in lines:
        if l == PB: join = True; continue
        if l.startswith(FN): foot.append(l.lstrip(FN)); continue
        if join and body and not body[-1].endswith(TERM) and not HEAD.match(l) and not FOOT.match(l) and not re.match(r'^[٠-٩]+\s*[-–]', l):
            body[-1] += ' ' + l
        else:
            body.append(l)
        join = False
    txt = body + (['الحواشي'] + foot if foot else [])
    return '\n'.join(txt).strip()

def mark_footnotes(text):
    out = []
    for l in text.split('\n'):
        l2 = PAGEMARK.sub(' ', l)
        out.append((FN + l2) if FOOT.match(l2) else l2)
    return '\n'.join(out)

def split_marker_book(data):
    full = '\n'.join(clean(c['text']) for _, _, c in chunks(data))
    full = mark_footnotes(full)
    ms = list(MK.finditer(full))
    res = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(full)
        s, a = num(m.group(2)), num(m.group(3))
        b = num(m.group(4)) if m.group(4) else a
        tail = '(' + ar(b) + ')'
        t = tidy(full[m.end():end], b, lambda l, tail=tail: l.rstrip().endswith(tail))
        res.append((s, a, b, t))
    return res

def split_mujtaba(data):
    res, cur = [], None
    def flush():
        if cur and cur['parts']:
            raw = '\n'.join(cur['parts'])
            t = tidy(mark_footnotes(raw), None, lambda l: '﴾' in l)
            res.append((cur['s'], cur['a'], cur['a'], t))
    for s, a, c in chunks(data):
        t = clean(c['text'])
        m = re.match(r'\s*([٠-٩]+)\s*-\s*﴿', t)
        if m:
            flush(); cur = {'s': s, 'a': num(m.group(1)), 'parts': [t]}
        elif cur:
            cur['parts'].append(t)
    flush()
    return res

def main(d):
    N = {}
    surahs = {}
    for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
        j = json.load(open(f, encoding='utf-8')); surahs[j['s']] = (f, j); N[j['s']] = j['n']
    for book, key in BOOKS.items():
        data = load(d, book)
        segs = split_marker_book(data) if book != '180' else split_mujtaba(data)
        per = {}
        bad = 0
        for s, a, b, t in segs:
            if len(t) < 3 or s not in N or a < 1 or b > N[s] or a > b:
                bad += 1; continue
            per.setdefault(s, []).append({'from': a, 'to': b, 't': t})
        cov = 0
        for s, (f, j) in surahs.items():
            arr = sorted(per.get(s, []), key=lambda x: (x['from'], x['to']))
            if arr: j['src'][key] = arr
            else: j['src'].pop(key, None)
            cov += len({a for x in arr for a in range(x['from'], x['to'] + 1)})
        print(f'{key}: مقاطع {sum(len(v) for v in per.values())} | آيات مغطاة {cov} من {sum(N.values())} | مهمل {bad}')
    for f, j in surahs.values():
        json.dump(j, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
