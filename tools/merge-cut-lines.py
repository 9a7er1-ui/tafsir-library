#!/usr/bin/env python3
"""دمج الأسطر المقطوعة وسط الجملة في تفاسير data/sNNN.json (عدا ابن عثيمين فله fix-uthaymeen.py).
قاعدة محافظة: تُدمج الفقرتان داخل المقطع الواحد فقط إذا انتهت الأولى بحرف جر/عطف/أداة (في، من، على، أن…)
أو بفاصلة قبل «كما:-»، ولم تنتهِ بعلامة وقف أو شعر أو عنوان، ولم تبدأ الثانية بعلامة بنية (رقم، نجمة، قوس، «قال:»…).
الاستعمال: python3 tools/merge-cut-lines.py [--dry]"""
import json, glob, re, sys
DRY = '--dry' in sys.argv
D = re.compile(r'[ً-ٰٟـ]')
FW = {'في','من','إلى','على','عن','أن','إن','أو','ثم','و','أي','التي','الذي','ما','لا','قد','بن','أبي','ابن','بعد','قبل','مع','حتى','لم','هو','هي','كل','بما','لما','أنه','إنه','بأن','لأن','أنها','كما','وهو','وهي','وقال','فقال','قال','عبد','أبو','أبا','لكن','بل','إذ','إذا','لو','هل','كان','كانت','يكون','فإن','وإن','ولا','ولم','وما','وأن','ومن','وفي','وعلى'}
TERM = re.compile(r'[.!؟:؛»﴾)\]”"…*]\s*$')
OPEN_STRUCT = re.compile(r'^[\s\d٠-٩\(\[﴿«*#•\-–—=؎]|^(?:قال|وقال|وروي|وعن|حدثنا|حَدَّثَنَا|حدثني|حَدَّثَنِي|ذكر|الحديث|فصل|مسألة|باب)\b')
POET = re.compile(r'\.\.\.|∗|؎|\s{3,}')


def cut(a, b):
    a, b = a.rstrip(), b.lstrip()
    pa = D.sub('', a)
    if len(pa) < 30 or POET.search(pa[-70:]) or POET.search(D.sub('', b)[:70]):
        return False
    ws = pa.split()
    comma = (pa.endswith('،') or pa.endswith(',')) and D.sub('', b).startswith('كما:')
    if TERM.search(pa) and not comma:
        return False
    if not comma and ws[-1] not in FW:
        return False
    nb = D.sub('', b)
    if nb[:1] in '٠١٢٣٤٥٦٧٨٩0123456789([﴿«*#•-–—=؎' or re.match(r'^(?:قال|فقال|وقال|حدثنا|حدثني|ذكر من|فصل|مسألة|باب)\b', nb):
        return False
    return True


def main():
    tot = 0
    for f in sorted(glob.glob('data/s[0-9][0-9][0-9].json')):
        d = json.load(open(f, encoding='utf8')); ch = 0
        for k, v in d['src'].items():
            if k in ('uthaymeen', 'jadwal', 'qiraat', 'nashr'):
                continue
            for x in v:
                ps = x['t'].split('\n\n'); out = []
                for p in ps:
                    if out and p.strip() and out[-1].strip() and cut(out[-1], p):
                        out[-1] = out[-1].rstrip() + ' ' + p.lstrip(); ch += 1
                    else:
                        out.append(p)
                x['t'] = '\n\n'.join(out)
        if ch:
            tot += ch
            if not DRY:
                json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('دُمج', tot, 'موضعًا', '(تجربة)' if DRY else '')
main()
