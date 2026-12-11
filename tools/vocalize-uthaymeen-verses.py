#!/usr/bin/env python3
"""تشكيل كل ما بين ﴿ ﴾ في نص ابن عثيمين من نص القرآن نفسه، دون تغيير أي حرف.
يشمل المقتطفات القصيرة (كلمة فأكثر) والمتقطعة (بينها * أو ...). تُفضَّل مواضع الآية التي يشرحها المقطع (from..to)
ثم السورة نفسها، ثم القرآن كله إن اتفقت كل المواضع على تشكيل واحد أو غلب أحدها غلبة صريحة. وما التبس يُترك بلا تخمين.
كلمة مشكولة ≥٦٠٪ من حروفها يبقى تشكيل المؤلف فيها.
الاستعمال: python3 tools/vocalize-uthaymeen-verses.py [--dry] [--surah N] [--sample N]   (من جذر المستودع)"""
import importlib.util, json, re, sys, collections, random
spec = importlib.util.spec_from_file_location('fub', 'tools/fix-uthaymeen-brackets.py')
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
STREAM, lk, put_diac, LET, HARAKA = F.STREAM, F.lk, F.put_diac, F.LET, F.HARAKA
DRY = '--dry' in sys.argv
ONLY = int(sys.argv[sys.argv.index('--surah') + 1]) if '--surah' in sys.argv else None
SAMPLE = int(sys.argv[sys.argv.index('--sample') + 1]) if '--sample' in sys.argv else 0
STRIP = re.compile(r'[ً-ٰٟـ]')
SPAN = re.compile(r'﴿([^﴾]*)﴾')
IDX1 = collections.defaultdict(list)
for s, st in STREAM.items():
    for i, x in enumerate(st):
        IDX1[x[1]].append((s, i))
def canon_skel(w): return ''.join(F.canon(c) for c in w if LET.match(c) and F.canon(c) != 'ا')   # دون الألف: رسم المصحف يختلف عن رسم المؤلف فيها
import difflib
def norm(w, r3=False, ya=False):
    """هيكل الكلمة بعد توحيد الفروق الإملائية المعروفة بين رسم المؤلف ورسم المصحف.
    r3: حذف الواو قبل ألف الخنجر (الصلوة)؛ ya: «ىٰ» ألف (التوراة)."""
    w = re.sub('ـ([ً-ْ]*)[ٕٔ]', r'ء\1', w)
    w = w.replace('ۧ', 'ي')
    if r3: w = re.sub('و(?=[ًٌٍَُِّْ]*ٰ)', '', w)
    w = re.sub('ى(?=[ًٌٍَُِّْ]*ٰ)', '' if ya else 'ى', w)
    w = w.replace('ٰ', 'ا').replace('ـ', '')
    out = []
    for c in w:
        if not LET.match(c): continue
        c = {'أ': 'ء', 'إ': 'ء', 'ؤ': 'ء', 'ئ': 'ء', 'آ': 'ء', 'ٱ': 'ا', 'ى': 'ي', 'ة': 'ه'}.get(c, c)
        if c == 'ا': continue
        out.append(c)
    return ''.join(out)
def close(a, b):
    x = norm(a)
    cands = [b]
    if re.match('^(.{0,3}?)ٱل\u0651', b): cands.append(re.sub('ٱل', 'ٱلل', b, count=1))
    return any(x == norm(c, r3, ya) for c in cands for r3 in (False, True) for ya in (False, True))
ALT = {}   # «الليل»: يكتبها المصحف ٱلَّيْلِ بلام واحدة مشددة، ويكتبها المؤلف بلامين
for s_, st_ in STREAM.items():
    for i_, x_ in enumerate(st_):
        m_ = re.match('^(.{0,3}?)ٱل\u0651[\u064e\u064f\u0650]?(?=ي)', x_[2])
        if m_:
            w_ = re.sub('ٱل', 'ٱلل', x_[2], count=1)
            ALT[(s_, i_)] = lk(w_); IDX1[ALT[(s_, i_)]].append((s_, i_))
STATS = collections.Counter(); LEFT = collections.Counter(); SAMP = []

def hits(keys):
    """مواضع تسلسل المفاتيح في القرآن."""
    n = len(keys)
    out = []
    for s, i in IDX1.get(keys[0], ()):
        st = STREAM[s]
        if i + n <= len(st) and all(keys[j] in (st[i + j][1], ALT.get((s, i + j))) for j in range(1, n)):
            out.append((s, i))
    return out

def choose(units, a, b, surah, frm, to):
    """يرجع قائمة الكلمات مشكّلة للوحدات a..b أو None."""
    keys = [units[j]['key'] for j in range(a, b)]
    H = hits(keys)
    if not H: return None
    outs = {}
    for s, i in H:
        st = STREAM[s]; ws = []; bad = False
        for j in range(a, b):
            u = units[j]; qw = st[i + j - a][2]
            if ALT.get((s, i + j - a + 0)) == keys[j - a] and st[i + j - a][1] != keys[j - a]: qw = re.sub('ٱل', 'ٱلل', qw, count=1)
            if u['full']: ws.append(u['bare_or_orig']); continue
            if not close(u['bare'], qw): bad = True; break
            r = put_diac(u['bare'], qw)
            if r is None and not HARAKA.search(qw) and 'ٓ' in qw and canon_skel(u['bare']) == canon_skel(F.MARK.sub('', qw)):
                r = F.MARK.sub('', qw)          # فواتح السور: الٓمٓ، كٓهيعٓصٓ (علامة المدّ لا حركة)
            if r is None or re.search('[ً-ْ][ً-ْ]', r.replace('ّ', '')): bad = True; break
            ws.append(r)
        if bad: continue
        outs.setdefault(tuple(ws), []).append((s, st[i][0]))
    if not outs: return None
    def inr(h): return h[0] == surah and frm <= h[1] <= to
    def same_s(h): return h[0] == surah
    for pred in (inr, same_s, lambda h: True):
        pool = {o: [h for h in hs if pred(h)] for o, hs in outs.items()}
        pool = {o: h for o, h in pool.items() if h}
        if len(pool) == 1: return list(next(iter(pool)))
        if len(pool) > 1:
            rk = sorted(pool.items(), key=lambda kv: -len(kv[1]))
            if pred is not inr and len(rk[0][1]) >= 3 * len(rk[1][1]): return list(rk[0][0])
            return None
    return None

