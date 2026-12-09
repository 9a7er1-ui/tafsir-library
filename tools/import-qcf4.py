#!/usr/bin/env python3
"""استيراد خط مصحف المدينة ١٤٤١هـ (QCF4، مجمّع الملك فهد) من مستودع quran-qcf4:
  python3 tools/import-qcf4.py /path/to/quran-qcf4
يكتب: mushaf/pNNN.json (بمخطط التطبيق نفسه؛ الحقل qpcV2 صار يحمل رموز QCF4 ويكفي رمز واحد للكلمة)،
data/qpc.json (آيات كاملة برموز QCF4)، data/fontmap.json (صفحة ← خط)، وينسخ fonts/QCF4_Hafs_NN_W.woff2 و QCF4_BSML.
السطر القصير (قبل رأس سورة أو نهاية السورة) يُعلَّم c:1 ليُوسَّط."""
import json, sys, os, shutil, glob
src = sys.argv[1]
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
fm = json.load(open(f'{src}/font-map.json'))
old_word, old_head = {}, {}
for f in glob.glob('mushaf/p[0-9][0-9][0-9].json'):
    d = json.load(open(f, encoding='utf8'))
    for l in d['lines']:
        if l['type'] == 'surah-header': old_head[l['surah']] = l['text']
        for w in l.get('words', []):
            parts = w['word'].split(' ')
            if len(parts) > 1 and any(c in '٠١٢٣٤٥٦٧٨٩0123456789' for c in parts[-1]): parts = parts[:-1]
            old_word[w['location']] = ' '.join(parts)
counts = json.load(open('data/quran.json'))['counts'] if 'counts' in json.load(open('data/quran.json')) else None
qpc = {}
for p in range(1, 605):
    d = json.load(open(f'{src}/pages/{p:03d}.json'))
    lines = []
    L = d['lines']
    for i, l in enumerate(L):
        w0 = l['words'][0]
        t = w0['type']
        if t == 'surah_header':
            sid = '%03d' % w0['sura']
            lines.append({'type': 'surah-header', 'text': old_head.get(sid, 'سورة ' + str(w0['sura'])), 'surah': sid}); continue
        if t == 'bismillah':
            lines.append({'type': 'basmala', 'qpcV2': w0['char'], 'f': w0['font']}); continue
        ws = []
        for x in l['words']:
            if x['type'] == 'word':
                loc = f"{x['verse_key']}:{x['position']}"
                ws.append({'location': loc, 'word': old_word.get(loc, x.get('text', '')), 'qpcV2': x['char']})
            elif x['type'] == 'end':
                s, a = x['verse_key'].split(':'); num = a.translate(AR)
                if ws and ws[-1]['location'].startswith(x['verse_key'] + ':') and ' ' not in ws[-1]['qpcV2']:
                    ws[-1]['word'] += ' ' + num; ws[-1]['qpcV2'] += ' ' + x['char']
                else:
                    ws.append({'location': f"{x['verse_key']}:{x['position']}", 'word': num, 'qpcV2': x['char']})
        ln = {'type': 'text', 'words': ws}
        nxt = L[i + 1]['words'][0]['type'] if i + 1 < len(L) else None
        if nxt in ('surah_header', 'bismillah'): ln['c'] = 1
        lines.append(ln)
        # آيات للفهرس qpc.json
        for ww in ws:
            s, a, _ = ww['location'].split(':'); k = f'{s}:{a}'
            seg = qpc.setdefault(k, [])
            if ' ' not in ww['qpcV2'] and ww['word'][:1] in '٠١٢٣٤٥٦٧٨٩' and ww['location'] not in old_word:
                if seg and len(seg[-1]) > 1: seg[-1][-1] += ' ' + ww['qpcV2']; continue   # علامة آية جاءت في أول سطر: تُلصق بآخر كلمة
            if not seg or seg[-1][0] != p: seg.append([p])
            seg[-1].append(ww['qpcV2'])
    json.dump({'page': p, 'lines': lines}, open(f'mushaf/p{p:03d}.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
# آخر سطر في الصفحة يختم سورة: يوسَّط
for p in range(1, 605):
    pg = json.load(open(f'mushaf/p{p:03d}.json', encoding='utf8'))
    tl = [l for l in pg['lines'] if l['type'] == 'text']
    if tl and 'c' not in tl[-1]:
        lastloc = tl[-1]['words'][-1]['location'].split(':')
        s, a = int(lastloc[0]), int(lastloc[1])
        if counts and a == counts[s - 1 if isinstance(counts, list) else str(s)] and ' ' in tl[-1]['words'][-1]['qpcV2'] and p > 2:
            tl[-1]['c'] = 1
            json.dump(pg, open(f'mushaf/p{p:03d}.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(qpc, open('data/qpc.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(fm, open('data/fontmap.json', 'w'), separators=(',', ':'))
for n in sorted(set(fm.values())) + ['QCF4_QBSML']:
    n2 = n if n.endswith('QBSML') else n + '_W'
    shutil.copy(f'{src}/fonts-woff2/{n2}.woff2', f'fonts/{n2}.woff2')
print('تم', len(qpc), 'آية')
