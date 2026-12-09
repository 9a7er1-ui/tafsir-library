#!/usr/bin/env python3
"""إصلاح تداخل تفسير الآيات عند حدود المقاطع في data/sNNN.json (شغّله من جذر المستودع).

المشكلة: كلام المفسّر عن آية ما قد يقع في آخر مقطع الآية التي قبلها (ويكمل في مقطعها)،
أو في أول مقطع الآية التي بعدها. الأداة تنقل الكتلة الزائدة إلى المقطع الصحيح دون تغيير حرف في النص.

القاعدة (محافظة): لا تُنقل كتلة إلا إذا بدأت بعنوان صريح، أي فقرة تبدأ بآية ﴿…﴾ أو (…) أو «…» أو "…"
(بعد عبارات مثل «قوله تعالى» و«القول في تأويل قوله»)، وتطابق نصّ آية في المقطع المجاور
أكثر مما تطابق آيات المقطع نفسه، ولا يعود المقطع بعدها إلى آياته.
- كتلة زائدة في آخر المقطع تتبع الآية التالية: تُنقل إلى أول المقطع التالي (T).
- كتلة زائدة في أول المقطع تتبع الآية السابقة: تُنقل إلى آخر المقطع السابق (L).
تُكرَّر الجولات حتى لا يبقى شيء ينقل (فقد تكون الإزاحة مسلسلة عبر عدة آيات).
ما لا يُحسم تلقائيًا (مقطع كله لآية مجاورة، أو عنوان يعود بعده المقطع لآياته) يُطبع تحت «غير محسوم» ولا يُمسّ.

الاستعمال:
  python3 tools/fix-ayah-seams.py            # فحص فقط، يطبع التقرير
  python3 tools/fix-ayah-seams.py --apply    # يطبّق ويكتب data/sNNN.json
  python3 tools/fix-ayah-seams.py --log out.txt   # يحفظ سجلًّا مفصّلًا بكل نقل
بعد --apply: شغّل python3 tools/build-search-index.py وأضف الملفات المتغيرة إلى STALE في sw.js."""
import json, glob, re, sys
from collections import defaultdict, Counter

APPLY = '--apply' in sys.argv
LOG = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
SRC = ['kathir', 'tabari', 'baghawi', 'qurtubi', 'saadi', 'mukhtasar', 'uthaymeen', 'adwa']

DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ]')
TOK = re.compile('[ء-يٱً-ٰٟۖ-ۭـ]+')


def skel(w):
    w = w.replace('ٱ', 'ا')
    w = DIAC.sub('', w)
    w = re.sub('[أإآ]', 'ا', w).replace('ة', 'ه').replace('ؤ', 'و')
    w = w.replace('ئ', 'ي').replace('ى', 'ي').replace('ء', '')
    return re.sub('[اوي]', '', w)


def toks(t):
    out = []
    for m in TOK.finditer(t):
        s = skel(m.group())
        if s:
            out.append((s, m.start()))
    return out


LEADW = set(skel(w) for w in (
    'قال قوله وقوله تعالى وتعالى عز وجل جل وعلا الله سبحانه المؤلف المصنف المفسر رحمه ثم وقال فقال '
    'عليه السلام الشيخ القول في تأويل ذكره ثناؤه ثناءه وقول وقيل قيل إلى الآية'
).split())
OPEN = {'﴿': '﴾', '(': ')', '{': '}', '«': '»', '"': '"', '“': '”'}
STRUCT_SEP = re.compile(r'^[\s*⁕∗•_\-–—.]*$')


def paras(t):
    out = []
    pos = 0
    for p in t.split('\n'):
        out.append((pos, pos + len(p), p))
        pos += len(p) + 1
    return out


def lead_quote(p):
    """يرجع (نص الاقتباس، هل هو بلا أقواس، رقم الآية إن ختم بـ(n)) أو None"""
    ps = p.lstrip()
    i = 0
    w = 0
    saw_qawl = False
    while w < 10:
        m = re.match(r'^[\s:،\-–—\d٠-٩./*\u200e]*([\u0621-\u064A\u0671\u064B-\u065F\u0670]+)', ps[i:])
        if not m:
            break
        sk = skel(m.group(1))
        if sk in LEADW or sk == '':
            if sk in QAWL:
                saw_qawl = True
            i += m.end()
            w += 1
        else:
            break
    rest = ps[i:].lstrip(' :،-–—\t\u200e*')
    if not rest:
        return None
    if rest[0] in OPEN:
        j = rest.find(OPEN[rest[0]], 1)
        if j < 0:
            return None
        return rest[1:j], False, None
    # عنوان بلا أقواس: آية مكتوبة بنصّها وتنتهي برقمها (١٠١)، أو بعد «قوله تعالى» صراحة
    if len(p) > 700:
        return None
    mnum = re.search(r'[(\[]\s*[-\s]*([\d٠-٩]+)\s*[-\s]*[)\]]\s*$', rest)
    if mnum:
        return rest[:mnum.start()], True, int(mnum.group(1).translate(AD))
    if saw_qawl:
        return rest, True, None
    return None


