#!/usr/bin/env python3
"""إصلاح الآيات في نص ابن عثيمين المكتوبة بغير ﴿ ﴾.
يعالج: ( ) و(( )) والأقواس الناقصة أو الزائدة أو المقلوبة، و« » و" " و[ ]، والآية التي بعدها مرجع (البقرة: ٥٠) ولو بلا أقواس.
- يبحث عن كل مقطع يطابق القرآن خارج ﴿ ﴾ (٤ كلمات فأكثر؛ كلمتان فأكثر إن تبعه مرجع).
- يشترط للتحويل: مرجع بعده، أو قوس فتح وقوس إغلاق حول المقطع. وما كان بقوس واحد (غالبًا كلام المؤلف داخل القوس) يُترك ويُكتب في /tmp/uth-brackets-review.txt
- يحوّله إلى ﴿ ﴾ ويحذف أقواسه القديمة، ويشكّل الكلمات غير المشكّلة من نص القرآن دون تغيير حروف المؤلف.
- المرجع بعده ( ) يصير [ ] كباقي التفسير، و﴿الكهف: ٣﴾ (مرجع بأقواس آية) يصير [الكهف: ٣].
الاستعمال: python3 tools/fix-uthaymeen-brackets.py [--dry]   (من جذر المستودع)"""
import json, re, sys, collections, difflib

DRY = '--dry' in sys.argv
Q = json.load(open('data/quran.json', encoding='utf8'))
MARK = re.compile(r'[ۖ-ۜ۞۩‏]')
HARAKA = re.compile(r'[ً-ْ]')
ALLD = re.compile(r'[ً-ٰٟۖ-ۭـ]')
LET = re.compile(r'[ء-ؿف-يٱ]')   # دون التطويل ـ
DIAC = re.compile(r'[ً-ٰٟ]')


def lk(w):
    w = ALLD.sub('', w)
    w = re.sub(r'[اأإآٱءؤئويى]', '', w)
    return w.replace('ة', 'ه')


def canon(c):
    return {'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه'}.get(c, c)


def units_of(word):
    out = []
    for ch in word:
        if LET.match(ch):
            out.append([ch, ''])
        elif HARAKA.match(ch) and out:
            out[-1][1] += ch
    return out


def put_diac(tw, qw):
    qw = re.sub('ـ([ً-ْ]*)[ٕٔ]', r'ء\1', qw)   # ـَٔ = همزة بحركتها
    qw = re.sub('ءَا', 'آ', qw).replace('ـ', '').replace('ٰ', 'ا')   # ألف الخنجر تصير ألفًا ليطابق رسم المؤلف
    tl = [c for c in tw if LET.match(c)]
    qu = units_of(qw)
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
                d = ''.join(sorted(d, key=lambda z: 0 if z == 'ّ' else 1))
                res.append(d)
    out = ''.join(res)
    if re.search(r'[ٌٍ]ا', out):      # تنوين ضم/كسر قبل ألف: رسم المؤلف يخالف القرآن، نتركه كما هو
        return None
    return out


# ── فهرس القرآن ──
STREAM = {}
IDX4 = collections.defaultdict(list)
IDX2 = collections.defaultdict(list)
counts = Q['counts']
for s in range(1, 115):
    st = []
    n = counts[str(s)] if isinstance(counts, dict) else counts[s - 1]
    for a in range(1, n + 1):
        k = f'{s}:{a}'
        ws = [MARK.sub('', x) for x in Q['text'][k].split()]
        ws = [x for x in ws if x.strip()]
        if len(ws) != len(Q['norm'][k].split()):
            continue
        for w in ws:
            st.append((a, lk(w), w))
    STREAM[s] = st
for s, st in STREAM.items():
    for i in range(len(st)):
        if i + 3 < len(st):
            IDX4[tuple(x[1] for x in st[i:i + 4])].append((s, i))
        if i + 1 < len(st):
            IDX2[(st[i][1], st[i + 1][1])].append((s, i))

