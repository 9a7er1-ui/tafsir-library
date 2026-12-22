#!/usr/bin/env python3
"""ضبط بدايات الآيات في «التحرير والتنوير» (src['tahrir'] في data/sNNN.json). شغّله من جذر المستودع.

المشكلة: النص مستورد بالصفحات، فكثير من المقاطع يبدأ بآخر كلام الآية السابقة قبل عنوان آيته
«[سُورَة … (N) : آيَة …]»، ومقدمة كل سورة (من «بسم الله… N- سُورَةُ …») في آخر السورة التي قبلها.
الحل: يُوصل نص الكتاب كله بترتيبه، ثم يُقطع عند عنوان كل مقطع، وعند عنوان السورة لأول مقطع فيها.
لا يُغيَّر حرف من النص ولا أرقام المقاطع (from/to)؛ يتحقق في الآخر أن النص كله باقٍ.
الاستعمال: python3 tools/fix-tahrir-seams.py [--apply]
بعد --apply: build-search-index.py ثم pack-data.py وأضف الملفات المتغيرة إلى STALE في sw.js."""
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')
AR = '٠١٢٣٤٥٦٧٨٩'
num = lambda s: int(''.join(str(AR.index(c)) for c in s))
H = re.compile(r'(?:\[[٠-٩]+\])?\[سُورَة\s+[^\]:\(\[]*\(([٠-٩]+)\)\s*:\s*[^\]٠-٩]*([٠-٩]+)')
apply = '--apply' in sys.argv
D, segs = {}, []
for s in range(1, 115):
    D[s] = json.load(open(f'data/s{s:03d}.json', encoding='utf-8'))
    for i, x in enumerate(D[s]['src']['tahrir']): segs.append((s, i, x))
# النص كله موصولًا
parts, starts, pos = [], [], 0
for k, (s, i, x) in enumerate(segs):
    if k: parts.append(' '); pos += 1
    starts.append(pos); parts.append(x['t']); pos += len(x['t'])
T = ''.join(parts)
cuts, notes = [0], []
for k in range(1, len(segs)):
    s, i, x = segs[k]
    lo, hi = cuts[-1] + 1, (starts[k + 1] if k + 1 < len(segs) else len(T))
    c = None
    for m in H.finditer(T, lo, hi):
        if num(m.group(1)) == s and num(m.group(2)) == x['from']: c = m.start(); break
    if c is None:
        c = starts[k]; notes.append(f'سورة {s} آية {x["from"]}: لا عنوان، بقي الحدّ كما كان')
    if i == 0:   # أول مقطع في السورة: مقدمتها قبله
        t = r'(?<![٠-٩])' + ''.join(AR[int(d)] for d in str(s)) + r'\s*-\s*سُورَة'
        ms = list(re.finditer(t, T[cuts[-1] + 1:c]))
        if ms:
            c = cuts[-1] + 1 + ms[-1].start()
            b = re.search(r'بِ?سْ?مِ?\s[^\n]{0,40}$', T[c - 60:c].rstrip())   # البسملة قبل العنوان
            if b: c = c - 60 + b.start()
        else: notes.append(f'سورة {s}: لم أجد عنوان السورة، بدأت من عنوان الآية الأولى')
    cuts.append(c)
cuts.append(len(T))
changed = set(); moved = 0
for k, (s, i, x) in enumerate(segs):
    t = T[cuts[k]:cuts[k + 1]].strip()
    if t != x['t']:
        moved += 1; changed.add(s); x['t'] = t
old = re.sub(r'\s+', '', T); new = re.sub(r'\s+', '', ''.join(x['t'] for _, _, x in segs))
assert old == new, 'النص تغيّر!'
print('مقاطع:', len(segs), '| تغيّر:', moved, '| سور:', len(changed))
print('ملاحظات:', len(notes)); [print(' ', n) for n in notes]
if apply:
    for s in sorted(changed):
        json.dump(D[s], open(f'data/s{s:03d}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('كُتبت:', ' '.join(f's{s:03d}' for s in sorted(changed)))
