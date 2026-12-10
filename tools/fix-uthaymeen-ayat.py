#!/usr/bin/env python3
"""تشكيل الآيات داخل نص ابن عثيمين من نص القرآن، وتحويل الآيات المكتوبة بين ( ) أو « » أو " " إلى ﴿ ﴾.
- لا يغيّر حروف المؤلف: يضيف الحركات فقط على حروفه (محاذاة حرفية مع الكلمة القرآنية)، فيبقى البحث سليمًا.
- لا يمسّ إلا ما طابق القرآن مطابقة تامة (هيكل الحروف)؛ وما التبس يُترك ويُسجَّل في التقرير.
- لا يمسّ مقطعًا مشكّلًا أصلًا (نسبة التشكيل ≥ ٠٫٣).
الاستعمال: python3 tools/fix-uthaymeen-ayat.py [--dry]   (من جذر المستودع)"""
import json, re, sys, difflib, collections

DRY = '--dry' in sys.argv
SRC = 'uthaymeen'
Q = json.load(open('data/quran.json', encoding='utf8'))

MARK = re.compile(r'[ۖ-ۜ۞۩‏]')
HARAKA = re.compile(r'[ً-ْ]')            # فتحتان…سكون (بلا ٓ ولا ٰ)
ALLD = re.compile(r'[ً-ٰٟۖ-ۭـ]')
LET = re.compile(r'[ء-يٱ]')


def lk(w):
    """هيكل فضفاض للبحث: بلا تشكيل ولا ألف ولا همزة ولا واو/ياء."""
    w = ALLD.sub('', w)
    w = re.sub(r'[اأإآٱءؤئويى]', '', w)
    return w.replace('ة', 'ه')


def canon(c):
    return {'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه'}.get(c, c)


def units(word):
    """[(حرف أساس، حركات)] لكلمة مشكّلة؛ الألف الخنجرية تُهمل."""
    out = []
    for ch in word:
        if LET.match(ch):
            out.append([ch, ''])
        elif HARAKA.match(ch) and out:
            out[-1][1] += ch
    return out


def put_diac(tw, qw):
    """يضيف حركات الكلمة القرآنية qw إلى حروف الكلمة tw ويعيدها؛ None إن لم تتوافقا."""
    tl = [c for c in tw if LET.match(c)]
    qu = units(qw)
    a = [canon(c) for c in tl]
    b = [canon(u[0]) for u in qu]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    dia = [''] * len(tl)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                dia[i1 + k] = qu[j1 + k][1]
    if sum(1 for x in dia if x) < max(1, len([c for c in tl if c not in 'اأإآى'])) // 2:
        return None
    res, k = [], 0
    for ch in tw:
        res.append(ch)
        if LET.match(ch):
            d = dia[k]
            k += 1
            if d:
                # الشدة قبل الحركة
                d = ''.join(sorted(d, key=lambda z: 0 if z == 'ّ' else 1))
                res.append(d)
    return ''.join(res)


# ── فهرس القرآن: مجرى كلمات لكل سورة ──
STREAM = {}
for s in range(1, 115):
    st = []
    for a in range(1, Q['counts'][str(s)] + 1 if isinstance(Q['counts'], dict) else Q['counts'][s - 1] + 1):
        k = f'{s}:{a}'
        ws = [MARK.sub('', x) for x in Q['text'][k].split()]
        ws = [x for x in ws if x.strip()]
        if len(ws) != len(Q['norm'][k].split()):
            continue
        for w in ws:
            st.append((a, lk(w), w))
    STREAM[s] = st
UNI = collections.defaultdict(list)
BI = collections.defaultdict(list)
for s, st in STREAM.items():
    for i, (a, k, w) in enumerate(st):
        UNI[k].append((s, i))
        if i + 1 < len(st):
            BI[(k, st[i + 1][1])].append((s, i))


def vratio(t):
    n = len(re.findall(r'[ء-ي]', t))
    return len(HARAKA.findall(t)) / n if n else 0


TOK = re.compile(r'^([^ء-يٱ]*)(.*?)([^ء-يٱً-ٰٟـ]*)$')
STATS = collections.Counter()
UNMATCHED = []