OPEN = set('(«"“[')
CLOSE = set(')»"”]')
BR = set('()«»"“”[]')
PUNCT = set('،؛.:؟!…')
SURA = r'(?:سورة\s+)?[ء-يٱً-ْ]+(?:\s+[ء-يٱً-ْ]+){0,2}'
NUM = r'[٠-٩0-9]+(?:\s*[-–ـ،]\s*[٠-٩0-9]+)*'
REF = re.compile(r'\s*[(\[]\s*(' + SURA + r'\s*[:：]\s*(?:من\s+)?(?:الآية\s*|آية\s*|الآيتان\s*|الآيات\s*)?' + NUM + r')\s*[)\]]')
REF_IN_VERSE = re.compile(r'﴿\s*(' + SURA + r'\s*[:：]\s*(?:من\s+)?(?:الآية\s*)?' + NUM + r')\s*﴾')
EXCLUDE = ('ثلاثة لا يكلمهم الله',)   # حديث يوافق آية في بعض ألفاظه
STOP = {lk(x.replace(' ', '')) for x in ('لا اله الا الله', 'لا إله إلا الله', 'لا اله الا هو', 'لا إله إلا هو')}
STOP = {x for x in STOP}
STATS = collections.Counter()
REVIEW = []


def inside_mask(t):
    m, d = [False] * len(t), False
    for i, c in enumerate(t):
        if c == '﴿':
            d = True
        m[i] = d
        if c == '﴾':
            d = False
    return m


def build_units(t):
    """وحدات كلمات: كلمة ذات مفتاح فارغ (يا، أو، ها) تُدمج مع التي بعدها كما في رسم المصحف."""
    inside = inside_mask(t)
    toks = [(m.start(), m.end()) for m in re.finditer(r'\S+', t)]
    info = []
    for s, e in toks:
        w = t[s:e]
        ls = [i for i, c in enumerate(w) if LET.match(c) or DIAC.match(c)]
        if not ls:
            info.append(None)
            continue
        cs, ce = s + ls[0], s + ls[-1] + 1
        core = ''.join(c for c in t[cs:ce])
        info.append((cs, ce, core, inside[s]))
    units, i = [], 0
    while i < len(toks):
        if info[i] is None:
            units.append(None)
            i += 1
            continue
        cs, ce, core, ins = info[i]
        key = lk(core)
        if re.sub(r'[ً-ٰٟ]', '', core) in ('يا', 'ها') and i + 1 < len(toks) and info[i + 1] is not None and not info[i + 1][3] and not ins:
            cs2, ce2, core2, _ = info[i + 1]
            units.append({'cs': cs, 'ce': ce2, 'core': core + ' ' + core2, 'key': lk(core + core2), 'ins': False})
            i += 2
            continue
        units.append({'cs': cs, 'ce': ce, 'core': core, 'key': key, 'ins': ins})
        i += 1
    return units


def find_runs(units, t):
    runs, i, n = [], 0, len(units)
    brk = [False] * n          # brk[j]: قوس بين الوحدة j والتي بعدها (يقطع المقطع)
    for j in range(n - 1):
        if units[j] and units[j + 1] and any(c in BR for c in t[units[j]['ce']:units[j + 1]['cs']]):
            brk[j] = True
    while i < n:
        u = units[i]
        if u is None or u['ins'] or not u['key']:
            i += 1
            continue
        best, short = None, False
        for width, idx in ((4, IDX4), (2, IDX2)):
            if i + width > n:
                continue
            if not all(units[j] and units[j]['key'] and not units[j]['ins'] for j in range(i, i + width)):
                continue
            if any(brk[j] for j in range(i, i + width - 1)):
                continue
            kk = tuple(units[j]['key'] for j in range(i, i + width))
            for sr, p in idx.get(kk, []):
                st = STREAM[sr]
                m = width
                while i + m < n and p + m < len(st) and not brk[i + m - 1] and units[i + m] and units[i + m]['key'] == st[p + m][1] and not units[i + m]['ins']:
                    m += 1
                if best is None or m > best[0]:
                    best = (m, sr, p)
            if best:
                short = width == 2
                break
        if best:
            if not short:
                while runs and runs[-1][2] and runs[-1][1] > i:   # قصير يتداخل مع هذا الطويل: يُحذف
                    runs.pop()
                runs.append((i, i + best[0], False))
                i += best[0]
            else:
                if not runs or runs[-1][1] <= i:
                    runs.append((i, i + best[0], True))
                i += 1
        else:
            i += 1
    return runs


