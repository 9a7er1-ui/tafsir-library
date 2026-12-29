import I from './icons.mjs'
import {data,save,files,file} from './db.mjs'
import {ls} from './keep.mjs'
export {ls}
export const $=(s,p=document)=>p.querySelector(s),$$=(s,p=document)=>[...p.querySelectorAll(s)]
export const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const n=x=>String(x).replace(/\d/g,i=>'٠١٢٣٤٥٦٧٨٩'[i]),unN=x=>String(x).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d))
export const icon=(name,w=21)=>`<svg width="${w}" height="${w}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${I[name]||''}</svg>`
export const btn=(a,i,label='',title=label,cl='')=>`<button type="button" data-a="${a}" class="${cl} ${label?'':'square'}" title="${esc(title)}" aria-label="${esc(title)}">${i?icon(i):''}${label}</button>`
export const act=(name,fun,p=document)=>{const el=$('[data-a="'+name+'"]',p);if(el)el.onclick=fun;return el}
export const each=(sel,cb,p=document)=>$$(sel,p).forEach(el=>el.onclick=e=>cb(el,e))
// بعض ملفات PDF تعكس حرفي «لا» و«ين» داخل الكلمة؛ نسوّي بين الصورتين عند المقارنة وحدها (الطول ثابت).
export const loose=t=>clean(t).replace(/ال/g,'لا').replace(/ين/g,'ني')
export const clean=t=>String(t||'').normalize('NFKC').replace(/[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640\u200c-\u200f]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim().toLowerCase()
export const countPages=v=>v===1?'صفحة واحدة':v===2?'صفحتان':n(v)+(v<11?' صفحات':' صفحة')
export const countLessons=v=>v===1?'درس واحد':v===2?'درسان':n(v)+(v>=3&&v<=10?' دروس':' درسًا')
export const date=t=>new Date(t).toLocaleDateString('ar-SA-u-ca-islamic-umalqura-nu-arab',{weekday:'long',day:'numeric',month:'long'})
export const when=t=>date(t)+' · '+new Date(t).toLocaleTimeString('ar-SA-u-nu-arab',{hour:'numeric',minute:'2-digit'})
export const mins=ms=>{const m=Math.max(0,Math.round(ms/60000));return m===1?'دقيقة':m===2?'دقيقتان':n(m)+(m>=3&&m<=10?' دقائق':' دقيقة')}

$('#app').innerHTML='<main></main><dialog id="modal"></dialog><div id="notice" role="status"></div>'
export const main=$('main'),modal=$('#modal')
let tt,busy=false
export function tell(msg){const t=$('#notice');t.textContent=msg;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),3600)}
export function close(){if(modal.open)modal.close();modal.innerHTML='';modal.className=''}
export function popup(title,html,cls=''){
 modal.className=cls;modal.innerHTML=`<header><h2>${esc(title)}</h2>${btn('close','X','','إغلاق')}</header><div class="body">${html}</div>`
 if(!modal.open){modal.showModal();pressed=armed=false}
 act('close',close,modal);modal.scrollTop=0
}
// رفع الإصبع بعد الضغط المطوّل يولّد نقرة؛ لا تُغلق النافذة بها.
let armed=false,pressed=false;modal.addEventListener('pointerdown',e=>{pressed=true;armed=e.target===modal},true)
modal.onclick=e=>{if(busy||!armed||e.target!==modal)return;const q=modal.getBoundingClientRect();if(e.clientX<q.left||e.clientX>q.right||e.clientY<q.top||e.clientY>q.bottom)close()}
modal.addEventListener('cancel',e=>{if(busy)e.preventDefault()})
modal.addEventListener('click',e=>{if(!pressed&&e.detail){e.stopPropagation();e.preventDefault()}},true)
export function ask(t,msg,fn,yes='تأكيد',danger=true){popup(t,`<p>${esc(msg)}</p><div class="actions">${btn('ok','Check',yes,yes,danger?'danger':'primary')}${btn('no',null,'إلغاء')}</div>`);act('ok',()=>{close();fn()},modal);act('no',close,modal)}
export async function work(msg,fn){
 if(busy)return;popup(msg,'<div class="wait"><i></i><span id="part">جارٍ التجهيز…</span></div>');busy=true;$('header button',modal).disabled=true
 try{const r=await fn(s=>{const p=$('#part');if(p)p.textContent=s});busy=false;close();return r}catch(e){busy=false;close();console.warn(e);tell(e.message||'تعذّر إتمام العملية')}
}
export function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000)}
export async function script(name){if(document.querySelector(`[data-s="${name}"]`))return;await new Promise((ok,no)=>{const s=document.createElement('script');s.src=new URL(name+'.js',import.meta.url);s.dataset.s=name;s.onload=ok;s.onerror=()=>{s.remove();no(Error('تعذّر تحميل الأداة'))};document.body.append(s)})}
export async function image(el,key){const b=await file(key);if(!b||!el)return;const u=URL.createObjectURL(b);el.onload=()=>URL.revokeObjectURL(u);el.src=u}

