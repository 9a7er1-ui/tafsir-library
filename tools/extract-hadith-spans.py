#!/usr/bin/env python3
"""يستخرج مواضع الأحاديث في نص ابن عثيمين لسورة واحدة بنفس منطق التطبيق (hadithFmt) فتطابق ما يلوّنه.
الاستعمال: python3 tools/extract-hadith-spans.py S   ← يكتب /tmp/hd_all{S}.json و/tmp/hd_todo{S}.json و/tmp/hd_uniq{S}.json
(يحتاج Playwright، ويشغّل خادمًا محليًا مؤقتًا على المنفذ 8765.)"""
import json, re, sys, html, subprocess, time, os
from playwright.sync_api import sync_playwright
S = int(sys.argv[1])
s = open('index.html', encoding='utf-8').read()
a = 'window.packMigrate=packMigrate;'
assert a in s
open('_hf_test.html', 'w', encoding='utf-8').write(s.replace(a, 'window.__fmt=fmt;' + a, 1))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
segs = json.load(open(f'data/s{S:03d}.json', encoding='utf8'))['src']['uthaymeen']
res = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_context(service_workers='block').new_page()
        pg.goto('http://localhost:8765/_hf_test.html'); pg.wait_for_function('window.__fmt!==undefined', timeout=120000)
        for i, x in enumerate(segs):
            h = pg.evaluate("([t,x])=>window.__fmt(t,x,'uthaymeen',null)", [x['t'], x])
            for m in re.finditer(r'<span class="hd">', h):
                st = m.end(); depth = 1; j = st; inner = ''
                while depth and j < len(h):
                    n1 = h.find('<span', j); n2 = h.find('</span>', j)
                    if n2 < 0: break
                    if 0 <= n1 < n2: depth += 1; j = n1 + 5
                    else:
                        depth -= 1; j = n2 + 7
                        if depth == 0: inner = h[st:n2]
                res.append({'seg': i, 't': html.unescape(re.sub(r'<[^>]+>', '', inner)).strip()})
        b.close()
finally:
    srv.terminate(); os.remove('_hf_test.html')
json.dump(res, open(f'/tmp/hd_all{S}.json', 'w'), ensure_ascii=False)
DI = re.compile('[ً-ٰٟ]')
todo = []
for h in res:
    n = len(re.findall('[ء-ي]', h['t']))
    if n >= 2 and len(DI.findall(h['t'])) / n < 0.5: todo.append({'id': len(todo), 'seg': h['seg'], 't': h['t']})
key = lambda t: ' '.join(re.sub('[^ء-ي ]', '', DI.sub('', t)).split())
U = {}
for x in todo: U.setdefault(key(x['t']), []).append(x['id'])
uniq = [{'u': i, 'key': k, 'ids': v, 't': todo[v[0]]['t']} for i, (k, v) in enumerate(U.items())]
json.dump(todo, open(f'/tmp/hd_todo{S}.json', 'w'), ensure_ascii=False)
json.dump(uniq, open(f'/tmp/hd_uniq{S}.json', 'w'), ensure_ascii=False)
print('spans', len(res), 'to vocalize', len(todo), 'unique', len(uniq))
