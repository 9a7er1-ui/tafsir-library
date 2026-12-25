#!/usr/bin/env python3
"""أسباب النزول للواحدي (ت ٤٦٨هـ، تحقيق الحميدان) — المتن وحده بلا حواشي المحقق — للسور من ٢ إلى ٦٦.
  python3 tools/import-wahidi.py ملفات_الصفحات.json...   (من جذر المستودع)
كل عنوان «قوله تعالى: ﴿…﴾ ﴿رقم﴾» يُتحقق من رقمه بمطابقة نص الآية. ما لا يطابق يُصحَّح إلى الآية التي يطابقها أو يُسجَّل."""
import json,re,sys
P={}
for f in sys.argv[1:]:
    for p in json.load(open(f))['pages']:P[p['page_id']]=p['text']
assert sorted(P)==list(range(min(P),max(P)+1)),'صفحات ناقصة'
Q=json.load(open('data/quran.json'));T=Q['text'];NM=Q['names']
D=re.compile('[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')
def sk(t):
    t=D.sub('',t.replace('\u0670',''));t=re.sub('[ٱأإآاىيوؤئء]','',t).replace('ة','ه');return [x for x in re.sub('[^ء-ي ]',' ',t).split() if x]
def pl(t):return re.sub('[أإآٱ]','ا',D.sub('',t)).strip()
ALIAS={'براءه':9,'بني اسراييل':17,'حم السجده':41,'المومن':40,'النبي':33,'الملايكه':35,'الم السجده':32}
def nn(x):return pl(x).replace('ة','ه').replace('ئ','ي').replace('ؤ','و')
S={nn(v):int(k) for k,v in NM.items()};S.update(ALIAS)
paras=[]
for i in sorted(P):
    L=[x.strip() for x in P[i].replace('\r','\n').split('\n') if x.strip()]
    for j,x in enumerate(L):paras.append((j==0,x))
cur=0;E=[];e=None;log=[]
HD=re.compile(r'^(?:\(\S{1,3}\)\s*-?\s*)*(?:و?ق[\u064b-\u0652]*و[\u064b-\u0652]*ل[\u064b-\u0652]*ه[\u064b-\u0652]*)?[^﴿]{0,40}﴿([^﴾]+)﴾[^﴿]{0,25}[﴿{]\s*([٠-٩]+(?:\s*[-،,:–و]\s*[٠-٩]+)*)\s*[﴾}]')
END=re.compile('[.؟!:»"﴾)]\\s*$')
for first,x in paras:
    z=nn(re.sub('^القول في ','',D.sub('',x)));m=re.match('^سوره (.{1,20})$',z)
    if m and m.group(1).strip(' .') in S and S[m.group(1).strip(' .')]>=cur:
        cur=S[m.group(1).strip(' .')];e=None;continue
    if x=='﷽':continue
    h=HD.match(x)
    if h and cur:
        ns=[int(v.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))) for v in re.findall('[٠-٩]+',h.group(2))];q=sk(h.group(1))
        n=ns[0];to=ns[-1] if len(ns)>1 and ns[-1]>=ns[0] else n;ok=False
        def hit(a):
            w=sk(T.get(f'{cur}:{a}','')+' '+T.get(f'{cur}:{a+1}',''));k=q[:3];return len(k)>0 and any(w[i:i+len(k)]==k for i in range(len(w)))
        if n<=Q['counts'][str(cur)] and hit(n):ok=True
        else:
            c=[a for a in range(1,Q['counts'][str(cur)]+1) if hit(a) and ' '.join(q[:3]) in ' '.join(sk(T[f'{cur}:{a}']))]
            if c:
                b=min(c,key=lambda a:abs(a-n));log.append(('صُحّح',cur,n,b,x[:80]));n=to=b;ok=True
            else:ok=n<=Q['counts'][str(cur)];log.append(('اعتُمد رقم الكتاب' if ok else 'متروك',cur,n,x[:90]))
        if not ok:
            if e:e['t']+='\n'+x
            continue
        to=min(to,Q['counts'][str(cur)])
        e={'s':cur,'from':n,'to':to,'t':re.sub(r'^(?:\(\S{1,3}\)\s*-?\s*)+','',x)};E.append(e);continue
    if e is None:
        if cur:log.append(('قبل أول عنوان',cur,x[:70]))
        continue
    x=re.sub(r'^\(\S{1,3}\)\s*-\s*','',x);y=e['t']
    e['t']=y+(' ' if first and not END.search(y) else '\n')+x
W={}
for x in E:W.setdefault(x['s'],[]).append({'from':x['from'],'to':x['to'],'t':x['t'],'fn':'','whole':False})
print('مواضع:',len(E),'سور:',len(W),'أطول:',max(len(x['t']) for x in E))
import collections
print(collections.Counter(l[0] for l in log))
json.dump({'W':W,'log':log},open('/tmp/wahidi.json','w'),ensure_ascii=False)

if __name__=='__main__' :
    for s in range(2,67):
        f=f'data/s{s:03d}.json';d=json.load(open(f,encoding='utf8'));a=d.get('asbab') or {};a.setdefault('muqbil',[]);a['wahidi']=W.get(s,[]);d['asbab']=a
        json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
