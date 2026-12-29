// التخزين على الجهاز، ودمج التعديلات، والمزامنة.
import {ls} from './keep.mjs'
import {remote} from './cloud.mjs'
let db,task=null,again=false,timer,paused=false
export const data=new Map(),files=new Set(),id=()=>crypto.randomUUID()
export const problems=new Map() // الملفات التي تعذّر نقلها: المعرّف ← السبب
export let state='local',progress=''
const say=(s,p='')=>{state=s;progress=p;dispatchEvent(new Event('syncstate'))}
function op(store,method,...args){return new Promise((ok,no)=>{
 const tx=db.transaction(store,/^(put|delete)$/.test(method)?'readwrite':'readonly'),rq=tx.objectStore(store)[method](...args)
 tx.oncomplete=()=>ok(rq.result);tx.onabort=tx.onerror=()=>no(tx.error||Error('تعذّر الحفظ على الجهاز'))
})}
export async function init(){
 db=await new Promise((ok,no)=>{const r=indexedDB.open('majalis2',1);r.onupgradeneeded=()=>{for(const s of ['records','files','text'])r.result.createObjectStore(s)};r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})
 for(const k of await op('files','getAllKeys'))files.add(k)
 for(const r of await op('records','getAll'))data.set(r.key,r)
 navigator.storage?.persist?.().catch(()=>{})
}
export const file=k=>op('files','get',k)
export async function putFile(k,blob){await op('files','put',blob,k);files.add(k);problems.delete(k)}
export async function dropFile(k){await op('files','delete',k);await op('text','delete',k);files.delete(k)}
export const getText=k=>op('text','get',k),putText=(k,v)=>op('text','put',v,k)
export async function sha(blob){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',await blob.arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('')}

const strip=({dirty,base,...r})=>r
export function save(rec,{keepRev=false}={}){
 const old=data.get(rec.key),r={...rec,rev:keepRev&&rec.rev?rec.rev:Math.max(Date.now(),(old?.rev||0)+1),dirty:true,base:old?.base||0}
 data.set(r.key,r);clearTimeout(timer);timer=setTimeout(sync,1500);if(remote.on())say('pending')
 return op('records','put',r,r.key)
}
// دمج نسختين من سجل واحد بلا فقد: الدروس واحدًا واحدًا، ونصوص الحواشي المتعارضة تبقى كلها.
export function merge(a,b){
 a=strip(a);b=strip(b)
 const [hi,lo]=(a.rev||0)>=(b.rev||0)?[a,b]:[b,a],out=structuredClone(hi)
 if(hi.kind==='book'&&lo.kind==='book'){
  const live=new Map(),gone=new Map()
  for(const r of [lo,hi]){
   for(const l of r.lessons||[]){const o=live.get(l.id);if(!o||(l.rev||0)>=(o.rev||0))live.set(l.id,l)}
   for(const l of r.trash||[]){const o=gone.get(l.id);if(!o||(l.at||0)>=(o.at||0))gone.set(l.id,l)}
  }
  for(const [k,g] of gone)if(live.has(k)){if((g.at||0)>(live.get(k).rev||0))live.delete(k);else gone.delete(k)}
  const order=(hi.lessons||[]).map(l=>l.id).filter(k=>live.has(k)),from=(lo.lessons||[]).map(l=>l.id)
  for(const k of live.keys())if(!order.includes(k)){const i=from.indexOf(k);let j=-1;for(let q=i-1;q>=0&&j<0;q--)j=order.indexOf(from[q]);order.splice(j<0&&i>0?order.length:j+1,0,k)}
  out.lessons=order.map(k=>live.get(k));out.trash=[...gone.values()]
 }
 if(hi.kind==='note'&&!hi.deleted&&!lo.deleted){
  const alts=new Set([...(hi.alts||[]),...(lo.alts||[])]);if(lo.text&&lo.text!==hi.text)alts.add(lo.text)
  alts.delete(hi.text);if(alts.size)out.alts=[...alts]
 }
 if(hi.kind==='ink'){
  const gone=new Set([...(hi.gone||[]),...(lo.gone||[])]),m=new Map()
  for(const s of [...(lo.strokes||[]),...(hi.strokes||[])])if(!gone.has(s.id))m.set(s.id,s)
  out.strokes=[...m.values()];out.gone=[...gone]
 }
 if(hi.kind==='position'){
  const h=[...(hi.hist||[]),...(lo.hist||[])];if(lo.lesson!==hi.lesson||lo.page!==hi.page)h.push({lesson:lo.lesson,page:lo.page,t:lo.rev})
  const seen=new Set();out.hist=h.sort((x,y)=>y.t-x.t).filter(x=>{const k=x.lesson+x.page+x.t;return !seen.has(k)&&seen.add(k)}).slice(0,12)
 }
 return out
}
export const refs=r=>r.deleted?[]:[...(r.lessons||[]).flatMap(l=>[l.file,l.prev?.file]),r.image,...(r.images||[]),r.cover].filter(Boolean)
const same=(a,b)=>{const s=o=>JSON.stringify(o,(k,v)=>k==='rev'?undefined:v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort()):v);return s(strip(a))===s(strip(b))}
async function pull(index){
 let changed=false;const there=new Set(index.map(x=>x[0]))
 for(const r of data.values())if(r.base&&!there.has(r.key)){r.base=0;r.dirty=true} // مساحة جديدة: يُرفع كل شيء
 for(const [k,rev] of index){
  const mine=data.get(k);if(mine&&mine.base===rev)continue
  const theirs=await remote.get(k);if(!theirs)continue
  let r
  if(!data.get(k)?.dirty)r={...theirs,base:theirs.rev,dirty:false}
  else{const now=data.get(k),m=merge(now,theirs);r=same(m,theirs)?{...theirs,base:theirs.rev,dirty:false}:{...m,rev:Math.max(now.rev,theirs.rev)+1,base:theirs.rev,dirty:true}}
  data.set(k,r);await op('records','put',r,k);changed=true
 }
 return changed
}
async function run(){
 if(!remote.on())return say('local')
 if(!navigator.onLine)return say('offline')
 say('running');let changed=false
 try{
  for(let round=0;round<4;round++){
   changed=await pull(await remote.list())||changed
   let clash=false
   for(const r of [...data.values()].filter(r=>r.dirty)){
    if(await remote.put(r.key,r.base||0,strip(r))){
     const now=data.get(r.key),done=now===r?{...r,dirty:false,base:r.rev}:{...now,base:r.rev}
     data.set(r.key,done);await op('records','put',done,r.key)
    }else clash=true
   }
   if(!clash)break
  }
  const there=await remote.files(),need=new Set([...data.values()].flatMap(refs));problems.clear()
  const todo=[...need].filter(f=>!files.has(f)||!there.has(f));let done=0
  for(const f of todo){
   if(paused)break
   say('running',`${++done} / ${todo.length}`)
   try{
    if(!files.has(f)){if(!there.has(f))throw Error('لم يُرفع بعد من الجهاز الآخر');await putFile(f,await remote.getFile(f));changed=true}
    else await remote.putFile(f,await file(f))
   }catch(e){problems.set(f,e.message||'تعذّر النقل')}
  }
  ls.lastsync=Date.now()
  say(paused?'pending':problems.size?'partial':'ok')
 }catch(e){console.warn('sync',e);say(navigator.onLine?'error':'offline',e.code==='code'?'رمز الربط غير صحيح':'')}
 if(changed)dispatchEvent(new Event('newdata'))
}
export function sync(){
 if(paused||!db)return Promise.resolve()
 if(task){again=true;return task}
 return task=run().finally(()=>{task=null;if(again){again=false;setTimeout(sync,300)}})
}
// لا مزامنة أثناء الإلقاء إطلاقًا.
export function pause(on){paused=on;if(!on)setTimeout(sync,1500)}
addEventListener('online',sync)
document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync()})
setInterval(()=>{if(!document.hidden)sync()},60000)
