#!/usr/bin/env python3
"""يضيف تفسيرًا من ملف «الموسوعة القرآنية» (tafsir-book-NNN.json.gz من quranpedia.net) إلى data/sNNN.json
تحت المفتاح الذي تعطيه، بصيغة المقاطع نفسها: src[<مفتاح>] = [{"from","to","t"}, ...].

الاستعمال (من جذر المستودع):
    python3 tools/import-quranpedia-book.py <tafsir-book-168.json.gz> nazm
ثم: python3 tools/build-search-index.py ثم python3 tools/pack-data.py
(وأضف المفتاح إلى TAFS في index.html وإلى S في build-search-index.py وverify-tafsir-placement.py،
وملفات data/sNNN.json.gz وsidx.json.gz المتغيرة إلى STALE في sw.js).

بنية الملف المدخل: {"license","book","ayahs":[{"surah","ayah","content":[{"text","part","page","ayahs"}]}]}
- كل مقطع مكرَّر تحت كل آية من آياته، فيُجمع بحسب الآيات التي يظهر تحتها: from = أصغرها، to = أكبرها.
- حقل ayahs في المقطع أرقام آيات عامة (١..٦٢٣٦) لا أرقام السورة، فلا يُعتمد عليه.
- المقاطع التي تشترك في مجموعة الآيات نفسها تُوصل بمسافة (هي صفحات متتابعة من الكتاب تنقطع في وسط الجملة)،
  وفواصل الفقرات الصريحة (<br />) تصير سطرًا فارغًا.
- النص يُنقل كما هو بلا تلخيص، وتُحذف وسوم HTML فقط: الآيات تبقى بين ﴿ ﴾، وإحالات السور بين [ ]،
  وأبيات الشعر يصير كل بيت فقرة بشطريه."""
import collections, glob, gzip, html, json, re, sys

def clean(t):
    t = t.replace('\r', '')
    t = re.sub(r'<br\s*/?>', '\n\n', t)
    t = re.sub(r'</tr>', '\n\n', t)
    t = re.sub(r'</td>\s*<td>', '  ', t)        # بين شطري البيت
    t = re.sub(r'</?h3>|</p>|<table[^>]*>|</table>', '\n\n', t)
    t = re.sub(r'<[^>]+>', '', t)                           # الباقي: span وstrong وtr وtd
    t = html.unescape(t)
    t = re.sub(r'[ \t]+\n', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def build(book, skip=()):
    per = collections.defaultdict(lambda: collections.OrderedDict())   # سورة -> {(آيات, مفتاح المقطع): [آيات ظهور]}
    order = collections.defaultdict(dict)
    for a in book['ayahs']:
        for it in a['content']:
            if (a['surah'], it['ayahs']) in skip: continue   # مقاطع ملصقة بآية ليست لها (مقدمات الكتاب في 184)
            k = (it['ayahs'], it['part'], it.get('page'), it['text'])  # بعض الكتب (مثل 184) فيها مقاطع بلا page (مقدمات)
            d = per[a['surah']]
            if k not in d: d[k] = []
            d[k].append(a['ayah'])
    out = {}
    for s, d in per.items():
        groups = collections.OrderedDict()   # مجموعة الآيات -> {"ay":[...], "items":[...]}
        for (ayset, part, page, text), ays in d.items():
            g = groups.setdefault(ayset, {'ay': set(), 'items': []})
            g['ay'].update(ays); g['items'].append((int(part), page if page is not None else 0, text))
        segs = []
        for ayset, g in groups.items():
            segs.append({'from': min(g['ay']), 'to': max(g['ay']), 't': ' '.join(clean(x[2]) for x in g['items']), '_pg': [(x[0], x[1]) for x in g['items']]})
        segs.sort(key=lambda x: x['from'])
        out[s] = segs
    return out

def main(path, key, skip=()):
    book = json.load(gzip.open(path, 'rt', encoding='utf-8'))
    segs = build(book, skip)
    issues = []
    for s in range(1, 115):
        arr = segs.get(s)
        if not arr: issues.append(f'سورة {s}: لا مقاطع'); continue
        prev = 0
        for x in arr:
            if x['from'] <= prev: issues.append(f'سورة {s}: تداخل عند {x["from"]}-{x["to"]}')
            if x['_pg'] != sorted(x['_pg']): issues.append(f'سورة {s} {x["from"]}-{x["to"]}: ترتيب الصفحات غير تصاعدي')
            prev = x['to']
            del x['_pg']
        f = f'data/s{s:03d}.json'
        d = json.load(open(f, encoding='utf-8'))
        if arr[-1]['to'] > d['n']: issues.append(f'سورة {s}: مقطع يتجاوز عدد الآيات {d["n"]}')
        d['src'][key] = arr
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    sys.stdout.reconfigure(encoding='utf-8')
    print('مقاطع:', sum(len(v) for v in segs.values()), '| حروف:', sum(len(x['t']) for v in segs.values() for x in v))
    print('مشكلات:', len(issues)); [print(' ', i) for i in issues[:20]]

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    # اختياري: --skip=108:6206 يتجاوز المقاطع التي حقل ayahs فيها هذا تحت هذه السورة
    skip = {(int(a.split('=')[1].split(':')[0]), a.split(':')[1]) for a in sys.argv[3:] if a.startswith('--skip=')}
    main(sys.argv[1], sys.argv[2], skip)
