#!/usr/bin/env python3
"""يبني data/w/NNN.json: إعراب كل كلمة (المدونة النحوية Quranic Treebank، ترخيص MIT) وتصريفها
(Quranic Arabic Corpus، ترخيص GNU GPL مع وجوب ذكر corpus.quran.com) من ملفات الموسوعة القرآنية.
الاستعمال (من جذر المستودع):
    python3 tools/import-words.py <syntax.json.gz> <morphology.json.gz>
تنبيه: قرار صاحب التطبيق ألّا يوجد إعراب آلي؛ فبعد التوليد صفّر حقل الإعراب (w[1]=0) قبل الرفع. ولا يُرفع تصريف إلا مع NOTICE.md.
يطابق ترقيم الكلمات مع ترقيم المصحف (mushaf/pNNN.json)؛ وما لا يطابق في آية يُترك فلا يظهر له شيء."""
import sys, os, re, json, gzip, glob, collections

DIAC = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u08D3-\u08FF\u0640]')
def norm(t):
    t = re.sub(r'[\s٠-٩0-9]+$', '', t)
    t = DIAC.sub('', t).replace('ٱ', 'ا')
    t = re.sub('[أإآؤئء]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه')
    return t.replace('ا', '').replace(' ', '')

def mushaf_words():
    mw = collections.defaultdict(dict)
    for f in sorted(glob.glob('mushaf/p[0-9][0-9][0-9].json')):
        for ln in json.load(open(f, encoding='utf-8'))['lines']:
            for w in ln.get('words', []):
                s, a, i = map(int, w['location'].split(':'))
                mw[(s, a)][i] = w['word']
    return mw

def main(syn_p, mor_p):
    mw = mushaf_words()
    syn = json.load(gzip.open(syn_p, 'rt', encoding='utf-8'))['data']
    mor = json.load(gzip.open(mor_p, 'rt', encoding='utf-8'))['data']
    out = collections.defaultdict(dict)   # surah -> ayah -> [ [text, syn, mor], ... ]
    stat = collections.Counter()
    for x in syn:
        s, a = x['surah'], x['ayah']
        m = mw[(s, a)]
        ws = [w for sn in x['syntax']['sentences'] if sn['ayah'] == a and sn['surah'] == s for w in sn['words']]
        if [norm(m[i]) for i in sorted(m)] != [norm(w['text']) for w in ws]:
            stat['syn_skip'] += 1; continue
        stat['syn_ok'] += 1
        words = []
        for w in ws:
            toks = []
            for t in w['tokens']:
                h = t.get('head') or {}
                c = t.get('constituent') or {}
                # head: رقم الكلمة إن كانت في الآية نفسها، وإلا 0
                hw = h.get('word') if (h and h.get('surah') == s and h.get('ayah') == a) else 0
                toks.append([t['text'], t['pos'], t.get('rel_ar') or 0, hw or 0,
                             c.get('label') or 0, (c.get('from') or {}).get('word') or 0, (c.get('to') or {}).get('word') or 0])
            words.append([w['text'], toks, 0])
        out[s][a] = words
    for x in mor:
        s, a = x['surah'], x['ayah']
        m = mw[(s, a)]
        ws = x['morphology']['words']
        if [norm(m[i]) for i in sorted(m)] != [norm(w['text']) for w in ws]:
            stat['mor_skip'] += 1; continue
        stat['mor_ok'] += 1
        words = out[s].get(a)
        if words is None:
            words = out[s][a] = [[w['text'], 0, 0] for w in ws]
        for i, w in enumerate(ws):
            words[i][2] = [[g['form'], g['description'], g.get('root') or 0, g.get('lemma') or 0, g.get('pattern') or 0] for g in w['segments']]
    os.makedirs('data/w', exist_ok=True)
    tot = 0
    for s in range(1, 115):
        d = {str(a): v for a, v in sorted(out.get(s, {}).items())}
        p = f'data/w/{s:03d}.json'
        raw = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
        open(p, 'w', encoding='utf-8').write(raw); tot += len(raw.encode())
    print(dict(stat), 'الحجم', round(tot / 1e6, 1), 'م.ب')

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
