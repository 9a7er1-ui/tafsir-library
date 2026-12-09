#!/usr/bin/env python3
"""إصلاح بنية نص ابن عثيمين في data/sNNN.json (شغّله من جذر المستودع).
١) سورة البقرة: إعادة التقسيم حسب رؤوس الكتاب نفسها (الآية/الآيات في رأس واحد = مقطع واحد)،
   وبناء الرأس بين ﴿ ﴾ فقط بلا مرجع، وحذف كلمة «القرآن» الدخيلة.
٢) كل السور: دمج الأسطر المقطوعة (قطع الصفحات وسط الجملة) في فقرة واحدة، ودمج مقطعين متجاورين
   إذا كانت الجملة تتصل بينهما.
٣) فحص الأقواس ﴿ ﴾ وتقرير بما يبقى مختلًّا.
الاستعمال: python3 tools/fix-uthaymeen.py [--dry]"""
import json, glob, re, sys, collections

DRY = '--dry' in sys.argv
OPEN, CLOSE = '﴿', '﴾'          # ﴿ ﴾
DIAC = re.compile(r'[ً-ٰٟـ]')
VOC = re.compile(r'[ً-ٰٟ]')
AR = re.compile(r'[ء-ي]')
AD = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
SRC = 'uthaymeen'


def num(s):
    return int(s.translate(AD))


def vocal(p):
    a = len(AR.findall(p))
    return len(VOC.findall(p)) / a if a else 0


# ───────────────────────── ١) سورة البقرة ─────────────────────────
REF = re.compile(r'\(\s*(?:البقرة|الْبَقَرَةِ|البَقَرَة)\s*:\s*\(?\s*([٠-٩0-9]+)(?:\s*[-–]\s*([٠-٩0-9]+))?\s*\)*')
TAFSIR = re.compile(r'^\s*التفسير\s*:?[\s\.ـ]*$')
TAIL_TAFSIR = re.compile(r'\s*التفسير\s*:?[\s\.ـ]*$')


def is_hdr(p):
    s = p.strip()
    if len(s) < 25 or s == 'القرآن':
        return False
    if re.search(r'[:؛،]', REF.sub('', TAIL_TAFSIR.sub('', s))):
        return False
    return vocal(s) > 0.45


def strip_br(t):
    return re.sub(r'^[\s﴿﴾()\[\]*]+|[\s﴿﴾()\[\]*]+$', '', t)


def header_pieces(paras):
    """[(نص، من، إلى)] من فقرات الرأس؛ الأرقام None إن لم تكن في الرأس."""
    txt = ' '.join(TAIL_TAFSIR.sub('', p.strip()) for p in paras)
    out, last = [], 0
    for m in REF.finditer(txt):
        piece = strip_br(txt[last:m.start()])
        a = num(m.group(1))
        b = num(m.group(2)) if m.group(2) else a
        if piece:
            out.append([piece, a, b])
        last = m.end()
    rest = strip_br(txt[last:])
    if rest:
        out.append([rest, None, None])
    return out


def split_stars(pcs):
    """الفاصل «*» بين آيات الرأس يُستبدل بقوسين لكل آية."""
    res = []
    for p in pcs:
        for x in re.split(r'\s*\*\s*', p[0]):
            x = strip_br(x)
            if x:
                res.append(x)
    return res


def rebuild_baqarah(d):
    u = d['src'][SRC]
    paras = []
    for e in u:
        paras += e['t'].split('\n\n')
    H = []
    for i, p in enumerate(paras):
        if p.strip() == 'القرآن' or TAFSIR.match(p):
            continue
        prev_q = i > 0 and paras[i - 1].strip() == 'القرآن'
        next_t = i + 1 < len(paras) and TAFSIR.match(paras[i + 1]) is not None
        if is_hdr(p) or prev_q or (next_t and (REF.search(p) or vocal(p) > 0.3)):
            H.append(i)
    runs, cur = [], []
    for i in H:
        if cur and i == cur[-1] + 1:
            cur.append(i)
        else:
            if cur:
                runs.append(cur)
            cur = [i]
    if cur:
        runs.append(cur)
    segs = []
    for k, r in enumerate(runs):
        body_start = r[-1] + 1
        end = runs[k + 1][0] if k + 1 < len(runs) else len(paras)
        pre = r[0]
        body = [p for p in paras[body_start:end]]
        # «القرآن» الدخيلة قبل الرأس التالي
        while body and body[-1].strip() == 'القرآن':
            body.pop()
        body = [p for p in body if p.strip() != 'القرآن']
        body = ['التفسير:' if TAFSIR.match(p) else p for p in body]
        if not body or not body[0].startswith('التفسير'):
            body.insert(0, 'التفسير:')
        pieces = header_pieces([paras[i] for i in r])
        segs.append({'pieces': pieces, 'body': body, 'run': r})
    # المقدمة قبل أول رأس
    preface = [p for p in paras[:runs[0][0]] if p.strip() and p.strip() != 'القرآن']
    out = []
    prev_hi = 0
    for k, sg in enumerate(segs):
        pcs = sg['pieces']
        if k == 0 and all(p[1] is None for p in pcs):
            # الرأس الأول بلا مرجع: «بسم الله» ثم آية ١–٢ (المفصولة بـ «)»)
            raw = ' '.join(paras[i] for i in sg['run'])
            raw = TAIL_TAFSIR.sub('', raw)
            parts = [strip_br(x) for x in re.split(r'\)\s*\)?', raw) if strip_br(x)]
            pcs = [[x, None, None] for x in parts]
            lo, hi = 1, 2
        else:
            nums = [x for p in pcs for x in (p[1], p[2]) if x is not None]
            if nums:
                lo, hi = min(nums), max(nums)
            else:
                nxt = None
                for s2 in segs[k + 1:]:
                    n2 = [x for p in s2['pieces'] for x in (p[1], p[2]) if x is not None]
                    if n2:
                        nxt = min(n2)
                        break
                lo = prev_hi + 1
                hi = (nxt - 1) if nxt else lo
        header = ' '.join(OPEN + x + CLOSE for x in split_stars(pcs))
        head = [header]
        if k == 0 and preface:
            head += preface
        t = '\n\n'.join(head + sg['body'])
        out.append({'from': lo, 'to': hi, 't': t})
        prev_hi = hi
    return out


