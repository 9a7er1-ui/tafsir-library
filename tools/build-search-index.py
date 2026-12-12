#!/usr/bin/env python3
# يبني فهرس البحث في التفاسير: data/sidx.json (شغّله من جذر المستودع بعد أي تغيير في data/sNNN.json)
import json, glob, re, os, sys
S = ['kathir','tabari','baghawi','qurtubi','saadi','mukhtasar','uthaymeen','adwa','nazm','tahrir']
DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ]')
def norm(t):
    t = t.replace('ٱ','ا'); t = DIAC.sub('', t)
    t = re.sub('[أإآ]','ا',t).replace('ى','ي').replace('ة','ه').replace('ؤ','و').replace('ئ','ي')
    return re.sub(r'\s+',' ',t).strip()
TOK = re.compile('[ء-ي]+')
segs = []          # [surah, src, index]
post = {}          # token -> list of segment ids
for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
    d = json.load(open(f, encoding='utf-8')); s = d['s'] if 's' in d else int(f[-8:-5])
    srcs = [(k, d['src'][k]) for k in S if k in d['src']]
    if d.get('mine'): srcs.insert(0, ('mine', d['mine']['segs']))
    for k, arr in srcs:
        for i, x in enumerate(arr):
            sid = len(segs); segs.append([s, k, i])
            for w in set(TOK.findall(norm(x['t']))):
                post.setdefault(w, []).append(sid)
words = sorted(post)
def enc(ids):
    out, prev = [], 0
    for v in ids:
        out.append(format(v - prev, 'x')); prev = v
    return ','.join(out)
data = {'v': 1, 'segs': segs, 'w': words, 'p': [enc(post[w]) for w in words]}
with open('data/sidx.json', 'w', encoding='utf-8') as fo:
    json.dump(data, fo, ensure_ascii=False, separators=(',',':'))
print(len(segs), 'segments', len(words), 'words', os.path.getsize('data/sidx.json')/1e6, 'MB')
print('الآن شغّل: python3 tools/pack-data.py ثم ارفع ملفات .gz وfiles.json')