def hits_for(units, a, b):
    kk = [units[j]['key'] for j in range(a, b)]
    nw = b - a
    cand = IDX4.get(tuple(kk[:4]), []) if nw >= 4 else IDX2.get(tuple(kk[:2]), [])
    out = []
    for s, i in cand:
        st = STREAM[s]
        if i + nw <= len(st) and all(st[i + j][1] == kk[j] for j in range(nw)):
            out.append((s, i))
    return out


def vocalize(cores, hits, surah, frm, to):
    outs = {}
    for s, i in hits:
        st = STREAM[s]
        ws = []
        for j, core in enumerate(cores):
            nl = len(LET.findall(core))
            if nl and len(HARAKA.findall(core)) >= 0.6 * nl:
                ws.append(core)           # تشكيل المؤلف تام: يبقى
                continue
            bare = re.sub(r'[ً-ْٰ]', '', core)
            r = put_diac(bare, st[i + j][2])
            ws.append(r if r else core)
        outs.setdefault(tuple(ws), []).append(s == surah and frm <= st[i][0] <= to)
    if not outs:
        return None
    if len(outs) == 1:
        return list(next(iter(outs)))
    inr = [o for o, fl in outs.items() if any(fl)]
    if len(inr) == 1:
        return list(inr[0])
    ranked = sorted(outs.items(), key=lambda kv: -len(kv[1]))
    if len(ranked[0][1]) > len(ranked[1][1]):
        return list(ranked[0][0])          # الأكثر وروداً في القرآن
    return None


BI_NEXT = collections.defaultdict(set)   # (مفتاح الكلمة، مفتاح التالية) -> {الكلمة مشكّلة}
BI_PREV = collections.defaultdict(set)   # (مفتاح السابقة، مفتاح الكلمة) -> {الكلمة مشكّلة}
for _s, _st in STREAM.items():
    for _i in range(len(_st)):
        if _i + 1 < len(_st):
            BI_NEXT[(_st[_i][1], _st[_i + 1][1])].add(_st[_i][2])
            BI_PREV[(_st[_i][1], _st[_i + 1][1])].add(_st[_i + 1][2])


def skel(w):
    return ''.join(canon(c) for c in w if LET.match(c))


def fill_unvocalized(body):
    """كلمة بلا حركات داخل آية: نكمّلها من القرآن بشرط وجود جارتها المطابقة وهيكل حروفها نفسه."""
    ws = body.split(' ')
    for i, w in enumerate(ws):
        core = re.sub(r'^[^ء-يٱ]*|[^ء-يٱً-ٰٟ]*$', '', w)
        if len(LET.findall(core)) < 1 or HARAKA.search(core):
            continue
        k = lk(core)
        cands = set()
        if i + 1 < len(ws):
            nk = lk(re.sub(r'[^ء-يٱً-ٰٟ]', '', ws[i + 1]))
            cands |= {x for x in BI_NEXT.get((k, nk), ()) if skel(x) == skel(core)}
        if i > 0:
            pk = lk(re.sub(r'[^ء-يٱً-ٰٟ]', '', ws[i - 1]))
            cands |= {x for x in BI_PREV.get((pk, k), ()) if skel(x) == skel(core)}
        cands = {MARK.sub('', x) for x in cands}
        if len(cands) == 1:
            ws[i] = w.replace(core, next(iter(cands)))
    return ' '.join(ws)