# ───────────────────────── ٢) دمج الأسطر المقطوعة ─────────────────────────
STRUCT = re.compile(
    r'^(?:قوله|وقوله|فقوله|الفوائد|فوائد|ومن فوائد|التفسير|القرآن|فإن قيل|فإن قال|فالجواب|الجواب|السؤال|مسألة|المسألة|فائدة|تنبيه|تتمة|خاتمة'
    r'|الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر|الأولى|الثانية|الثالثة|الرابعة|الخامسة|السادسة|السابعة'
    r'|أولا|أولاً|ثانيا|ثانياً|ثالثا|ثالثاً|رابعا|رابعاً|خامسا|خامساً|سادسا|سادساً|الوجه|وجه|القسم|الدليل|النوع|الصورة|الحال|الحالة|القاعدة|الضابط'
    r'|والمحظور|والخلاصة|الخلاصة|ويتفرع|ويستفاد|فيستفاد|ومنها\s*:|ومنها|ومن أمثلة|مثال|المثال|وفيه|الخلاصة|فصل|باب|ذكر|\[|\(|﴿\s*[٠-٩0-9]+\s*﴾|[٠-٩0-9]+\s*[-–.)\s]|[\*°•∗…]|\.\.\.|_)')
VERSE_LEAD = {'تعالى', 'سبحانه', 'وتعالى', 'الله', 'قوله', 'قال', 'بقوله', 'فقال', 'وقوله', 'ﷺ', 'وجل', 'عز'}
TERMINAL = re.compile(r'[.؟!:؟]\s*$|[\]\)\}﴾"”»]\s*$|…\s*$')
POETRY = re.compile(r'\.\.\.|…|∗|ـ{3,}|\*')


def plain(s):
    return DIAC.sub('', s)


def should_merge(a, b):
    a = a.rstrip()
    b = b.lstrip()
    if not a or not b:
        return False
    pa, pb = plain(a), plain(b)
    if TERMINAL.search(a):
        # فقرة تنتهي بـ «قوله تعالى:» وتليها آية: لا تُدمج هنا
        return False
    if len(pa) < 25 and not re.search(r'[،؛]', pa):
        return False                      # عنوان قصير
    if pa.strip() == 'القرآن' or pb.strip() == 'القرآن':
        return False
    if STRUCT.match(pb):
        return False
    if pb.startswith(OPEN):
        w = pa.split()
        if not (w and w[-1] in VERSE_LEAD):
            return False
    if POETRY.search(pa[-60:]) or POETRY.search(pb[:60]):
        return False
    if a[0] in '[(' and a[-1] in '])':
        return False
    return True


def merge_paras(paras):
    out = []
    n = 0
    for p in paras:
        if out and should_merge(out[-1], p):
            out[-1] = out[-1].rstrip() + ' ' + p.lstrip()
            n += 1
        else:
            out.append(p)
    return out, n


def merge_entry_text(t):
    paras = t.split('\n\n')
    out, n = merge_paras(paras)
    return '\n\n'.join(out), n


def first_para(t):
    return t.lstrip().split('\n\n')[0]


def last_para(t):
    return t.rstrip().split('\n\n')[-1]