AD = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
QAWL = {skel('قوله'), skel('وقوله')}


def qmatch(qt, at):
    k = len(qt)
    if k == 0 or not at:
        return 0, None
    if k <= len(at):
        for i in range(len(at) - k + 1):
            if at[i:i + k] == qt:
                return 1.0, ('prefix' if i == 0 else 'sub')
    elif qt[:len(at)] == at:
        return 1.0, 'multi'
    bg = set(zip(qt, qt[1:]))
    if not bg:
        return 0, None
    cov = len(bg & set(zip(at, at[1:]))) / len(bg)
    return (cov, 'fuzzy') if cov >= 0.85 else (0, None)


NG = 4


def build_index(A):
    ix = defaultdict(set)
    for a, at in A.items():
        for i in range(len(at) - NG + 1):
            ix[tuple(at[i:i + NG])].add(a)
    return ix


def count_mentions(tt, ix, groups, lo, hi):
    """عدد مرات ذكر نص آيات كل مجموعة (4 كلمات متتالية) في الرموز بين الموضعين الحرفيين lo..hi"""
    gof = {}
    for g, rg in groups.items():
        for a in rg:
            gof.setdefault(a, g)
    c = Counter()
    for i in range(len(tt) - NG + 1):
        pos = tt[i][1]
        if pos < lo or pos >= hi:
            continue
        hit = ix.get(tuple(x[0] for x in tt[i:i + NG]))
        if not hit:
            continue
        gs = {gof[a] for a in hit if a in gof}
        if len(gs) == 1:
            c[next(iter(gs))] += 1
    return c


def best_in(qt, rng, A):
    b = (0, None, None)
    for a in rng:
        sc, ty = qmatch(qt, A[a])
        if sc > b[0] or (sc == b[0] and sc > 0 and ty == 'prefix' and b[1] != 'prefix'):
            b = (sc, ty, a)
    return b


def good(r, qt):
    sc, ty, a = r
    return sc >= 0.85 and (len(qt) >= 3 or ty == 'prefix')


def rng_of(seg):
    return range(seg['from'], seg['to'] + 1)


def info(t, A, rngs):
    out = []
    for st, en, p in paras(t):
        lq = lead_quote(p)
        if lq is None:
            out.append(None)
            continue
        q, bare, num = lq
        qt = [x[0] for x in toks(q)]
        if bare:
            if num is None:
                qt = qt[:14]
            if len(qt) < 5:
                out.append(None)
                continue
        elif len(qt) < 2:
            out.append(None)
            continue
        res = {}
        for k, r in rngs.items():
            b = best_in(qt, r, A)
            if bare:
                sc, ty, a = b
                ok = (a == num) if num is not None else (ty in ('prefix', 'multi'))
                if num is not None:
                    # الرقم يحدّد الآية: نقارن بها مباشرةً بعد توسيع التسامح (نسخ الآية قد يختلف رسمه)
                    if a != num:
                        if num in r:
                            sc2, ty2 = qmatch(qt, A[num])
                            if sc2 >= 0.7:
                                b = (max(sc2, 0.85), ty2 or 'fuzzy', num)
                                ok = True
                if not ok:
                    b = (0, None, None)
            res[k] = b
        out.append((st, qt, res))
    return out


def trim_sep(t):
    lines = t.rstrip().split('\n')
    while lines and STRUCT_SEP.match(lines[-1]):
        lines.pop()
    return '\n'.join(lines).rstrip()


def find_T(arr, i, A, ix):
    seg = arr[i]
    t = seg['t']
    nx = arr[i + 1]
    rngs = {'own': rng_of(seg), 'nx': rng_of(nx)}
    P = info(t, A, rngs)
    for j, x in enumerate(P):
        if not x:
            continue
        st, qt, res = x
        if good(res['nx'], qt) and res['nx'][0] > res['own'][0]:
            if j == 0 or st == 0:
                return ('whole', st, res['nx'][2])
            back = any(y and good(y[2]['own'], y[1]) and y[2]['own'][0] >= y[2]['nx'][0] for y in P[j + 1:])
            if back:
                return ('back', st, res['nx'][2])
            tt = toks(t)
            m = count_mentions(tt, ix, rngs, st, len(t) + 1)
            if m['own'] > 2 and not (m['nx'] >= 6 and m['nx'] >= 3 * m['own']):
                return ('own_mentions', st, res['nx'][2])
            if len(t) - st < 30 or st < 40:
                return ('tiny', st, res['nx'][2])
            return ('ok', st, res['nx'][2])
    return None


