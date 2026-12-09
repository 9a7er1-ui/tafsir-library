#!/usr/bin/env python3
"""السعدي: أسطره في الملف مقطوعة بسطر جديد مفرد (٤٣٣١ موضعًا) والتطبيق يعرض كل سطر فقرة.
هنا تُدمج الأسطر المفردة في فقرة واحدة إلا بعد نهاية جملة تامة (. ؟ !) أو قبل رقم آية {١٠}.
الاستعمال: python3 tools/merge-saadi-lines.py [--dry]"""
import json, glob, re, sys
DRY = '--dry' in sys.argv
END = re.compile(r'[.؟!]["»”)\]}\s]*$')
NEXT_BREAK = re.compile(r'^\s*(\{\s*\d|\[\s*\d|[٠-٩0-9]+\s*[-–.)])')

def merge_par(p):
    lines = [l for l in p.split('\n')]
    out = []
    for l in lines:
        if out and out[-1].strip() and l.strip() and not END.search(out[-1].rstrip()) and not NEXT_BREAK.match(l):
            out[-1] = out[-1].rstrip() + ' ' + l.lstrip()
        else:
            out.append(l)
    return '\n'.join(out)

tot = 0
for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
    d = json.load(open(f, encoding='utf8')); ch = 0
    for x in d['src'].get('saadi', []):
        n0 = x['t'].count('\n')
        x['t'] = '\n\n'.join(merge_par(p) for p in x['t'].split('\n\n'))
        ch += n0 - x['t'].count('\n')
    if ch:
        tot += ch
        if not DRY:
            json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('أُزيلت', tot, 'فواصل أسطر', '(تجربة)' if DRY else '')