def merge_entries(u):
    """يدمج المقطعين المتجاورين إن اتصلت الجملة بينهما."""
    out = [dict(u[0])]
    n = 0
    for e in u[1:]:
        prev = out[-1]
        if should_merge(last_para(prev['t']), first_para(e['t'])):
            prev['t'] = prev['t'].rstrip() + ' ' + e['t'].lstrip()
            prev['to'] = e['to']
            n += 1
        else:
            out.append(dict(e))
    return out, n


# ───────────────────────── ٣) فحص الأقواس ─────────────────────────
def bracket_issues(t):
    iss = []
    bal = 0
    for ch in t:
        if ch == OPEN:
            bal += 1
        elif ch == CLOSE:
            bal -= 1
        if bal < 0 or bal > 1:
            iss.append('تداخل أو إغلاق زائد')
            break
    if bal != 0 and not iss:
        iss.append('قوس غير مغلق')
    if '﴾﴿' in t.replace(' ', '') and False:
        pass
    return iss



def norm(t):
    t = DIAC.sub('', t).replace('ٱ', 'ا')
    t = re.sub('[أإآ]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'[^\u0621-\u064A ]', ' ', t)


def fix_open_quote(t):
    """«﴿N﴾ قوله تعالى: نص الآية: …» بلا قوسين (قطع الصفحة أفقدهما): تُعاد من نص الرأس."""
    paras = t.split('\n\n')
    if len(paras) < 2 or not paras[0].startswith(OPEN):
        return t, 0
    ayat = [norm(x) for x in re.findall(OPEN + r'(.*?)' + CLOSE, paras[0])]
    n = 0
    for i, p in enumerate(paras[1:], 1):
        m = re.match(r'^(﴿\s*[٠-٩0-9]+\s*﴾\s*(?:وقوله|قوله)\s*(?:تعالى)?\s*:\s*)(?!\s*﴿)(.+)$', p, re.S)
        if not m:
            continue
        body = m.group(2)
        # أطول بادئة من الكلمات تطابق بداية إحدى آيات الرأس
        words = body.split(' ')
        best = 0
        for k in range(len(words), 1, -1):
            cand = norm(' '.join(words[:k]).rstrip(':؛،.')).split()
            if len(cand) >= 3 and any(' '.join(a.split()).startswith(' '.join(cand)) for a in ayat):
                best = k
                break
        if best:
            q = ' '.join(words[:best])
            tail = ''
            mm = re.match(r'^(.*?)([:؛،.]+)$', q)
            if mm:
                q, tail = mm.group(1), mm.group(2)
            rest = ' '.join(words[best:])
            paras[i] = m.group(1) + OPEN + q + CLOSE + tail + (' ' + rest if rest else '')
            n += 1
    return '\n\n'.join(paras), n


def clean_marks(t):
    t = re.sub(r'(:)\.(?=\s|$)', r'\1', t)
    t = t.replace('.؛', '؛').replace('.،', '،')
    return t


def star_header(t):
    """رأس السور القصيرة «﴿آية * آية﴾.»: قوسان لكل آية بلا نجمة."""
    paras = t.split('\n\n')
    p = paras[0].strip()
    if p.startswith(OPEN) and ' * ' in p:
        m = re.match(r'^' + OPEN + r'(.*)' + CLOSE + r'[\s.]*$', p, re.S)
        if m:
            parts = [x.strip() for x in re.split(r'\s*\*\s*', m.group(1)) if x.strip()]
            paras[0] = ' '.join(OPEN + x + CLOSE for x in parts)
            return '\n\n'.join(paras), 1
    return t, 0


def main():
    stats = collections.Counter()
    bad = []
    for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
        d = json.load(open(f, encoding='utf8'))
        u = d.get('src', {}).get(SRC)
        if not u:
            continue
        s = d.get('s')
        if s == 2:
            before = len(u)
            u = rebuild_baqarah(d)
            stats['مقاطع البقرة'] = len(u)
        # دمج الأسطر داخل كل مقطع (عدا الفاتحة: محاضرة مستقلة تُعالج لاحقًا)
        if s != 1:
            for e in u:
                e['t'], n = merge_entry_text(e['t'])
                stats['أسطر مدموجة'] += n
                e['t'], n = fix_open_quote(e['t'])
                stats['آيات أُعيد قوساها'] += n
                e['t'] = clean_marks(e['t'])
                if s != 2:
                    e['t'], n = star_header(e['t'])
                    stats['رؤوس بلا نجمة'] += n
            if s != 2:
                u, n = merge_entries(u)
                stats['مقاطع مدموجة'] += n
        for e in u:
            for p in e['t'].split('\n\n'):
                if bracket_issues(p):
                    bad.append((f[-8:-5], e['from'], e['to'], p[:90]))
        d['src'][SRC] = u
        if not DRY:
            with open(f, 'w', encoding='utf8') as fh:
                json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
    print(dict(stats))
    print('فقرات أقواسها مختلّة:', len(bad))
    for b in bad[:40]:
        print(b)


main()