def find_L(arr, i, A, ix):
    seg = arr[i]
    t = seg['t']
    pv = arr[i - 1]
    rngs = {'own': rng_of(seg), 'pv': rng_of(pv)}
    P = info(t, A, rngs)
    x = P[0] if P else None
    if not x:
        return None
    st, qt, res = x
    if not (good(res['pv'], qt) and res['pv'][0] > res['own'][0]):
        return None
    cut = None
    for y in P[1:]:
        if y and good(y[2]['own'], y[1]) and y[2]['own'][0] >= y[2]['pv'][0]:
            cut = y[0]
            break
    if cut is None:
        return ('whole', len(t), res['pv'][2])
    tt = toks(t)
    m = count_mentions(tt, ix, rngs, 0, cut)
    if m['own'] > 2 and not (m['pv'] >= 6 and m['pv'] >= 3 * m['own']):
        return ('own_mentions', cut, res['pv'][2])
    if cut < 30 or len(t) - cut < 40:
        return ('tiny', cut, res['pv'][2])
    return ('ok', cut, res['pv'][2])


def process(path, stats, unresolved, log):
    d = json.load(open(path, encoding='utf-8'))
    s = d['s']
    n = d['n']
    qd = QURAN
    A = {a: [x[0] for x in toks(qd['text'][f'{s}:{a}'])] for a in range(1, n + 1)}
    ix = build_index(A)
    changed = False
    for src in SRC:
        arr = d['src'].get(src)
        if not arr or len(arr) < 2:
            continue
        for _ in range(8):
            moved = False
            # جولة نقل الأذيال إلى الأمام (تصاعديًا ليتسلسل النقل)
            for i in range(len(arr) - 1):
                r = find_T(arr, i, A, ix)
                if r and r[0] == 'ok':
                    cut = r[1]
                    t = arr[i]['t']
                    tail = t[cut:].rstrip()
                    arr[i]['t'] = trim_sep(t[:cut])
                    arr[i + 1]['t'] = tail + '\n\n' + arr[i + 1]['t'].lstrip()
                    stats[(src, 'T')] += 1
                    log.append(f"{s}\t{src}\tT\t[{arr[i]['from']}-{arr[i]['to']}] -> [{arr[i+1]['from']}-{arr[i+1]['to']}]\tayah {r[2]}\t{len(tail)} حرفًا\t{tail[:60]!r}")
                    moved = True
            # جولة نقل المقدّمات إلى الخلف (تنازليًا)
            for i in range(len(arr) - 1, 0, -1):
                r = find_L(arr, i, A, ix)
                if r and r[0] == 'ok':
                    cut = r[1]
                    t = arr[i]['t']
                    lead = t[:cut].rstrip()
                    arr[i - 1]['t'] = arr[i - 1]['t'].rstrip() + '\n\n' + lead
                    arr[i]['t'] = t[cut:].lstrip()
                    stats[(src, 'L')] += 1
                    log.append(f"{s}\t{src}\tL\t[{arr[i]['from']}-{arr[i]['to']}] -> [{arr[i-1]['from']}-{arr[i-1]['to']}]\tayah {r[2]}\t{len(lead)} حرفًا\t{lead[:60]!r}")
                    moved = True
            if not moved:
                break
            changed = True
        # ما بقي غير محسوم
        for i in range(len(arr)):
            if i + 1 < len(arr):
                r = find_T(arr, i, A, ix)
                if r and r[0] != 'ok':
                    unresolved.append((s, src, 'T', r[0], arr[i]['from'], arr[i]['to'], r[2]))
            if i > 0:
                r = find_L(arr, i, A, ix)
                if r and r[0] != 'ok':
                    unresolved.append((s, src, 'L', r[0], arr[i]['from'], arr[i]['to'], r[2]))
    if changed and APPLY:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    return changed, path


if __name__ == '__main__':
    QURAN = json.load(open('data/quran.json', encoding='utf-8'))
    stats = Counter()
    unresolved = []
    log = []
    changed_files = []
    for path in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
        ch, p = process(path, stats, unresolved, log)
        if ch:
            changed_files.append(p)
    print('الأجزاء المنقولة (نقل كتلة زائدة إلى المقطع الصحيح):')
    for src in SRC:
        print(f"  {src}: إلى الأمام {stats[(src, 'T')]}، إلى الخلف {stats[(src, 'L')]}")
    print(f"ملفات تغيّرت: {len(changed_files)}", '(طُبّق)' if APPLY else '(فحص فقط)')
    print(f"غير محسوم (لم يُمسّ): {len(unresolved)}")
    for u in unresolved[:200]:
        print('  ', u)
    if LOG:
        open(LOG, 'w', encoding='utf-8').write('\n'.join(log) + '\n')
        open(LOG + '.files', 'w', encoding='utf-8').write('\n'.join(changed_files) + '\n')
