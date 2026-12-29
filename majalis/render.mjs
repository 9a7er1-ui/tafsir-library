// فتح ملفات PDF ورسم الصفحات، مع تجهيز الصفحات المجاورة مسبقًا.
import {file,files,getText,putText} from './db.mjs'
import {clean,loose} from './ui.mjs'
const at=p=>new URL(p,import.meta.url).href
let lib;export async function pdf(){if(!lib){lib=await import('./pdf/pdf.min.mjs');lib.GlobalWorkerOptions.workerSrc=at('pdf/pdf.worker.min.mjs')}return lib}
export async function openBlob(blob){return (await pdf()).getDocument({data:new Uint8Array(await blob.arrayBuffer()),isEvalSupported:false,standardFontDataUrl:at('pdf/standard_fonts/'),wasmUrl:at('pdf/wasm/')}).promise}
const docs=new Map(),shots=new Map()
export function doc(key){
 let p=docs.get(key);if(p){docs.delete(key);docs.set(key,p);return p}
 p=(async()=>{if(!files.has(key))throw Error('هذا الملف لم يصل إلى هذا الجهاز بعد');return openBlob(await file(key))})();docs.set(key,p);p.catch(()=>docs.delete(key))
 if(docs.size>4){const [k,o]=docs.entries().next().value;docs.delete(k);for(const [s,v] of shots)if(v.file===k){shots.delete(s)}o.then(d=>setTimeout(()=>d.destroy(),3000),()=>{})}
 return p
}
const chain=new Map()
async function draw(key,fp,width){
 const page=await (await doc(key)).getPage(fp),v1=page.getViewport({scale:1}),h=width*v1.height/v1.width
 const dpr=Math.min(devicePixelRatio||1,2.5,Math.sqrt(7e6/(width*h))),v=page.getViewport({scale:width/v1.width*dpr}),c=document.createElement('canvas')
 c.width=Math.floor(v.width);c.height=Math.floor(v.height)
 await page.render({canvas:c,viewport:v}).promise;return c
}
// ترجع لوحة الصفحة بعرض معيّن؛ الأحدث يبقى والأقدم يُحرَّر حفاظًا على ذاكرة الجهاز.
export function shot(key,fp,width){
 width=Math.round(width);const k=key+'|'+fp+'|'+width;let s=shots.get(k)
 if(s){shots.delete(k);shots.set(k,s);return s.p}
 s={file:key,p:draw(key,fp,width)};shots.set(k,s);s.p.then(c=>s.c=c,()=>shots.delete(k))
 for(const [o,v] of shots){if(shots.size<=7)break;if(v.c&&!v.c.isConnected&&o!==k){shots.delete(o);v.c.width=0}}
 return s.p
}
export function forget(){for(const v of shots.values())if(v.c&&!v.c.isConnected)v.c.width=0;shots.clear();for(const p of docs.values())p.then(d=>d.destroy(),()=>{});docs.clear()}
export async function ratio(key,fp){const v=(await (await doc(key)).getPage(fp)).getViewport({scale:1});return {w:v.width,h:v.height}}

// حدود المكتوب في الصفحة، لقص الهوامش البيضاء دون مساس بالملف.
const boxes=new Map()
async function ink(key,fp){
 const k=key+'|'+fp;if(boxes.has(k))return boxes.get(k)
 const page=await (await doc(key)).getPage(fp),v1=page.getViewport({scale:1}),v=page.getViewport({scale:240/v1.width}),c=document.createElement('canvas');c.width=240;c.height=Math.round(v.height)
 await page.render({canvas:c,viewport:v}).promise
 const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,lum=i=>(d[i*4]+d[i*4+1]*2+d[i*4+2])/4
 const edge=[];for(let x=0;x<w;x+=6)edge.push(lum(x),lum((h-1)*w+x));edge.sort((a,b)=>a-b);const bg=edge[edge.length>>1]
 const cols=new Uint16Array(w),rows=new Uint16Array(h);for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(Math.abs(lum(y*w+x)-bg)>45){cols[x]++;rows[y]++}
 const lo=(a,m)=>a.findIndex(q=>q>m),hi=(a,m)=>{let i=a.length-1;while(i>=0&&a[i]<=m)i--;return i}
 const x0=lo(cols,0),x1=hi(cols,0),y0=lo(rows,0),y1=hi(rows,0),r=x0<0?null:[x0/w,y0/h,(x1+1)/w,(y1+1)/h];boxes.set(k,r);c.width=0;return r
}
const crops=new Map()
// قص واحد ثابت للصفحات الفردية وآخر للزوجية في كل ملف، حتى لا يتقافز النص بين الصفحات.
export function autoCrop(key,odd){
 const k=key+odd;if(!crops.has(k))crops.set(k,(async()=>{
  const d=await doc(key),pages=[];for(let i=odd?1:2;i<=d.numPages;i+=2)pages.push(i)
  const step=Math.max(1,Math.floor(pages.length/10)),pick=pages.filter((_,i)=>i%step===0).slice(0,12);let b=null
  for(const p of pick){const r=await ink(key,p);if(r)b=b?[Math.min(b[0],r[0]),Math.min(b[1],r[1]),Math.max(b[2],r[2]),Math.max(b[3],r[3])]:r}
  if(!b)return [0,0,1,1];const g=.015;return [Math.max(0,b[0]-g),Math.max(0,b[1]-g),Math.min(1,b[2]+g),Math.min(1,b[3]+g)]
 })().catch(()=>{crops.delete(k);return [0,0,1,1]}));return crops.get(k)
}
// صفحة قد يخرج مكتوبها عن القص الموحّد: نوسّع لها القص فلا يُخفى حرف.
export async function cropFor(key,fp){const [a,r]=await Promise.all([autoCrop(key,fp%2===1),ink(key,fp)]);return r?[Math.min(a[0],Math.max(0,r[0]-.01)),Math.min(a[1],Math.max(0,r[1]-.01)),Math.max(a[2],Math.min(1,r[2]+.01)),Math.max(a[3],Math.min(1,r[3]+.01))]:a}

