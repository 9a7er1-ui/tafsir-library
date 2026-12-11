#!/usr/bin/env python3
"""يطبّق تشكيل الأحاديث على نص ابن عثيمين لسورة واحدة دون تغيير أي حرف.
المدخلات (في /tmp): hd_todo{S}.json = [{id,seg,t}] بترتيب ظهورها (من tools/extract-hadith-spans.py)،
hd_uniq{S}.json = [{u,key,ids,t}]، وملفات hd_out_{S}_*.json = {u: النص مشكولًا}.
يضع الحركات على حروف المؤلف نفسها (علامات الترقيم والمسافات كما هي) ويرفض أي نص تتغير حروفه.
الاستعمال: python3 tools/apply-hadith-vocal.py S [--dry]"""
import json, re, glob, sys, difflib
S = int(sys.argv[1]); DRY = '--dry' in sys.argv
STRIP = re.compile(r'[ً-ٰٟ]'); HARAKA = re.compile(r'[ً-ْ]'); LET = re.compile(r'[ء-يٱ]')
AR = '٠١٢٣٤٥٦٧٨٩'
def toAr(s): return re.sub(r'\d', lambda m: AR[int(m.group())], s)
def canon(c): return {'أ':'ا','إ':'ا','آ':'ا','ٱ':'ا','ؤ':'و','ئ':'ي','ى':'ي','ة':'ه'}.get(c, c)
def key(t): return ' '.join(re.sub('[^ء-ي ]', '', STRIP.sub('', t)).split())
def units(s):
    u = []
    for ch in s:
        if LET.match(ch): u.append([ch, ''])
        elif HARAKA.match(ch) and u: u[-1][1] += ch
    return u
def transfer(orig, voc):
    o = STRIP.sub('', orig); ol = [c for c in o if LET.match(c)]
    qu = units(voc)
    a = [canon(c) for c in ol]; b = [canon(u[0]) for u in qu]
    dia = [''] * len(ol); eq = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and i2-i1 == j2-j1):
            for k in range(i2-i1): dia[i1+k] = qu[j1+k][1]
            if op == 'equal': eq += i2-i1
    if not ol or eq < len(ol): return None          # الحروف يجب أن تتطابق تمامًا
    res, k = [], 0
    for ch in o:
        res.append(ch)
        if LET.match(ch):
            d = dia[k]; k += 1
            if d: res.append(''.join(sorted(d, key=lambda z: 0 if z == 'ّ' else 1)))
    return ''.join(res)
todo = json.load(open(f'/tmp/hd_todo{S}.json', encoding='utf8'))
uniq = json.load(open(f'/tmp/hd_uniq{S}.json', encoding='utf8'))
OUT = {}
for f in sorted(glob.glob(f'/tmp/hd_out_{S}_*.json')):
    for u, v in json.load(open(f, encoding='utf8')).items(): OUT[uniq[int(u)]['key']] = v
fn = f'data/s{S:03d}.json'
d = json.load(open(fn, encoding='utf8')); segs = d['src']['uthaymeen']
st = {'applied': 0, 'notfound': 0, 'novoc': 0}
cur = {}
for it in todo:
    k = key(it['t'])
    if k not in OUT: st['novoc'] += 1; continue
    x = segs[it['seg']]; t = x['t']; tt = toAr(t)
    p = tt.find(it['t'], cur.get(it['seg'], 0))
    if p < 0: st['notfound'] += 1; continue
    orig = t[p:p+len(it['t'])]
    r = transfer(orig, OUT[k])
    if r is None: st['novoc'] += 1; continue
    x['t'] = t[:p] + r + t[p+len(it['t']):]
    cur[it['seg']] = p + len(r); st['applied'] += 1
print(st)
if not DRY:
    with open(fn, 'w', encoding='utf8') as fh: json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
