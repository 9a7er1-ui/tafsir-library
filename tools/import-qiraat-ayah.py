#!/usr/bin/env python3
"""القراءات تحت الآية (الموسوعة القرآنية، والنشر لابن الجزري) من spa5k/tafsir_api إلى src.qiraat وsrc.nashr.
  python3 tools/import-qiraat-ayah.py /path/to/tafsir_api [--apply]   (من جذر المستودع)
يعيد إنتاج السور الموجودة أصلًا (١ و٦٧–١١٤) للمطابقة، ولا يكتب إلا السور ٢–٦٦."""
import json,re,sys
R=sys.argv[1]+'/tafsir/';N={'qiraat':'al-qira-at-al-mawsoo-ah-al-qur-aniyyah','nashr':'al-nashr-li-ibn-al-jazari'}
# كتل وضعها المصدر تحت الآية المجاورة، ولفظها في الآية الأخرى: (السورة، آية المصدر، أول الكتلة، الآية الصحيحة)
MOVES=[(2,107,'سئل:',108),(2,208,'مرضاة:',207),(4,62,'تعالوا:',61),(4,68,'وحسن:',69),(4,137,'نزل ... أنزل:',136),
       (6,57,'ضللت:',56),(7,173,'ذريتهم:',172),(10,3,'حقا:',4),(66,3,'تظاهرا:',4)]
def clean(t):
    notes=re.findall(r'\[\[(.*?)\]\](?!\])',t,re.S);t=re.sub(r'\[\[.*?\]\](?!\])','',t,flags=re.S)
    if notes:t+='\n\n'+'\n\n'.join('(حاشية: '+x.strip()+')' for x in notes)
    t=re.sub(r'\(p-[٠-٩0-9]+\)\s?','',t.replace('\r',''));return re.sub(r'\n{3,}','\n\n',t).strip()
def segs(k,s):
    d=json.load(open(f'{R}{N[k]}/{s}.json',encoding='utf8'));out=[]
    d=d.get('ayahs',d) if isinstance(d,dict) else d
    if k=='qiraat':
        for (S,a,h,b) in MOVES:
            if S!=s:continue
            x=next(x for x in d if x['ayah']==a);i=x['text'].index(h);assert (i==0 or x['text'][i-2:i]=='\n\n') and not any(y['ayah']==b for y in d)
            d.append({'ayah':b,'text':x['text'][i:]});x['text']=x['text'][:i]
    for x in sorted(d,key=lambda x:x['ayah']):
        t=clean(x['text'])
        if not t:continue
        if out and out[-1]['t']==t and out[-1]['to']==x['ayah']-1:out[-1]['to']=x['ayah']
        else:out.append({'from':x['ayah'],'to':x['ayah'],'t':t})
    return out
if __name__=='__main__':
    bad=0;n={'qiraat':0,'nashr':0};c=0
    for s in range(1,115):
        f=f'data/s{s:03d}.json';d=json.load(open(f,encoding='utf8'))
        for k in N:
            v=segs(k,s);assert all(1<=x['from']<=x['to']<=d['n'] for x in v),(k,s)
            if s==1 or s>66:
                o=d['src'].get(k) or []
                if [(x['from'],x['to'],x['t']) for x in o]!=[(x['from'],x['to'],x['t']) for x in v]:
                    bad+=1;print('اختلاف مع الموجود:',k,s,len(o),len(v),[(repr(a['t'][-60:]),repr(b['t'][-60:])) for a,b in zip(o,v) if a!=b][:1])
            else:
                d['src'][k]=v;n[k]+=sum(x['to']-x['from']+1 for x in v);c+=sum(len(x['t']) for x in v)
        if '--apply' in sys.argv and 1<s<67:json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print('سور مختلفة عن الموجود:',bad,'| آيات:',n,'| حروف:',c)
