// الاتصال بمساحة المزامنة. لا يعمل حتى يُملأ config.mjs ويُدخل رمز الربط.
import {URL_BASE,KEY} from './config.mjs'
import {ls} from './keep.mjs'
const PART=1<<20
export const normal=c=>c.toUpperCase().replace(/[^A-Z2-9]/g,'')
async function call(fn,args,tries=3){
 let last
 for(let i=0;i<tries;i++){
  try{
   const r=await fetch(URL_BASE+'/rest/v1/rpc/'+fn,{method:'POST',cache:'no-store',headers:{'content-type':'application/json',apikey:KEY},body:JSON.stringify({p_code:ls.pair,...args}),signal:AbortSignal.timeout(60000)})
   const t=await r.text();if(r.ok)return t?JSON.parse(t):null
   const e=Error('تعذّرت المزامنة');if(t.includes('bad_code'))e.code='code';last=e;if(r.status<500)throw e
  }catch(e){last=e;if(e.code==='code')throw e}
  await new Promise(r=>setTimeout(r,600*2**i))
 }
 throw last
}
const b64=b=>new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result.slice(r.result.indexOf(',')+1));r.onerror=()=>no(r.error);r.readAsDataURL(b)})
export const remote={
 ready:()=>!!URL_BASE,on:()=>!!(URL_BASE&&ls.pair),
 newCode(){const A='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',r=crypto.getRandomValues(new Uint8Array(20));return [...r].map(x=>A[x%32]).join('')},
 claim:code=>call('majalis_claim',{p_code:code},1),
 check:code=>call('majalis_list',{p_code:code},1),
 rotate:code=>call('majalis_rotate',{p_new:code},1),
 list:()=>call('majalis_list',{}),
 get:k=>call('majalis_get',{p_key:k}),
 put:(k,base,body)=>call('majalis_put',{p_key:k,p_base:base,p_rev:body.rev,p_body:body}),
 files:async()=>new Set(await call('majalis_files',{})),
 async putFile(f,blob){const n=Math.max(1,Math.ceil(blob.size/PART)),have=new Set(await call('majalis_parts',{p_file:f}));for(let i=0;i<n;i++)if(!have.has(i))await call('majalis_part_put',{p_file:f,p_n:i,p_total:n,p_type:blob.type||'application/octet-stream',p_data:await b64(blob.slice(i*PART,(i+1)*PART))})},
 async getFile(f){const out=[];let n=1,type='';for(let i=0;i<n;i++){const p=await call('majalis_part_get',{p_file:f,p_n:i});if(!p)throw Error('الملف ناقص');n=p.total;type=p.type;out.push(Uint8Array.from(atob(p.data.replace(/\s/g,'')),c=>c.charCodeAt(0)))}return new Blob(out,{type})}
}
