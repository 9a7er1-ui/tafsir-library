#!/usr/bin/env python3
"""يضغط ملفات التفاسير وفهرس البحث إلى .json.gz ليقلّ حجمها على الجهاز (التطبيق يفكّها عند القراءة).
شغّله من جذر المستودع بعد أي تغيير في data/sNNN.json أو بعد build-search-index.py:
    python3 tools/pack-data.py
ثم ارفع ملفات .gz وfiles.json. يتحقق من أن الفك يطابق الأصل حرفًا بحرف."""
import glob, gzip, json, os, re, sys
# ويندوز: الطرفية قد لا تدعم العربية فتفشل الطباعة؛ نفرض UTF-8
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass
srcs = sorted(glob.glob('data/s[0-9][0-9][0-9].json')) + ['data/sidx.json'] + sorted(glob.glob('data/w/[0-9][0-9][0-9].json')) + sorted(glob.glob('data/q/[0-9][0-9][0-9].json'))
srcs = [f.replace('\\', '/') for f in srcs]   # ويندوز: glob يعيد \ والمفاتيح تُقارن بـ /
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
# بيانات الكلمات: الأصل data/w/NNN.json غير مرفوع إلى المستودع (.gitignore)، فإن غاب نأخذ حجم .gz الموجود حتى لا تسقط من files.json
for g in sorted(glob.glob('data/w/[0-9][0-9][0-9].json.gz')) + sorted(glob.glob('data/q/[0-9][0-9][0-9].json.gz')):
    sizes.setdefault(g[:-3].replace('\\', '/'), os.path.getsize(g))
# files.json: قائمة ما يُحمَّل للاستخدام دون إنترنت — نستبدل أحجام ملفات السور بالمضغوطة
fj = json.load(open('files.json', encoding='utf-8'))
new = []
for u, sz in fj['data']:
    if re.fullmatch(r'data/s\d{3}\.json', u): new.append([u + '.gz', sizes[u]])
    elif re.fullmatch(r'data/s\d{3}\.json\.gz', u): new.append([u, sizes[u[:-3]]])
    else: new.append([u, sz])
# إعراب الكلمات وتصريفها: data/w/NNN.json.gz (الأصل غير المضغوط لا يُرفع إلى المستودع)
new = [x for x in new if not x[0].startswith('data/w/')] + [[f + '.gz', sizes[f]] for f in sorted(sizes) if f.startswith('data/w/')]
# قراءات الكلمات: data/q/NNN.json.gz
new = [x for x in new if not x[0].startswith('data/q/')] + [[f + '.gz', sizes[f]] for f in sorted(sizes) if f.startswith('data/q/')]
fj['data'] = new
json.dump(fj, open('files.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('تم:', len(sizes), 'ملف،', round(sum(sizes.values())/1e6, 1), 'م.ب مضغوطة')
