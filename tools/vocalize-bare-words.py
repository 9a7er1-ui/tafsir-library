#!/usr/bin/env python3
"""تشكيل الكلمات التي بلا أي حركة وسط نص مشكول (فقرة ٦٠٪ من كلماتها مشكولة فأكثر).
المنهج: قاموس مستخرج من نصوص التفاسير المشكولة نفسها. لا تُشكَّل الكلمة إلا إذا اتفقت سياقان على الأقل
(الكلمة السابقة والتالية والكلمتان معًا والكلمة وحدها) على تشكيل غالب، أو كان تشكيلها واحدًا في ١٠ شواهد فأكثر بنسبة ٩٩٫٥٪.
وما لم يتحقق فيه ذلك يُترك بلا تشكيل (ولا يُخمَّن). الدقة المقاسة بالاختبار الداخلي: نحو ٩٩٪.
الاستعمال: python3 tools/vocalize-bare-words.py SRC [--dry] [--sample N]   مثل: kathir"""
import json, glob, re, sys, collections, random

TOK = re.compile(r'[ء-غف-يٱً-ْٰ]+')
MARK = re.compile(r'[ً-ْٰ]')
LET = re.compile(r'[ء-غف-يٱ]')


def skel(w):
    return MARK.sub('', w)


def full(w):
    """كلمة مشكولة تشكيلًا كافيًا لتصلح مرجعًا."""
    n = len(LET.findall(w))
    return n >= 2 and len(MARK.findall(w)) >= max(1, round((n - 1) * 0.7))


def main():
    src = sys.argv[1]
    dry = '--dry' in sys.argv
    ns = int(sys.argv[sys.argv.index('--sample') + 1]) if '--sample' in sys.argv else 0
    ref = [s for s in ('kathir', 'qurtubi', 'saadi', 'baghawi', 'uthaymeen', 'adwa') if s != src]
    files = sorted(glob.glob('data/s[0-9][0-9][0-9].json'))
    data = {f: json.load(open(f, encoding='utf8')) for f in files}
    uni = collections.defaultdict(collections.Counter)
    bi = collections.defaultdict(collections.Counter)
    nx = collections.defaultdict(collections.Counter)
    tri = collections.defaultdict(collections.Counter)
    for f, d in data.items():
        for k in [src] + ref:
            w_ = 2 if k == src else 1
            for x in d['src'].get(k, []) or []:
                if not isinstance(x, dict) or 't' not in x:
                    continue
                for p in x['t'].split('\n'):
                    toks = TOK.findall(p)
                    prev = ''
                    for i, t in enumerate(toks):
                        nxt = skel(toks[i + 1]) if i + 1 < len(toks) else ''
                        if full(t):
                            uni[skel(t)][t] += w_
                            bi[(skel(prev), skel(t))][t] += w_
                            nx[(skel(t), nxt)][t] += w_
                            tri[(skel(prev), skel(t), nxt)][t] += w_
                        prev = t
    def pick(c, minn, share):
        tot = sum(c.values())
        t, n = c.most_common(1)[0]
        return t if tot >= minn and n / tot >= share else None
    stats = collections.Counter()
    samples = []
    changed = []
    for f, d in data.items():
        ch = False
        for x in d['src'].get(src, []) or []:
            if not isinstance(x, dict) or 't' not in x:
                continue
            out = []
            for p in x['t'].split('\n'):
                toks = TOK.findall(p)
                if len(toks) < 4 or sum(1 for t in toks if MARK.search(t)) / len(toks) < 0.6:
                    out.append(p)
                    continue
                pieces, last, prev = [], 0, ''
                ms = list(TOK.finditer(p))
                for i, m in enumerate(ms):
                    t = m.group()
                    new = None
                    if not MARK.search(t) and len(t) >= 2:
                        stats['bare'] += 1
                        nxt = skel(ms[i + 1].group()) if i + 1 < len(ms) else ''
                        sp = skel(prev)
                        cs = [(tri.get((sp, t, nxt)), 2, .95), (bi.get((sp, t)), 3, .9), (nx.get((t, nxt)), 3, .9), (uni.get(t), 5, .97)]
                        picks = [pick(c, mn, sh) if c else None for c, mn, sh in cs]
                        pv = [x for x in picks if x]
                        if len(pv) >= 2 and len(set(pv)) == 1:
                            new = pv[0]
                        elif len(pv) == 1 and picks[3]:
                            c = uni[t]
                            tot = sum(c.values())
                            if tot >= 10 and c.most_common(1)[0][1] / tot >= .995:
                                new = pv[0]
                        if new:
                            stats['done'] += 1
                            if ns and random.random() < 0.002:
                                samples.append(p[max(0, m.start() - 30):m.start()] + '[' + new + ']' + p[m.end():m.end() + 20])
                            pieces.append(p[last:m.start()])
                            pieces.append(new)
                            last = m.end()
                    prev = new or t
                pieces.append(p[last:])
                out.append(''.join(pieces))
            nt = '\n'.join(out)
            if nt != x['t']:
                x['t'] = nt
                ch = True
        if ch:
            changed.append(f)
    print(dict(stats), 'ملفات:', len(changed))
    for s in samples[:ns]:
        print(' ', s)
    if not dry:
        for f in changed:
            with open(f, 'w', encoding='utf8') as fh:
                json.dump(data[f], fh, ensure_ascii=False, separators=(',', ':'))


random.seed(7)
main()