INTRO = re.compile(r'(تعالى|سبحانه|عز وجل|عزّ وجل|قال الله|قوله|لقوله|قراءة|قرأ|الآية|وقال|يقول)[^()\n]{0,12}$')


def has_intro(t, pos):
    return bool(INTRO.search(t[max(0, pos - 40):pos].rstrip(' :،\t("«“[')))


def paren_depth(s):
    return s.count('(') - s.count(')')


def process(t, surah, frm, to):
    t = REF_IN_VERSE.sub(lambda m: '[' + m.group(1).strip() + ']', t)
    units = build_units(t)
    runs = find_runs(units, t)
    if not runs:
        return REF_IN_VERSE.sub(lambda m: '[' + m.group(1).strip() + ']', t)
    out, pos = [], 0
    runs = [r for r in runs]
    for ri, (a, b, _sh) in enumerate(runs):
        nw = b - a
        cs, ce = units[a]['cs'], units[b - 1]['ce']
        if cs < pos:
            continue
        # قبل المقطع
        m = re.search(r'(?:[ \t]|[(«"“\[)])*$', t[pos:cs])
        pre_cl = m.group(0)
        pre_start = cs - len(pre_cl)
        par_start = t.rfind('\n', 0, pre_start) + 1
        depth = paren_depth(t[par_start:pre_start])
        if depth > 0 and ')' in pre_cl:      # ) تُغلق قوسًا سابقًا: ليست فاتحة
            cut = pre_cl.index(')') + 1
            pre_cl = pre_cl[cut:]
            pre_start += cut
            depth = 0
        # بعد المقطع
        k, post_br, punct = ce, '', ''
        while k < len(t):
            c = t[k]
            if c in CLOSE:
                post_br += c
            elif c in PUNCT:
                punct += c
            elif c in ' \t':
                pass
            else:
                break
            k += 1
        # k قد تجاوز فراغًا؛ نرجع لآخر رمز مستهلك
        while k > ce and t[k - 1] in ' \t':
            k -= 1
        refm = None
        for kk in (k, ce):
            rm = REF.match(t, kk)
            if rm:
                refm = rm
                break
        has_ref = refm is not None
        pre_open = sum(1 for c in pre_cl if c in OPEN or (c == ')' and depth <= 0))
        has_open = pre_open > 0
        has_close = any(c in CLOSE for c in post_br)
        shortrun = nw < 4
        key = ''.join(units[j]['key'] for j in range(a, b))
        if shortrun and not has_ref:
            continue
        if key in STOP:
            continue
        if has_ref:
            ok = True
        elif has_open and has_close and (nw >= 5 or (nw == 4 and has_intro(t, pre_start))):
            ok = True
        else:
            if (has_open or has_close) and nw >= 4:
                REVIEW.append((surah, frm, ('قوس واحد %d' if not (has_open and has_close) else 'قصير بقوسين %d') % nw, t[max(0, cs - 30):ce + 30].replace('\n', ' ')))
            continue
        hits = hits_for(units, a, b)
        cores = [re.sub(r'\s+', ' ', units[j]['core']) for j in range(a, b)]
        voc = vocalize(cores, hits, surah, frm, to)
        if voc is None:
            STATS['ambiguous_unvocalized'] += 1
            REVIEW.append((surah, frm, 'التبس التشكيل (حُوِّل بلا تشكيل)', ' '.join(cores)))
            voc = cores
        # كلمات المقطع الداخلية: يجب أن تكون بلا أقواس بين الكلمات؛ نأخذ ما بين الوحدات كما هو
        body_parts = []
        for j in range(a, b):
            body_parts.append(voc[j - a])
            if j + 1 < b:
                gap = t[units[j]['ce']:units[j + 1]['cs']]
                gap = re.sub(r'[()«»"“”\[\]]', '', gap)
                if '\n' in gap:        # الآية لا تعبر الفقرات: نغلق ونفتح من جديد
                    body_parts.append('﴾' + gap.rstrip() + '\n' * 0 + gap[len(gap.rstrip()):] + '﴿')
                else:
                    body_parts.append(gap if gap.strip() else ' ')
        body = fill_unvocalized(''.join(body_parts))
        before = t[pos:pre_start]
        new = '﴿' + body + '﴾'
        end_at = k
        if has_ref:
            new += ' [' + re.sub(r'\s+', ' ', refm.group(1)).strip() + ']'
            end_at = refm.end()
            extra = pre_open - sum(1 for c in post_br if c in CLOSE)
            nxt_cs = units[runs[ri + 1][0]]['cs'] if ri + 1 < len(runs) else 10 ** 9
            while extra > 0 and end_at < len(t) and t[end_at] in ' )':
                if t[end_at] == ')':
                    if nxt_cs - end_at <= 4:     # هذا القوس فاتحة الآية التالية
                        break
                    extra -= 1
                end_at += 1
        else:
            end_at = ce
            need = max(1, pre_open)
            q = ce
            while q < len(t) and need > 0:
                if t[q] in CLOSE:
                    need -= 1
                    q += 1
                    end_at = q
                elif t[q] in ' \t' or t[q] in PUNCT:
                    q += 1
                else:
                    break
            punct_keep = ''.join(c for c in t[ce:end_at] if c in PUNCT)
            new += punct_keep
        out.append(before)
        if out[-1] and not out[-1][-1].isspace() or (not out[-1] and out[:-1] and not out[-2][-1:].isspace()):
            out[-1] += ' '
        out.append(new)
        nxt = t[end_at:end_at + 1]
        if nxt and (LET.match(nxt) or nxt in '﴿[(' or nxt.isdigit()):
            out.append(' ')
        pos = end_at
        STATS['converted'] += 1
        STATS['with_ref' if has_ref else 'bracketed'] += 1
    out.append(t[pos:])
    res = ''.join(out)
    return REF_IN_VERSE.sub(lambda m: '[' + m.group(1).strip() + ']', res)


