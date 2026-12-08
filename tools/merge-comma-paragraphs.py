#!/usr/bin/env python3
"""دمج الفقرة المنتهية بفاصلة (،) مع التي تليها، لأن الجملة لا تنتهي بفاصلة.
الاستثناءات: الشعر والعناوين وقوائم النقاط وحوارات الأسئلة (ابن عثيمين) وجدول الإعراب والأضواء.
الاستعمال: python3 tools/merge-comma-paragraphs.py [--dry]"""
import json, glob, re, sys, collections

SRCS = ['kathir', 'qurtubi', 'saadi', 'uthaymeen', 'tabari', 'baghawi', 'mukhtasar']
DRY = '--dry' in sys.argv
# ما يبدأ به الفقرة التالية فيمنع الدمج (قوائم، حوار، عناوين، وصل الطبري)
NEXT_BAD = re.compile(r'^(\*|•|∗|…|\[سورة|كما\s*:\s*-|القول في|\d+\s*[-.)]|\(\s*\d+\s*\))')
POETRY = re.compile(r'(\.\.\.|∗∗∗|ـ{3,}|…)')
TERM = re.compile(r'،[\s"”»\]\)]*$')


DIAC = re.compile(r'[\u064B-\u065F\u0670\u0640]')
VERSE_LEAD = {'تعالى', 'سبحانه', 'وتعالى', 'الله', 'قوله', 'قال', 'بقوله', 'فقال', 'فنزلت', 'وقوله', 'ﷺ'}


def ok_verse(a, b):
    """فقرة بلا علامة ترقيم تنتهي بـ«قوله تعالى/فنزلت/ثم قال» وتليها آية ﴿…﴾: جملة واحدة."""
    a = a.rstrip()
    b = b.lstrip()
    if not a or not b.startswith('\ufd3f'):
        return False
    if re.search(r'[.:؟!؛،\]\)\}﴾"”»…?;]\s*$', a) or '\u2217' in a:
        return False
    return DIAC.sub('', a.split()[-1]) in VERSE_LEAD


NAMEW = {'عبد', 'أبو', 'أبي', 'أبا', 'ابن', 'بن', 'أم', 'أخو', 'ذو', 'ذي', 'بنت'}
CITE = re.compile(r'^\[[^\]\n]{1,40}:\s*[٠-٩0-9\s\-–،]+\]')
GRADE = re.compile(r'^(وهذا|هذا|وهو)\s+(حديث\s+)?(غريب|حسن|صحيح|ضعيف|منكر|موضوع|مرسل|منقطع)')
TERMP = re.compile(r'[.:؟!؛،\]\)\}﴾"”»…?;\-]\s*$')
PROPH = re.compile(r'ﷺ|صلى الله عليه|رسول الله|النبي|:\s*$')


def ok_extra(a, b):
    """أنواع قطع أخرى: اسم مقسوم، توثيق آية في فقرة مستقلة، فقرة تبدأ بفاصلة، اقتباس مفتوح، حكم على حديث."""
    a = a.rstrip()
    b = b.lstrip()
    if not a or not b or b == '* *' or a == '* *':
        return False
    if CITE.search(b) or b.startswith('،'):
        return True
    words = a.split()
    if words and DIAC.sub('', words[-1]) in NAMEW and not TERMP.search(a):
        return True
    q = a.rfind('"')
    if q >= 0 and a.count('"') % 2 == 1:
        tail = a[q + 1:]
        if len(tail) <= 120 and not re.search(r'[.؟!]', tail) and PROPH.search(DIAC.sub('', a[max(0, q - 60):q])):
            if '"' in b[:700] and b.count('"') % 2 == 1:
                return True
    if re.search(r'"\s*[.،]?\s*$', a) and GRADE.search(DIAC.sub('', b)):
        return True
    return False


def ok_pair(a, b):
    if ok_verse(a, b) or ok_extra(a, b):
        return True
    a = a.rstrip()
    b = b.lstrip()
    if not TERM.search(a) or not b:
        return False
    if NEXT_BAD.search(b) or POETRY.search(b) or POETRY.search(a[-60:]):
        return False
    # فقرة تالية قصيرة بلا علامة ترقيم ولا حرف جر ... تُعدّ عنوانًا
    if len(b) < 25 and not re.search(r'[،.؟:؛!]', b):
        return False
    return True


HEAD = re.compile(r'([.؟!])\s+((?:ذكر|فصل)\s[^.؟!:"\n]{3,80})$')


def split_heading(p):
    """عنوان جانبي ملتصق بآخر الفقرة («… والله المستعان. ذكر ما ورد في فضل الفاتحة») يُفصل في سطر مستقل."""
    plain, idx = '', []
    for i, ch in enumerate(p):
        if DIAC.match(ch):
            continue
        plain += ch
        idx.append(i)
    m = HEAD.search(plain)
    if not m:
        return p, 0
    cut = idx[m.start(2)]
    return p[:cut].rstrip() + '\n\n' + p[cut:], 1


def merge_text(t):
    parts = re.split(r'(\n+)', t)
    out = []
    n = 0
    i = 0
    while i < len(parts):
        cur = parts[i]
        while i + 2 < len(parts) and cur.strip() and ok_pair(cur, parts[i + 2]):
            cur = cur.rstrip() + ' ' + parts[i + 2].lstrip()
            i += 2
            n += 1
        out.append(cur)
        if i + 1 < len(parts):
            out.append(parts[i + 1])
        i += 2
    res = ''.join(out)
    return res, n


def main():
    tot = collections.Counter()
    changed = []
    for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
        d = json.load(open(f, encoding='utf8'))
        ch = 0
        for k in SRCS:
            for x in d.get('src', {}).get(k, []) or []:
                if isinstance(x, dict) and isinstance(x.get('t'), str):
                    t, n = merge_text(x['t'])
                    if k == 'kathir':
                        parts = re.split(r'(\n+)', t)
                        for i in range(0, len(parts), 2):
                            parts[i], h = split_heading(parts[i])
                            if h:
                                tot['عناوين'] += 1
                                n += 1
                        t = ''.join(parts)
                    if n:
                        x['t'] = t
                        ch += n
                        tot[k] += n
        if ch and not DRY:
            with open(f, 'w', encoding='utf8') as fh:
                json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
            changed.append(f)
    print(dict(tot), 'ملفات:', len(changed))
    if not DRY:
        with open('/tmp/changed_data.txt', 'w') as fh:
            fh.write('\n'.join(changed))


main()
