#!/usr/bin/env python3
"""يضغط ملفات التفاسير وفهرس البحث إلى .json.gz ليقلّ حجمها على الجهاز (التطبيق يفكّها عند القراءة).
شغّله من جذر المستودع بعد أي تغيير في data/sNNN.json أو بعد build-search-index.py:
    python3 tools/pack-data.py
ثم ارفع ملفات .gz وfiles.json. يتحقق من أن الفك يطابق الأصل حرفًا بحرف."""
import glob, gzip, json, os, re, sys
srcs = sorted(glob.glob('data/s[0-9][0-9][0-9].json')) + ['data/sidx.json']
sizes = {}
for f in srcs:
    raw = open(f, 'rb').read()
    # mtime=0 ليكون الناتج ثابتًا ولا يتغير إلا بتغيّر المحتوى
    z = gzip.compress(raw, 9, mtime=0)
    if gzip.decompress(z) != raw: sys.exit('عدم تطابق: ' + f)
    g = f + '.gz'
    if not os.path.exists(g) or open(g, 'rb').read() != z:
        open(g, 'wb').write(z)
    sizes[f] = len(z)
# files.json: قائمة ما يُحمَّل للاستخدام دون إنترنت — نستبدل أحجام ملفات السور بالمضغوطة
fj = json.load(open('files.json', encoding='utf-8'))
new = []
for u, sz in fj['data']:
    if re.fullmatch(r'data/s\d{3}\.json', u): new.append([u + '.gz', sizes[u]])
    elif re.fullmatch(r'data/s\d{3}\.json\.gz', u): new.append([u, sizes[u[:-3]]])
    else: new.append([u, sz])
fj['data'] = new
json.dump(fj, open('files.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('تم:', len(sizes), 'ملف،', round(sum(sizes.values())/1e6, 1), 'م.ب مضغوطة')