def find_pairs(t):
    """أزواج الأقواس المتوازنة في الفقرة الواحدة: ( ) و« » و" " و“ ”."""
    pairs, stack = [], []
    qpos = []
    for i, c in enumerate(t):
        if c == '\n':
            stack = []
            qpos = []
        elif c in '(«':
            stack.append((c, i))
        elif c in ')»':
            if stack and stack[-1][0] == ('(' if c == ')' else '«'):
                o, oi = stack.pop()
                pairs.append((oi, i))
        elif c == '"':
            if qpos:
                pairs.append((qpos.pop(), i))
            else:
                qpos.append(i)
        elif c == '“':
            qpos.append(i)
        elif c == '”' and qpos:
            pairs.append((qpos.pop(), i))
    return sorted(pairs)


def process_pairs(t, surah, frm, to):
    """الآية بين قوسين متوازنين وفيها اختصار من المؤلف (كلمات لا تطابق القرآن): تُحوَّل إن غلب عليها نص القرآن."""
    units = build_units(t)
    runs = find_runs(units, t)
    if not runs:
        return t
    covered = {}
    for a, b, sh in runs:
        if sh:
            continue          # المقاطع القصيرة (كلمتان) لا تكفي دليلًا هنا
        for j in range(a, b):
            covered[j] = (a, b)
    if not covered:
        return t
    inside = inside_mask(t)
    reps, last_end = [], -1
    for oi, ci in find_pairs(t):
        if oi < last_end or inside[oi] or '\n' in t[oi:ci]:
            continue
        idxs = [j for j, u in enumerate(units) if u and oi < u['cs'] and u['ce'] <= ci]
        words = [j for j in idxs if units[j]['key']]
        match = [j for j in words if j in covered]
        rm0 = REF.match(t, ci + 1)
        need = 0.5 if rm0 else 0.85
        if len(match) < (4 if (rm0 or has_intro(t, oi)) else 5) or len(words) > 70 or len(match) / max(1, len(words)) < need:
            continue
        keytxt = ''.join(units[j]['key'] for j in words)
        if keytxt in STOP or any(x in t[oi:ci] for x in EXCLUDE):
            continue
        # كل مقطع مطابق يجب أن يقع داخل القوسين
        sub = sorted({covered[j] for j in match})
        if any(a < idxs[0] or b - 1 > idxs[-1] for a, b in sub):
            continue
        inner = t[oi + 1:ci]
        edits = []
        for a, b in sub:
            hits = hits_for(units, a, b)
            cores = [re.sub(r'\s+', ' ', units[j]['core']) for j in range(a, b)]
            voc = vocalize(cores, hits, surah, frm, to) or cores
            for j in range(a, b):
                edits.append((units[j]['cs'] - oi - 1, units[j]['ce'] - oi - 1, voc[j - a]))
        for x0, x1, w in sorted(edits, reverse=True):
            inner = inner[:x0] + w + inner[x1:]
        inner = fill_unvocalized(inner.strip())
        if re.search(r'[()«»"“”\[\]]', inner):
            continue
        end = ci + 1
        new = '﴿' + inner + '﴾'
        rm = REF.match(t, end)
        if rm:
            new += ' [' + re.sub(r'\s+', ' ', rm.group(1)).strip() + ']'
            end = rm.end()
        reps.append((oi, end, new))
        last_end = end
        STATS['paired'] += 1
        if len(match) != len(words):
            REVIEW.append((surah, frm, 'آية بها اختصار/كلمات بلا تشكيل', new))
    for oi, end, new in sorted(reps, reverse=True):
        pre = t[oi - 1:oi]
        post = t[end:end + 1]
        if pre and not pre.isspace():
            new = ' ' + new
        if post and LET.match(post):
            new += ' '
        t = t[:oi] + new + t[end:]
    return t


