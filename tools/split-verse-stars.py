#!/usr/bin/env python3
"""النجمة * داخل ﴿ ﴾ فاصل بين آيتين في كلام المؤلف: تُفصل كل آية بقوسها ﴿…﴾ ﴿…﴾ دون تغيير أي حرف.
الاستعمال: python3 tools/split-verse-stars.py [--dry]   (من جذر المستودع)"""
import json, re, sys
DRY = '--dry' in sys.argv
SPAN = re.compile(r'﴿([^﴾]*\*[^﴾]*)﴾')
LET = re.compile(r'[ء-ي]')
def split(m):
    parts = [p.strip() for p in re.split(r'\s*\*+\s*', m.group(1))]
    parts = [p for p in parts if p]
    if not parts or not any(LET.search(p) for p in parts): return m.group(0)
    return ' '.join('﴿' + p + '﴾' for p in parts)
tot = spans = 0; changed = []; ex = []
for s in range(1, 115):
    f = f'data/s{s:03d}.json'
    d = json.load(open(f, encoding='utf8')); segs = d.get('src', {}).get('uthaymeen')
    if not segs: continue
    mod = False
    for x in segs:
        t = x['t']
        n = len(SPAN.findall(t))
        if not n: continue
        nt = SPAN.sub(split, t)
        assert re.sub(r'[^ء-ي]', '', re.sub(r'[ً-ٰٟ]', '', nt)) == re.sub(r'[^ء-ي]', '', re.sub(r'[ً-ٰٟ]', '', t))
        assert nt.count('﴿') == nt.count('﴾')
        if nt != t:
            spans += n; x['t'] = nt; mod = True
            if len(ex) < 6: ex.append(SPAN.search(t).group(0)[:90] + '\n   -> ' + split(SPAN.search(t))[:110])
    if mod:
        changed.append(f)
        if not DRY: json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('spans split:', spans, 'files:', len(changed))
for e in ex: print(e)
json.dump(changed, open('/tmp/star-changed.json', 'w'))