export const colors=['#10584d','#793444','#23466c','#76603c','#535439','#573958','#3c5461','#653722'],labels=['أخضر','عنّابي','أزرق','عسلي','زيتوني','بنفسجي','رمادي','بني']
export const pens=['#b98932','#287759','#3075af','#ab414b','#835499','#c9702b']
const penNames=['حاشية عامة','فائدة','شرح وتوضيح','تصحيح أو استدراك','نقل من مصدر آخر','تنبيه مهم']
const catNames=['تفسيرية','حديثية','فقهية','عقدية','لغوية','تربوية','مواعظ ورقائق','قصص ومواقف','لخطب الجمعة','تحتاج إلى مراجعة']
export const prefs=()=>({key:'prefs',kind:'prefs',pens:penNames,cats:catNames,shelves:[],...data.get('prefs')})
export const setPrefs=p=>save({...prefs(),...p})
export const statusNames=['لم يبدأ','جاهز للإلقاء','جارٍ شرحه','تم إلقاؤه','قيد التحضير','يحتاج إلى مراجعة'],statusOrder=[0,4,1,2,3,5],statusColor=['#a9aca4','#3075af','#c9702b','#287759','#b98932','#ab414b']
export const modes={reading:'التحضير',talk:'الإلقاء',preview:'المعاينة'},modeIcon={reading:'BookOpen',talk:'Mic',preview:'Eye'}
export const colorSet=(list,v,names)=>'<div class="colors">'+list.map((c,i)=>`<button style="--h:${c}" type="button" data-c="${i}" title="${esc(names[i])}" aria-label="${esc(names[i])}" class="${v===i?'selected':''}">${icon('Check',17)}</button>`).join('')+'</div>'
export function setupColors(cb){each('[data-c]',el=>{$('.colors .selected')?.classList.remove('selected');el.classList.add('selected');cb?.(+el.dataset.c)})}
export const selected=()=>Number($('.colors .selected')?.dataset.c||0)

export const all=()=>[...data.values()].filter(r=>!r.deleted),books=()=>all().filter(r=>r.kind==='book'),getBook=k=>{const b=data.get('book-'+k);return b&&!b.deleted?b:null}
// صفحات الكتاب متتابعة: الدرس قد يبدأ من منتصف ملف (from)، وقد تُقسم الصفحة المزدوجة (split).
export const flat=b=>b.lessons.flatMap(l=>Array.from({length:l.pages},(_,i)=>(l.split?[1,2]:[0]).map(half=>({lesson:l.id,page:i+1,fp:i+1+(l.from||0),half,l}))).flat())
export const pos=(b,v)=>data.get('at-'+b.id+'-'+v)
export const find=(items,p)=>{if(!p)return -1;let i=items.findIndex(z=>z.lesson===p.lesson&&z.page===p.page&&(!p.half||!z.half||z.half===p.half));return i}
export const latest=()=>all().filter(r=>r.kind==='position'&&getBook(r.book)?.lessons.length).sort((a,b)=>(b.at||b.rev)-(a.at||a.rev))[0]
export const notes=b=>all().filter(r=>r.kind==='note'&&getBook(r.book)?.lessons.some(l=>l.id===r.lesson)&&(!b||b.id===r.book)).sort((a,b)=>b.rev-a.rev)
export const missing=b=>b.lessons.filter(l=>!files.has(l.file))
export const initMode=()=>ls.mode||(matchMedia('(pointer:fine)').matches&&!navigator.maxTouchPoints?'preview':'reading')
export const local=(b,o)=>{const k='v-'+b.id,v=JSON.parse(ls[k]||'{}');if(o){Object.assign(v,o);ls[k]=JSON.stringify(v)}return v} // خيارات عرض الكتاب على هذا الجهاز
