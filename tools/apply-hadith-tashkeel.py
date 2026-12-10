#!/usr/bin/env python3
"""يطبّق تشكيل الأحاديث (ملفات /tmp/hd_out_*.json) على نص ابن عثيمين دون تغيير أي حرف.
الاستعمال: python3 tools/apply-hadith-tashkeel.py [--dry]"""
import json, re, glob, sys, difflib, html
DRY = '--dry' in sys.argv
D = json.load(open('/tmp/hd_todo.json'))
SPANS = json.load(open('/tmp/hadith_spans.json'))
HARAKA = re.compile(r'[ً-ْ]')
STRIP = re.compile(r'[ً-ٰٟ]')
LET = re.compile(r'[ء-يٱ]')
def canon(c):
    return {'أ':'ا','إ':'ا','آ':'ا','ٱ':'ا','ؤ':'و','ئ':'ي','ى':'ي','ة':'ه'}.get(c, c)
def key(t):
    return ' '.join(re.sub(r'[^ء-ي ]','',STRIP.sub('',re.sub(r'⟦\d+⟧','',t.replace('&quot;','')))).split())
OUT = {}
for f in sorted(glob.glob('/tmp/hd_out_*.json')):
    for i, v in json.load(open(f)).items():
        OUT[key(D['items'][int(i)])] = v
print('vocalized keys', len(OUT))
def units(s):
    u = []
    for ch in s:
        if LET.match(ch): u.append([ch, ''])
        elif HARAKA.match(ch) and u: u[-1][1] += ch
    return u
def transfer(orig, voc):
    """يعيد orig بعد إضافة حركات voc على حروفه، أو None."""
    o = STRIP.sub('', orig)
    ol = [c for c in o if LET.match(c)]
    qu = units(voc)
    a = [canon(c) for c in ol]; b = [canon(u[0]) for u in qu]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    dia = [''] * len(ol); eq = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2-i1 == j2-j1):
            for k in range(i2-i1):
                dia[i1+k] = qu[j1+k][1]
            if op == 'equal': eq += i2-i1
    if not ol or eq < 0.93*len(ol): return None
    res, k = [], 0
    for ch in o:
        res.append(ch)
        if LET.match(ch):
            d = dia[k]; k += 1
            if d: res.append(''.join(sorted(d, key=lambda z: 0 if z == 'ّ' else 1)))
    return ''.join(res)
def vocal_span(t):
    """t نص الحديث كما في البيانات (بعد فك &quot;)؛ يعيد النص المشكّل أو None."""
    ay = []
    def rep(m): ay.append(m.group(0)); return '⟦%d⟧' % (len(ay)-1)
    it = re.sub(r'﴿[^﴾]*﴾', rep, t)
    k = key(it)
    if k not in OUT: return None
    voc = OUT[k]
    po = re.split(r'⟦\d+⟧', it); pv = re.split(r'⟦\d+⟧', voc)
    if len(po) != len(pv): return None
    outp = []
    for a, b in zip(po, pv):
        if not any(LET.match(c) for c in a):
            outp.append(a); continue
        # حافظ على علامات الترقيم والمسافات في a: نشكّل الحروف فقط
        r = transfer(a, b)
        if r is None: return None
        # أعد ما حُذف من الحركات القديمة لا يلزم؛ الحروف نفسها لم تتغير
        outp.append(r)
    res = outp[0]
    for j, p in enumerate(outp[1:]):
        res += ay[j] + p
    return res
def vratio(t):
    t = re.sub(r'﴿[^﴾]*﴾', '', t)
    n = len(re.findall(r'[ء-ي]', t))
    return len(HARAKA.findall(t)) / n if n else 1
bysurah = {}
for s, f, t in SPANS:
    bysurah.setdefault(s, []).append((f, html.unescape(t)))
stats = {'applied': 0, 'notfound': 0, 'novoc': 0, 'badalign': 0}
changed = []
for s, lst in sorted(bysurah.items()):
    fn = f'data/s{s:03d}.json'
    d = json.load(open(fn, encoding='utf8'))
    segs = d['src']['uthaymeen']; mod = False
    for frm, t in lst:
        if vratio(t) >= 0.3: continue
        r = vocal_span(t)
        if r is None:
            stats['novoc'] += 1; continue
        done = False
        for x in segs:
            if x['from'] == frm and t in x['t']:
                before = x['t']
                x['t'] = x['t'].replace(t, r)
                if re.sub(r'[ً-ٰٟ]', '', x['t']) != re.sub(r'[ً-ٰٟ]', '', before) and \
                   re.sub(r'[^ء-ي]', '', STRIP.sub('', x['t'])) != re.sub(r'[^ء-ي]', '', STRIP.sub('', before)):
                    raise SystemExit('letters changed!')
                done = True; mod = True; break
        stats['applied' if done else 'notfound'] += 1
    if mod:
        changed.append(fn)
        if not DRY:
            with open(fn, 'w', encoding='utf8') as fh:
                json.dump(d, fh, ensure_ascii=False, separators=(',', ':'))
print(stats, 'files', len(changed))
json.dump(changed, open('/tmp/hd-changed.json', 'w'))