def fix_post_refs(t):
    """مرجع ( ) بعد ﴾ مباشرة يصير [ ] كباقي مراجع التفسير."""
    out, pos = [], 0
    for m in re.finditer('﴾', t):
        if m.end() < pos:
            continue
        gap_end = m.end()
        while gap_end < len(t) and t[gap_end] in ' \t':
            gap_end += 1
        if gap_end < len(t) and t[gap_end] == '(':
            rm = REF.match(t, gap_end)
            if rm and '\n' not in t[m.end():rm.end()]:
                out.append(t[pos:m.end()])
                out.append(' [' + re.sub(r'\s+', ' ', rm.group(1)).strip() + ']')
                pos = rm.end()
    out.append(t[pos:])
    return ''.join(out)


def main():
    changed = []
    for s in range(1, 115):
        f = f'data/s{s:03d}.json'
        d = json.load(open(f, encoding='utf8'))
        segs = d.get('src', {}).get('uthaymeen')
        if not segs:
            continue
        mod = False
        for x in segs:
            nt = process_pairs(x['t'], s, x['from'], x['to'])
            nt = process(nt, s, x['from'], x['to'])
            nt = fix_post_refs(nt)
            if nt != x['t']:
                x['t'] = nt
                mod = True
        if mod:
            changed.append(f)
            if not DRY:
                with open(f, 'w', encoding='utf8') as fh:
                    json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(dict(STATS))
    print('files changed:', len(changed))
    with open('/tmp/uth-brackets-review.txt', 'w', encoding='utf8') as fh:
        for s, fr, why, c in REVIEW:
            fh.write(f'{s}:{fr}\t{why}\t{c}\n')
    print('review:', len(REVIEW))


if __name__ == '__main__':
    main()
