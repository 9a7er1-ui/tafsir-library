#!/usr/bin/env python3
"""ردّ تفسير ابن عثيمين المزاح في آل عمران والنساء والمائدة ويس إلى آياته: يُجمع نص المقاطع كما هو ثم يُقسَّم عند عناوين الآيات
(«ثم قال تعالى: ﴿أول الآية…﴾») دون تغيير حرف أو ترتيب. شغّله من جذر المستودع: python3 tools/fix-misplaced-blocks.py [--apply]"""
import json,re,sys
D=re.compile('[\u0610-\u061a\u064b-\u0670\u06d6-\u06ed\u0640]')
def w(t):
    t=t.replace('\u0670','');t=D.sub('',t);t=re.sub('[ٱأإآاىيوؤئء]','',t).replace('ة','ه')
    return [x for x in re.sub('[^ء-ي ]',' ',t).split() if x]
REG=[(3,4,25),(3,133,172),(4,11,24),(4,59,65),(4,126,135),(5,1,120),(6,50,53)]
SKIP={(5,41)}   # بداية مقطع قديمة خاطئة لا يُعتمد عليها
DEG={5,6}   # سورتان عناوين الآيات فيهما مسبوقة بعلامة °
def resplit(s,a0,a1,apply):
    f=f'data/s{s:03d}.json';d=json.load(open(f,encoding='utf8'));U=d['src']['uthaymeen']
    seg=[x for x in U if x['from']>=a0 and x['to']<=a1];P='\n\n'.join(x['t'] for x in seg).split('\n\n')
    A={a:w(d['ayahs'][a-1]) for a in range(a0,a1+1)};cuts=[(a0,0)];cur=a0;B={};n0=0
    for x in seg:B[n0]=x['from'];n0+=len(x['t'].split('\n\n'))
    for i,p in enumerate(P):
        if i==0:continue
        if s in DEG and i in B and (s,B[i]) not in SKIP and B[i]>cur and not p.startswith('°'):cur=B[i];cuts.append((cur,i));continue
        m=re.match(r'^([^﴿]{0,90})﴿([^﴾]+)﴾',p)
        if not m or not re.search('قال|يقول',D.sub('',m.group(1))) or (s in DEG and not p.startswith('°')):continue
        q=w(m.group(2))
        for a in range(cur+1,min(a1,cur+(8 if s in DEG else 4))+1):
            n=min(len(A[a]),len(q),5)
            if n>=3 and q[:n]==A[a][:n] and (len(q)>=6 or len(q)>=len(A[a])):cuts.append((a,i));cur=a;break
    out=[]
    for j,(a,i) in enumerate(cuts):
        e=cuts[j+1] if j+1<len(cuts) else (a1+1,len(P));out.append({'from':a,'to':e[0]-1,'t':'\n\n'.join(P[i:e[1]])})
    assert '\n\n'.join(x['t'] for x in out)=='\n\n'.join(x['t'] for x in seg)
    for x in out:print(s,x['from'],x['to'],len(x['t']),x['t'][:70].replace('\n',' '))
    if apply:
        k=U.index(seg[0]);U[k:k+len(seg)]=out;json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__':
    A='--apply' in sys.argv
    for r in REG:resplit(*r,A)
    if A:
        J=lambda s:json.load(open(f'data/s{s:03d}.json',encoding='utf8'))
        W=lambda s,d:json.dump(d,open(f'data/s{s:03d}.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
        d=J(3);U=d['src']['uthaymeen']   # عنوان الآية التالية كان في آخر مقطع التي قبلها
        for a in (66,71,116,117,183):
            k=next(i for i,x in enumerate(U) if x['from']==a);P=U[k]['t'].split('\n\n');b=U[k+1]['from'];n=w(d['ayahs'][b-1])[:4]
            i=max(i for i,p in enumerate(P) if '﴿' in p and w(p[p.index('﴿'):])[:4]==n);assert i>=len(P)-2-(a==66)*7,(a,i,len(P))
            U[k]['t']='\n\n'.join(P[:i]);U[k+1]['t']='\n\n'.join(P[i:]+[U[k+1]['t']])
        W(3,d)
        d=J(36);U=d['src']['uthaymeen'];k=next(i for i,x in enumerate(U) if x['from']==13);g=[x for x in U if 13<=x['from']<=17]   # كلام متصل وفوائد مشتركة: مقطع واحد
        U[k:k+len(g)]=[{'from':13,'to':17,'t':'\n\n'.join(x['t'] for x in g)}];W(36,d)
        d=J(51);x=d['src']['baghawi'][0];assert x['from']==7;x['from']=1;W(51,d)
