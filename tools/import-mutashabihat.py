#!/usr/bin/env python3
"""المتشابهات لكل السور من مستودع HafsOrg/mutashabihat (الدرجتان high وmedium):
  python3 tools/import-mutashabihat.py /path/to/mutashabihat   (من جذر المستودع)
يكتب الحقل mut في data/sNNN.json بالصيغة نفسها: to الآية، c القوة، t نصها، sm/so المشترك، dm/do المختلف (أرقام كلمات)."""
import json,sys,collections
src=sys.argv[1];B=json.load(open(src+'/data/by_ayah.json'));L={(x['a'],x['b']):x for x in json.load(open(src+'/data/links.json'))}
T=json.load(open('data/quran.json'))['text'];n=0;cnt=collections.Counter()
for s in range(1,115):
    f=f'data/s{s:03d}.json';d=json.load(open(f,encoding='utf8'));M={}
    for a in range(1,d['n']+1):
        k=f'{s}:{a}';out=[]
        for r in B.get(k,[]):
            o=r['ayah'] if 'ayah' in r else r.get('to') or r.get('b');c=r['confidence']
            if c not in('high','medium'):continue
            x=L.get((k,o)) or L.get((o,k));m,y=('a','b') if x['a']==k else ('b','a')
            out.append({'to':o,'c':c,'t':T[o],'sm':[z[m] for z in x['shared'] if z[m]],'so':[z[y] for z in x['shared'] if z[y]],'dm':[z[m] for z in x['diffs'] if z[m]],'do':[z[y] for z in x['diffs'] if z[y]]})
        if out:M[str(a)]=out;n+=len(out);cnt[s]+=1
    d['mut']=M;json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('آيات لها متشابهات:',sum(cnt.values()),'روابط:',n,'سور:',len(cnt))