// بعض ملفات PDF تخزّن العربية بترتيب الرسم لا القراءة؛ نكشفه من أشكال الحروف ونعيده.
const FIN=/[\uFE80-\uFEFC]/,kind=c=>{const o=c.charCodeAt(0);if(o<0xFE80||o>0xFEF4)return '';const G=[[0xFE8F,4],[0xFE95,2],[0xFE97,4],[0xFEA9,2],[0xFEB1,4],[0xFEED,2],[0xFEEF,2],[0xFEF1,4]];let b=0xFE80,k=1;for(const [x,y] of G)if(o>=x){b=x;k=y}if(k===1)return '';return ['iso','fin','ini','mid'][(o-b)%k]}
const turnWord=w=>{const r=[...w].reverse().join('');return r.replace(/[()\[\]«»]/g,c=>({'(':')',')':'(','[':']',']':'[','«':'»','»':'«'}[c]))}
export function logical(line){
 const words=line.split(' ');let rev=0,fwd=0
 for(const w of words){const k=[...w].map(kind).filter(Boolean);if(k.length<2)continue;if(k[0]==='fin'||k.at(-1)==='ini')rev++;else if(k[0]==='ini'||k.at(-1)==='fin')fwd++}
 return rev>fwd?words.map(w=>FIN.test(w)?turnWord(w):w).reverse().join(' '):line
}
const flipped=T=>{const t=T.join(' ').normalize('NFKC');return (t.match(/لا(?=[\s.،]|$)/g)||[]).length>3*((t.match(/(^|\s)ال/g)||[]).length+3)}
// نصوص الصفحات للبحث (تُستخرج مرة وتُحفظ على الجهاز).
export async function texts(key,step){
 const old=await getText(key);if(old?.v===2)return old.T
 const d=await doc(key),out=[];for(let i=1;i<=d.numPages;i++){const t=await (await d.getPage(i)).getTextContent();out.push(t.items.map(x=>x.str+(x.hasEOL?'\n':'')).join('').split('\n').map(logical).join('\n'));if(i%10===0)step?.(i,d.numPages)}
 const T=flipped(out)?out.map(p=>p.split('\n').map(turnWord).join('\n')):out
 await putText(key,{v:2,T});return T
}
export async function marks(key,fp,q){
 const page=await (await doc(key)).getPage(fp),v=page.getViewport({scale:1}),t=await page.getTextContent(),words=loose(q).split(' ').filter(w=>w.length>1),out=[]
 const lines=[];for(const i of t.items){if(!i.str.trim())continue;const [x,y]=v.convertToViewportPoint(i.transform[4],i.transform[5]),h=i.height||12,l=lines.find(l=>Math.abs(l.y-y)<h*.4);if(l){l.s.push(i.str);l.x0=Math.min(l.x0,x);l.x1=Math.max(l.x1,x+i.width)}else lines.push({y,h,x0:x,x1:x+i.width,s:[i.str]})}
 for(const l of lines){const raw=l.s.join(''),z=[raw,logical(raw),turnWord(raw)].map(loose);if(words.some(w=>z.some(q=>q.includes(w))))out.push([l.x0/v.width,(l.y-l.h)/v.height,(l.x1-l.x0)/v.width,l.h*1.35/v.height])}
 return out
}
