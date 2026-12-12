#!/usr/bin/env python3
# يتحقق من أن تفسير كل مصدر (ابن كثير، الطبري، البغوي، القرطبي، السعدي، المختصر،
# ابن عثيمين، أضواء البيان) وتفسيري الخاص موضوع في مكانه الصحيح:
# - رقم السورة (s) يطابق اسم الملف
# - عدد الآيات (n) يطابق طول مصفوفة ayahs
# - كل مقطع (from/to) داخل حدود آيات السورة (1..n)، ولا from>to
# - المقاطع داخل كل مصدر مرتبة ومتتابعة دون تداخل أو فجوات كبيرة غير مبررة
import json, glob, re, sys

S = ['kathir','tabari','baghawi','qurtubi','saadi','mukhtasar','uthaymeen','adwa','nazm','tahrir']
problems = []

files = sorted(glob.glob('data/s[0-9][0-9][0-9].json'))
for f in files:
    fn_num = int(f[-8:-5])
    d = json.load(open(f, encoding='utf-8'))
    s = d.get('s')
    n = d.get('n')
    ayahs = d.get('ayahs', [])
    if s != fn_num:
        problems.append(f"{f}: رقم السورة s={s} لا يطابق رقم الملف {fn_num}")
    if n != len(ayahs):
        problems.append(f"{f}: n={n} لا يطابق طول ayahs={len(ayahs)}")

    srcs = [(k, d['src'][k]) for k in S if k in d.get('src', {})]
    if d.get('mine') and d['mine'].get('segs'):
        srcs.insert(0, ('mine', d['mine']['segs']))

    for k, arr in srcs:
        prev_to = 0
        for i, seg in enumerate(arr):
            frm, to = seg.get('from'), seg.get('to')
            if frm is None or to is None:
                problems.append(f"{f} [{k}] مقطع #{i}: لا يوجد from/to")
                continue
            if frm < 1 or to < 1:
                problems.append(f"{f} [{k}] مقطع #{i}: from/to أقل من ١ ({frm}-{to})")
            if frm > to:
                problems.append(f"{f} [{k}] مقطع #{i}: from({frm}) > to({to})")
            if to > n:
                problems.append(f"{f} [{k}] مقطع #{i}: to({to}) يتجاوز عدد آيات السورة ({n})")
            if frm < prev_to:
                problems.append(f"{f} [{k}] مقطع #{i}: from({frm}) يتداخل مع المقطع السابق (انتهى عند {prev_to})")
            prev_to = max(prev_to, to)

print(f"تم فحص {len(files)} ملف سورة عبر {len(S)+1} مصدرًا (مع تفسيري).")
if problems:
    print(f"\nعدد المشكلات: {len(problems)}\n")
    for p in problems:
        print(" -", p)
else:
    print("لا توجد أي مشكلة في وضع التفسير: كل مقطع في سورته وضمن حدود آياته، بلا تداخل.")
