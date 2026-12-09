#!/usr/bin/env python3
"""دمج الفقرة التي تنتهي بفاصلة أو فاصلة منقوطة (، ؛) مع التي تليها في كل التفاسير (عدا السعدي: له أداته)،
إلا إذا بدأت التالية ببنية جديدة (رمز قائمة، رقم، نجمة، «حدثنا»…) أو كانت الأولى شعرًا.
الاستعمال: python3 tools/merge-after-comma.py [--dry]"""
import json, glob, re, sys
DRY = '--dry' in sys.argv
D = re.compile(r'[ً-ٰٟـ]')
C = re.compile(r'[،؛,;]["»”)\]}\s]*$')
POET = re.compile(r'\.\.\.|∗|؎')
STRUCT = re.compile(r'^[\s ]*(?:[•\-–—*#=؎]|[\d٠-٩]+\s*[-–.)\]:ـ]|\{\s*[\d٠-٩]|\[\s*[\d٠-٩]|(?:حدثنا|حدثني|أخبرنا|وحدثنا|وحدثني|التفسير\s*:|فصل|مسألة|باب)\b)')

def ok(a, b):
    a, b = a.rstrip(), b.lstrip()
    if not a or not b or not C.search(a): return False
    pa, pb = D.sub('', a), D.sub('', b)
    if POET.search(pa[-70:]) or POET.search(pb[:70]): return False
    if STRUCT.match(pb): return False
    if len(pa) < 12: return False
    return True

tot = 0; per = {}
for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
    d = json.load(open(f, encoding='utf8')); ch = 0
    for k, v in d['src'].items():
        if k in ('saadi', 'jadwal', 'qiraat', 'nashr', 'mukhtasar'): continue
        for x in v:
            out = []
            for p in x['t'].split('\n\n'):
                if out and ok(out[-1], p):
                    out[-1] = out[-1].rstrip() + ' ' + p.lstrip(); ch += 1; per[k] = per.get(k, 0) + 1
                else:
                    out.append(p)
            x['t'] = '\n\n'.join(out)
    if ch:
        tot += ch
        if not DRY: json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('دُمج', tot, per, '(تجربة)' if DRY else '')
