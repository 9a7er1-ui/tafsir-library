#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""استخراج مقدمات السور (أسماء، فضائل وخصائص، بيان المكي والمدني، مقاصد، موضوعات)
من ملف Word وتحويلها إلى data/surah-intro.json
الاستخدام: python3 tools/extract-surah-intro.py <path-to-docx>
"""
import sys, re, zipfile, html, json, unicodedata, os

CATS = [
    ('virtues',      ['فضائل', 'فضل']),
    ('names',        ['اسماء']),
    ('makki_madani', ['مكي']),
    ('maqasid',      ['مقاصد']),
    ('subjects',     ['موضوعات']),
]

def norm(s):
    s = unicodedata.normalize('NFC', s)
    s = s.replace('\xa0', ' ')
    s = re.sub(r'[ً-ْٰـ]', '', s)  # إزالة التشكيل والتطويل
    s = re.sub(r'[آأإٱ]', 'ا', s)  # توحيد الهمزة على الألف
    return s.strip()

def ptext(p):
    ts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', p, re.S)
    return html.unescape(''.join(ts))

def label_cat(raw):
    n = norm(raw)
    if len(n) > 90 or not n.endswith(':'):
        return None
    for key, kws in CATS:
        if any(kw in n for kw in kws):
            return key
    return None

def main():
    if len(sys.argv) < 2:
        print('usage: extract-surah-intro.py <docx>'); sys.exit(1)
    docx = sys.argv[1]
    z = zipfile.ZipFile(docx)
    xml = z.read('word/document.xml').decode('utf-8')
    paras_raw = re.findall(r'<w:p\b.*?</w:p>', xml, re.S)
    paras = [ptext(p) for p in paras_raw]

    titles = []
    for i, p in enumerate(paras):
        t = p.strip()
        if t.startswith('سورة') and ':' not in t and len(t) < 30 and not t.endswith('.'):
            titles.append(i)

    if len(titles) != 114:
        print(f'تحذير: عدد عناوين السور الموجودة {len(titles)} وليس 114', file=sys.stderr)

    out = {}
    for n, start in enumerate(titles):
        surah_no = n + 1
        end = titles[n+1] if n+1 < len(titles) else len(paras)
        block = paras[start+1:end]
        cur_key = None
        buf = []
        data = {}
        def flush():
            if cur_key and buf:
                txt = '\n'.join(x.strip() for x in buf if x.strip())
                if txt:
                    data[cur_key] = txt
        for p in block:
            cat = label_cat(p)
            if cat:
                flush()
                cur_key = cat
                buf = []
            else:
                if cur_key:
                    buf.append(p)
        flush()
        out[str(surah_no)] = data

    missing = {k: sum(1 for v in out.values() if k not in v) for k,_ in CATS}
    print('عدد السور بدون كل عنصر:', missing, file=sys.stderr)

    os.makedirs('data', exist_ok=True)
    with open('data/surah-intro.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    print('تم: data/surah-intro.json', file=sys.stderr)

if __name__ == '__main__':
    main()
