# ملفات المختصر الخفيفة للوحة التفسير الجانبية في المصحف: data/x/NNN.json (المختصر وحده من data/sNNN.json)
# شغّله بعد أي تعديل على المختصر في data/sNNN.json:  python3 tools/build-mukhtasar.py
import json,os
os.makedirs('data/x',exist_ok=True)
fj=json.load(open('files.json',encoding='utf-8'))
lst=[x for x in fj['mushaf'] if not x[0].startswith('data/x/')]
for s in range(1,115):
    d=json.load(open(f'data/s{s:03d}.json',encoding='utf-8'))
    m=(d.get('src') or {}).get('mukhtasar')
    p=f'data/x/{s:03d}.json'
    json.dump(m or [],open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    lst.append([p,os.path.getsize(p)])
fj['mushaf']=lst
json.dump(fj,open('files.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('ok',sum(x[1] for x in lst if x[0].startswith('data/x/'))//1024,'KB')
