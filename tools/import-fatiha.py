#!/usr/bin/env python3
"""استبدال نص ابن عثيمين في الفاتحة بملف نصي: python3 tools/import-fatiha.py الملف.txt
يحذف العنوان وسطر المؤلف وملاحظات التفريغ والحواشي (فقراتها وأرقامها داخل النص)،
ويقسّم النص حسب رؤوس الآيات (﴿…﴾ في فقرة مستقلة): رأس الآية، ثم «التفسير:» ثم الشرح."""
import json, re, sys
src = open(sys.argv[1], encoding='utf8').read()
paras = [p.strip() for p in re.split(r'\n\s*\n', src) if p.strip()]
FOOT = re.compile(r'^\([٠-٩]+\)\s')
drop = lambda p: FOOT.match(p) or p.startswith('تم تفريغ') or p.startswith('تنبيه: الملف الأصلي')
paras = [p for p in paras[2:] if not drop(p)]          # بلا العنوان وسطر المؤلف
paras = [re.sub(r'\s*\([٠-٩]+\)', '', p) for p in paras]   # أرقام الحواشي داخل النص
HDR = re.compile(r'^﴿[^﴾]+﴾$')
heads = [i for i, p in enumerate(paras) if HDR.match(p)]
assert len(heads) == 7, heads
strip = lambda x: re.sub(r'[\u064B-\u065F\u0670]', '', x).replace('ٰ', '')
preface = [p for p in paras[:heads[0]] if strip(p) != 'بسم الله الرحمن الرحيم']   # بلا بسملة الملف الافتتاحية
entries = []
for k, h in enumerate(heads):
    end = heads[k + 1] if k + 1 < len(heads) else len(paras)
    body = paras[h + 1:end]
    parts = [paras[h]] + (preface if k == 0 else []) + ['التفسير:'] + body
    entries.append({'from': k + 1, 'to': k + 1, 't': '\n\n'.join(parts)})
d = json.load(open('data/s001.json', encoding='utf8'))
d['src']['uthaymeen'] = entries
json.dump(d, open('data/s001.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print([(e['from'], len(e['t'].split())) for e in entries])