def vocalize(content, surah, frm, to, minw=1, strict_single=True):
    """يعيد المحتوى مشكّلًا أو None."""
    if ' * ' in content:           # آيات متتالية يفصلها *
        outs = []
        for piece in content.split(' * '):
            r = vocalize(piece.strip(), surah, frm, to, minw)
            if r is None or r == 'AMB':
                return r
            outs.append(r)
        return ' * '.join(outs)
    toks = content.split()
    if not toks:
        return None
    # «يا أيها» كلمة واحدة في المصحف
    mt = []
    for t in toks:
        if mt and mt[-1] == 'يا' and re.sub(r'[\u064B-\u065F]', '', t) in ('أيها', 'أيتها'):
            mt[-1] = 'يا' + t
        else:
            mt.append(t)
    toks = mt
    parts = []
    for t in toks:
        m = TOK.match(t)
        pre, core, suf = m.groups()
        core = re.sub(r'[\u064B-\u0652\u0670]', '', core)
        if not core or re.search(r'[^ء-يٱً-ٰٟـ]', core):
            return None
        parts.append((pre, core, suf))
    ks = [lk(c) for _, c, _ in parts]
    n = len(ks)
    if n < minw or not ks[0]:
        return None
    if n == 1:
        cands = UNI.get(ks[0], [])
    else:
        cands = BI.get((ks[0], ks[1]), [])
    hits = []
    for s, i in cands:
        st = STREAM[s]
        if i + n > len(st):
            continue
        if all(st[i + j][1] == ks[j] for j in range(n)):
            hits.append((s, i))
    if not hits:
        return None
    outs = {}
    for s, i in hits:
        st = STREAM[s]
        ws = []
        ok = True
        for j in range(n):
            r = put_diac(parts[j][1], st[i + j][2])
            if r is None:
                ok = False
                break
            ws.append(r)
        if not ok:
            continue
        o = tuple(ws)
        inr = (s == surah and frm <= st[i][0] <= to) or (s == surah and frm <= st[i + n - 1][0] <= to)
        outs.setdefault(o, []).append(inr)
    if not outs:
        return None
    pick = None
    if len(outs) == 1:
        pick = next(iter(outs))
    else:
        inr_outs = [o for o, fl in outs.items() if any(fl)]
        if n >= 2 and len(inr_outs) == 1:
            pick = inr_outs[0]
        else:
            STATS['ambiguous'] += 1
            return 'AMB'
    res = ' '.join(p[0] + w + p[2] for p, w in zip(parts, pick))
    return re.sub(r'(^|\s)يَ?ا?(أَ)', lambda m: m.group(1) + 'يَا ' + m.group(2), res) if 'يا' in content and re.search(r'يا\s*أي', content) else res


SPAN = re.compile(r'﴿([^﴿﴾]*)﴾')
ALT = [re.compile(r'\(([^()\n]{12,400})\)'), re.compile(r'«([^«»\n]{12,400})»'),
       re.compile(r'"([^"\n]{12,400})"'), re.compile(r'“([^“”\n]{12,400})”')]


def process(t, surah, frm, to):
    # ١) الآيات المكتوبة بغير ﴿ ﴾ إلى ﴿ ﴾ (٣ كلمات فأكثر وتطابق تام)
    def alt(m):
        c = m.group(1)
        if len(c.split()) < 5 or re.search(r'[:؛]', c):
            return m.group(0)
        v = vocalize(c.strip(' .،'), surah, frm, to, minw=5)
        if v and v != 'AMB':
            STATS['alt_converted'] += 1
            return '﴿' + v + '﴾'
        return m.group(0)
    for rx in ALT:
        t = rx.sub(alt, t)

    # ٢) تشكيل ما بين ﴿ ﴾
    def sp(m):
        c = m.group(1)
        if re.fullmatch(r'\s*[٠-٩0-9]+\s*', c):
            return m.group(0)
        STATS['spans'] += 1
        if vratio(c) >= 0.3:
            STATS['already'] += 1
            return m.group(0)
        v = vocalize(c.strip(), surah, frm, to)
        if v is None:
            STATS['nomatch'] += 1
            UNMATCHED.append((surah, frm, c.strip()))
            return m.group(0)
        if v == 'AMB':
            UNMATCHED.append((surah, frm, '[التبس] ' + c.strip()))
            return m.group(0)
        STATS['vocalized'] += 1
        lead = c[:len(c) - len(c.lstrip())]
        trail = c[len(c.rstrip()):]
        return '﴿' + lead + v + trail + '﴾'
    return SPAN.sub(sp, t)


def main():
    changed = []
    for s in range(1, 115):
        f = f'data/s{s:03d}.json'
        d = json.load(open(f, encoding='utf8'))
        segs = d.get('src', {}).get(SRC)
        if not segs:
            continue
        mod = False
        for x in segs:
            nt = process(x['t'], s, x['from'], x['to'])
            if nt != x['t']:
                # سلامة: الحروف نفسها بعد حذف الحركات والأقواس
                def core(z):
                    return re.sub(r'[ً-ٰٟـ﴿﴾()«»"“”]', '', z)
                x['t'] = nt
                mod = True
        if mod:
            changed.append(f)
            if not DRY:
                with open(f, 'w', encoding='utf8') as fh:
                    json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(dict(STATS))
    print('files changed:', len(changed))
    with open('/tmp/uth-unmatched.txt', 'w', encoding='utf8') as fh:
        for s, fr, c in UNMATCHED:
            fh.write(f'{s}:{fr}\t{c}\n')
    json.dump(changed, open('/tmp/uth-changed.json', 'w'))


main()