def do_span(body, surah, frm, to):
    toks = re.split(r'(\s+)', body)
    words = []   # فهرس التوكنات الحرفية
    for ti, t in enumerate(toks):
        if t.strip() == '': continue
        m = re.match(r'^([^ء-يٱ]*)(.*?)([^ء-يٱً-ٰٟ]*)$', t, re.S)
        pre, core, suf = m.groups()
        if not LET.search(core):
            words.append({'ti': ti, 'brk': True}); continue
        words.append({'ti': ti, 'pre': pre, 'core': core, 'suf': suf, 'brk': bool(re.search(r'\.\.\.|…|\*|[،؛؟.:]', suf + pre))})
    # وحدات: دمج «يا»/«ها» المجردة مع التالية
    units = []; brk_before = []
    i = 0; cut = True
    while i < len(words):
        w = words[i]
        if w.get('brk') and 'core' not in w:
            cut = True; i += 1; continue
        grp = [w]
        bare0 = STRIP.sub('', w['core'])
        if bare0 in ('يا', 'ها') and i + 1 < len(words) and 'core' in words[i + 1] and not w['brk']:
            grp.append(words[i + 1]); i += 1
        bare = ''.join(STRIP.sub('', g['core']) for g in grp)
        nl = len(LET.findall(bare)); nh = sum(len(HARAKA.findall(g['core'])) for g in grp)
        full = nl >= 1 and nh >= 0.6 * nl
        orig = ''.join(g['core'] for g in grp)
        units.append({'key': lk(bare), 'bare': bare, 'full': full, 'bare_or_orig': orig, 'grp': grp, 'cut': cut})
        cut = w['brk'] or grp[-1]['brk']
        i += 1
    n = len(units)
    if n == 0: return body, 0, 0
    newcore = {}   # ti -> core جديد
    done = [False] * n
    i = 0
    unv = 0
    while i < n:
        # أطول تسلسل متصل يبدأ من i
        j = i + 1
        while j < n and not units[j]['cut']: j += 1
        a, b = i, j
        res = None
        while b > a:
            res = choose(units, a, b, surah, frm, to)
            if res is not None: break
            b -= 1
        if res is None:
            i += 1; continue
        for k, r in zip(range(a, b), res):
            u = units[k]
            if r is None or r == u['bare_or_orig']: continue
            if u['full']: continue
            if len(u['grp']) == 1:
                newcore[u['grp'][0]['ti']] = r
            else:
                ls = len(LET.findall(STRIP.sub('', u['grp'][0]['core']))); cnt = 0; cutp = len(r)
                for q, ch in enumerate(r):
                    if LET.match(ch):
                        cnt += 1
                        if cnt == ls:
                            e = q + 1
                            while e < len(r) and HARAKA.match(r[e]): e += 1
                            cutp = e; break
                newcore[u['grp'][0]['ti']] = r[:cutp]; newcore[u['grp'][1]['ti']] = r[cutp:]
        i = b
    if not newcore: 
        return body, 0, sum(1 for u in units if not u['full'])
    for w in words:
        if w['ti'] in newcore and 'core' in w:
            toks[w['ti']] = w['pre'] + newcore[w['ti']] + w['suf']
    out = ''.join(toks)
    return out, len(newcore), 0

def process(t, surah, frm, to):
    def rep(m):
        body = m.group(1)
        if not LET.search(body): return m.group(0)
        STATS['spans'] += 1
        nb, n, _ = do_span(body, surah, frm, to)
        if n: STATS['changed'] += 1; STATS['words'] += n
        if SAMPLE and n and len(SAMP) < SAMPLE: SAMP.append((body, nb))
        return '﴿' + nb + '﴾'
    return SPAN.sub(rep, t)

def letters(t): return re.sub(r'[^ء-ي]', '', re.sub(r'[ً-ٰٟ]', '', t))
def main():
    changed = []
    for s in range(1, 115):
        if ONLY and s != ONLY: continue
        f = f'data/s{s:03d}.json'
        d = json.load(open(f, encoding='utf8'))
        segs = d.get('src', {}).get('uthaymeen')
        if not segs: continue
        mod = False
        for x in segs:
            nt = process(x['t'], s, x['from'], x['to'])
            if nt != x['t']:
                assert letters(nt) == letters(x['t']), (s, x['from'])
                assert nt.count('﴿') == x['t'].count('﴿') and nt.count('﴾') == x['t'].count('﴾')
                x['t'] = nt; mod = True
        # ما بقي بلا تشكيل
        for x in segs:
            for m in SPAN.finditer(x['t']):
                for w in m.group(1).split():
                    c = re.sub(r'[^ء-يٱً-ٰٟ]', '', w)
                    if LET.search(c) and not HARAKA.search(c): STATS['bare_words'] += 1
        if mod:
            changed.append(f)
            if not DRY:
                with open(f, 'w', encoding='utf8') as fh: json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(dict(STATS)); print('files changed:', len(changed))
    for a, b in SAMP: print('—', a, '\n ->', b)
if __name__ == '__main__': main()
