// شاشة القراءة: التحضير والإلقاء والمعاينة.
import {data,save,id,putFile,files,pause,sync,problems} from './db.mjs'
import {$,$$,ls,esc,n,unN,icon,btn,act,each,main,modal,popup,close,ask,tell,clean,loose,countPages,mins,when,image,pens,prefs,colorSet,setupColors,selected,modes,modeIcon,statusNames,statusOrder,all,getBook,flat,pos,find,notes,local,initMode} from './ui.mjs'
import {doc,shot,forget,ratio,cropFor,texts,marks} from './render.mjs'
import {toc,home,noteList,markList,readyCheck} from './library.mjs'

export let cur=null
let view='reading',items=[],at=0,zoom=1,job=0,shown=[],back=null,placing=null,hideNotes=false,tool=null,undo=[],redo=[],found=null,talk=null,half=null,hideT,saveT,scrollLock=false,wantFlash=false
const S={get dir(){return ls.turn||'x'},get tap(){return view==='talk'?ls.talktap==='1':ls.tap!=='0'},get sens(){return +(ls.sens||48)}}
const stage=()=>$('#stage'),bare=()=>$('#deck')?.classList.contains('bare')
const talking=()=>view==='talk'
const double=()=>S.dir!=='c'&&ls.double==='1'&&innerWidth>innerHeight&&innerWidth>900

// ——— إبقاء الشاشة مضيئة ———
let lock=null,video=null
async function awake(){
 if(!cur||document.hidden)return false
 if(lock&&!lock.released)return true
 try{lock=await navigator.wakeLock.request('screen');lock.addEventListener('release',()=>{if(cur&&!document.hidden)setTimeout(awake,300)});return true}catch{return fallback()}
}
async function fallback(){ // أجهزة لا تدعم الخاصية: مقطع صامت صغير يُبقي الشاشة
 try{if(!video){const c=document.createElement('canvas');c.width=c.height=2;c.getContext('2d').fillRect(0,0,2,2);video=document.createElement('video');video.muted=video.playsInline=video.loop=true;video.srcObject=c.captureStream(1);video.style.cssText='position:fixed;width:1px;height:1px;opacity:.01;pointer-events:none';document.body.append(video)}await video.play();return !video.paused}catch{return false}
}
export const testAwake=async()=>{if(cur)return awake();try{const l=await navigator.wakeLock.request('screen');await l.release();return true}catch{return false}}
function sleep(){lock?.release().catch(()=>{});lock=null;video?.pause()}
document.addEventListener('visibilitychange',()=>{if(cur){if(document.hidden)remember(true);else awake()}})
addEventListener('pagehide',()=>cur&&remember(true))
document.addEventListener('pointerdown',()=>{if(cur&&(!lock||lock.released))awake()},{passive:true})

// ——— لا خروج من الكتاب إلا بزره ———
const guard=()=>{if(!history.state?.reader)history.pushState({reader:1},'')}
addEventListener('popstate',()=>{if(cur){history.pushState({reader:1},'');tell(talking()?'للخروج من الإلقاء اضغط زر الخروج مطوّلًا':'للخروج اضغط زر المكتبة')}})

export function read(b,v='reading',p=null,o={}){
 close();b=getBook(b.id);if(!b)return
 if(!b.lessons.length)return toc(b)
 clearTimeout(hideT);cur=b;view=v;items=flat(b);back=null;placing=null;tool=null;undo=[];redo=[];found=o.find||null;half=null;hideNotes=v==='talk'&&ls.talknotes==='0'
 const L=local(b);zoom=L.zoom||1
 let from=p||pos(b,v),i=find(items,from),msg='',mark=data.get('mark-'+b.id+'-'+v);if(mark?.deleted)mark=null
 const sess=pos(b,v)?.s,old=Date.now()-(pos(b,v)?.at||0)>30*60000
 if(!p&&mark&&mark.s===sess&&sess&&(!o.resume||old)&&find(items,mark)>=0){i=find(items,mark);from=mark;msg='فُتح عند علامة «توقفت هنا»'}
 if(from&&i<0){i=0;msg='تغيّر هذا الكتاب، ففُتح من أوله. راجع «علامات التوقف»'}
 if(from?.file&&items[i]&&from.file!==items[i].l.file)msg='استُبدل ملف هذا الدرس، فتحقّق من موضعك'
 i=Math.max(0,i)
 const T=JSON.parse(ls.talk||'null')
 if(v==='talk'){talk=o.resume&&!old&&T?.book===b.id?T:{book:b.id,id:id(),t:Date.now(),lesson:items[i].lesson,page:items[i].page};ls.talk=JSON.stringify(talk);pause(true)}else{talk=null;delete ls.talk;pause(false)}
 wantFlash=from===mark&&!!mark||!!o.flash
 document.body.className='reader t-'+(ls.theme||'light')+(v==='talk'?' talking':'');paint()
 guard();awake();gestures();ls.session=JSON.stringify([b.id,v])
 session=o.resume&&!old&&sess?sess:id()
 const start=S.dir==='c'?continuous(i,from?.y):go(i,from?.y??null)
 start.then(()=>{wantFlash=false;msg&&tell(msg)})
 if(v==='talk')bars(false);else later()
}
let session=null
const later=()=>{clearTimeout(hideT);hideT=setTimeout(()=>{if(cur&&!modal.open&&!placing&&!tool&&!$('#bubble')?.dataset.key)bars(false)},3100)}
function bars(on){clearTimeout(hideT);$('#deck')?.classList.toggle('bare',!on);if(on&&talking())hideT=setTimeout(()=>!modal.open&&bars(false),6000)}

function paint(){
 const talkBar=`<div class="bar lower"><div class="line">${btn('back','ChevronRight','','الصفحة السابقة')}<button id="num" data-a="num"></button>${btn('forward','ChevronLeft','','الصفحة التالية')}<div class="flex"></div>${btn('pin','BookmarkPlus','توقفت هنا')}${btn('eye',hideNotes?'EyeOff':'Eye','','إظهار رموز الحواشي أو إخفاؤها')}${btn('guide','Minus','','مؤشر السطر')}${btn('clock','Clock3','','المؤقت')}${btn('lockz',ls.talkzoom==='1'?'LockOpen':'Lock','','قفل التكبير')}</div></div>`
 const bar=`<div class="bar lower"><div class="line">${btn('back','ChevronRight','','الصفحة السابقة')}<input type="range" min="0" max="${items.length-1}" id="range" aria-label="صفحة الكتاب"><button id="num" data-a="num"></button>${btn('forward','ChevronLeft','','الصفحة التالية')}</div>
 <div class="line buttons">${btn('note','MessageSquareText','حاشية')}${btn('pin','BookmarkPlus','توقفت هنا')}${btn('pen','Highlighter','تظليل')}${btn('find','TextSearch','','البحث في الكتاب')}${btn('notes','NotebookPen','','حواشي الكتاب')}${btn('zoomout','ZoomOut','','تصغير')}${btn('zoomin','ZoomIn','','تكبير')}${btn('opts','Settings','','خيارات القراءة')}</div></div>`
 main.innerHTML=`<div id="deck"><div id="stage" class="${S.dir==='c'?'flow':''}"><div id="paper"></div></div><div id="guide" hidden><i></i></div>
 <div class="bar upper">${talking()?`<button data-a="exit" class="hold" aria-label="خروج: اضغط مطوّلًا">${icon('LockOpen')}<span>خروج</span></button>`:btn('leave','LibraryBig','','مكتبتي')}<button data-a="chap" class="rtitle"><b>${esc(cur.title)}</b><small id="subtitle"></small></button><div class="flex"></div>${btn('mode',modeIcon[view],modes[view],modes[view],'mode')}${talking()?'':btn('catalog','ListTree','','الفهرس')}${btn('full','Maximize','','ملء الشاشة')}</div>
 ${talking()?talkBar:bar}<button id="return" hidden></button><div id="folio"></div><div id="timer" hidden></div><div id="placing" hidden></div><div id="inkbar" hidden></div><aside id="bubble" hidden></aside></div>`
 act('leave',leave);holdExit()
 for(const k of ['chap','catalog','num','mode'])act(k,()=>talking()?talkMenu():toc(cur))
 act('note',()=>place('note'));act('pin',()=>place('pin'));act('opts',options);act('find',()=>searchBook());act('pen',inkMode)
 act('notes',()=>{popup('حواشي الكتاب','<div id="results"></div>');noteList(cur)})
 act('full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();bars(false)}catch{bars(false);tell('لملء الشاشة افتح التطبيق من أيقونته على الشاشة الرئيسية')}})
 act('zoomin',()=>resize(zoom+.2));act('zoomout',()=>resize(zoom-.2));act('back',()=>turn(-1));act('forward',()=>turn(1))
 act('eye',()=>{hideNotes=!hideNotes;ls.talknotes=hideNotes?'0':'1';$('[data-a=eye]').innerHTML=icon(hideNotes?'EyeOff':'Eye');overlay()})
 act('guide',()=>{ls.guide=ls.guide==='1'?'0':'1';guide()});act('clock',timerMenu)
 act('lockz',()=>{ls.talkzoom=ls.talkzoom==='1'?'0':'1';$('[data-a=lockz]').innerHTML=icon(ls.talkzoom==='1'?'LockOpen':'Lock');tell(ls.talkzoom==='1'?'التكبير بالإصبعين مسموح':'قُفل التكبير')})
 const r=$('#range');if(r){r.oninput=()=>$('#num').textContent=n(+r.value+1)+' / '+n(items.length);r.onchange=()=>jump(+r.value)}
 $('#return').onclick=()=>{const b=back;back=null;$('#return').hidden=true;if(b)go(b.i,b.y)}
 guide();timer()
}
export function leave(){
 if(!cur)return;remember(true);const b=cur,t=talk,it=items[at];if(document.fullscreenElement)document.exitFullscreen().catch(()=>{})
 cur=null;talk=null;job++;delete ls.session;delete ls.talk;sleep();clearInterval(clock);forget();pause(false)
 if(history.state?.reader)history.replaceState(null,'')
 home();if(t&&Date.now()-t.t>60000)finish(b,t,it)
}
function holdExit(){
 const el=$('[data-a=exit]');if(!el)return;let h
 el.onpointerdown=e=>{e.preventDefault();clearTimeout(hideT);el.classList.add('go');h=setTimeout(leave,900)}
 const stop=()=>{clearTimeout(h);if(el.classList.contains('go')){el.classList.remove('go');tell('اضغط مطوّلًا للخروج')}}
 el.onpointerup=el.onpointercancel=el.onpointerleave=stop;el.oncontextmenu=e=>e.preventDefault()
}
// سجل المجلس يُحفظ قبل أي سؤال، ثم تُعرض إضافة ملاحظة اختيارية.
function finish(b,t,it){
 const rec={key:'talk-'+t.id,kind:'talk',book:b.id,cycle:b.cycle||1,start:t.t,end:Date.now(),from:{lesson:t.lesson,page:t.page},to:{lesson:it.lesson,page:it.page}};save(rec)
 const l=b.lessons.find(l=>l.id===it.lesson),last=it.page===l.pages,guess=last?3:2
 popup('انتهى المجلس',`<p>${esc(b.title)} · ${esc(l.title)}<br>${mins(rec.end-rec.start)}، وتوقفت عند صفحة ${n(it.page)} من ${n(l.pages)}</p><label>حالة الدرس<select id="st">${statusOrder.map(i=>`<option value="${i}" ${i===guess?'selected':''}>${statusNames[i]}</option>`).join('')}</select></label><label>ملاحظة على المجلس<textarea id="tn" rows="3" placeholder="اختياري"></textarea></label><div class="actions">${btn('keep','Check','حفظ','','primary')}</div>`)
 act('keep',()=>{const text=$('#tn').value.trim(),s=+$('#st').value;if(text)save({...data.get(rec.key),text});const k=structuredClone(getBook(b.id)),x=k?.lessons.find(q=>q.id===l.id);if(x){Object.assign(x,{status:s,rev:Date.now()});save(k)}close();home();tell('حُفظ سجل المجلس')},modal)
}

// ——— حفظ الموضع ———
function here(){ // السطر المقابل لأعلى ثلث الشاشة
 const s=stage(),el=shown[0]?.el;if(!s||!el)return null
 const f=$('.full',el).getBoundingClientRect(),r=el.getBoundingClientRect();if(!f.height)return null
 if(r.height<=s.clientHeight+2)return null
 return Math.min(1,Math.max(0,(s.getBoundingClientRect().top+s.clientHeight*.3-f.top)/f.height))
}
function remember(now=false){
 if(!cur||view==='preview'||!items[at])return
 const put=()=>{if(!cur)return;const it=items[at],key='at-'+cur.id+'-'+view,p=data.get(key),y=here();if(p&&!p.deleted&&p.lesson===it.lesson&&p.page===it.page&&(p.half||0)===it.half&&p.s===session&&Math.abs((p.y||0)-(y||0))<.01)return
  let hist=p?.hist||[];if(p&&p.s!==session)hist=[{lesson:p.lesson,page:p.page,t:p.at||p.rev},...hist].slice(0,12)
  save({key,kind:'position',book:cur.id,mode:view,lesson:it.lesson,file:it.l.file,page:it.page,half:it.half,y,s:session,at:Date.now(),hist})}
 clearTimeout(saveT);now?put():saveT=setTimeout(put,60)
}

// ——— عرض الصفحات ———
async function cropOf(it){
 const L=local(cur);let c=[0,0,1,1]
 if(L.crop==='auto')c=await cropFor(it.l.file,it.fp)
 else if(L.crop==='manual'){const m=(it.fp%2?L.odd:L.even)||L.odd||[0,0,0,0];c=[m[3],m[0],1-m[1],1-m[2]]}
 if(it.half===1)c=[Math.max(.5,c[0]),c[1],Math.max(.55,c[2]),c[3]];if(it.half===2)c=[Math.min(.45,c[0]),c[1],Math.min(.5,c[2]),c[3]]
 return c
}
async function sheet(i,box){ // box: {w,h,fit}
 const it=items[i],[c,z]=await Promise.all([cropOf(it),ratio(it.l.file,it.fp)]),cw=c[2]-c[0],ch=c[3]-c[1],w1=z.w*cw,h1=z.h*ch
 const k=(box.fit==='width'?box.w/w1:Math.min(box.w/w1,box.h/h1))*box.zoom,W=z.w*k,H=z.h*k,canvas=await shot(it.l.file,it.fp,W)
 return {i,it,W,H,c,w:w1*k,h:h1*k,canvas}
}
function build(s){
 const el=document.createElement('div');el.className='sheet';el.dataset.i=s.i;el.style.cssText=`width:${s.w}px;height:${s.h}px`
 el.innerHTML=`<div class="full" style="width:${s.W}px;height:${s.H}px;left:${-s.c[0]*s.W}px;top:${-s.c[1]*s.H}px"><svg class="ink" viewBox="0 0 1000 ${1000*s.H/s.W}" preserveAspectRatio="none"></svg></div>`
 $('.full',el).prepend(s.canvas);s.el=el;return s
}
const box=()=>{const s=stage(),d=double();return {w:s.clientWidth/(d?2:1),h:s.clientHeight,fit:ls.fit==='width'&&!d?'width':'full',zoom}}
const group=i=>{if(!double())return [i];const sh=local(cur).shift?1:0,a=i-((i+sh)%2);return [a,a+1].filter(x=>x>=0&&x<items.length)}
function label(){
 const it=items[at],g=shown.length&&S.dir!=='c'?shown.map(s=>s.i):[at],off=cur.mode==='single'?(cur.off||0):0
 $('#num').textContent=n(g.length>1?`${g[0]+1}-${g[1]+1}`:at+1)+' / '+n(items.length);const r=$('#range');if(r)r.value=at
 $('#subtitle').textContent=(cur.mode==='single'?'':it.l.title+' · ')+'ص '+n(off?Math.max(it.page-off,0)||'—':it.page)
 const f=$('#folio');f.hidden=ls.folio!=='1';f.textContent=n(off&&it.page>off?it.page-off:at+1)
}
export async function go(i,y=null){
 if(!cur||!items[i])return
 if(S.dir==='c')return continuous(i,y)
 const tick=++job,b=box();conceal();half=null;$('#half')?.remove()
 const old=items[at]
 try{
  const ready=await Promise.all(group(i).map(k=>sheet(k,b)));if(job!==tick||!cur)return
  at=i;shown=ready.map(build);const st=stage(),paper=$('#paper');paper.className=shown.length>1?'pair':'';paper.style.cssText=`width:${shown.reduce((a,s)=>a+s.w,0)}px;height:${Math.max(...shown.map(s=>s.h))}px`
  paper.replaceChildren(...shown.map(s=>s.el));st.scrollLeft=Math.max(0,(paper.offsetWidth-st.clientWidth)/2)
  const s=shown.find(s=>s.i===i);st.scrollTop=y==null?0:Math.max(0,(y-s.c[1])*s.H-st.clientHeight*.3)
  overlay();label();if(y!=null&&wantFlash)flash(s,y)
  if(old&&old.lesson!==items[i].lesson&&!wantFlash&&!talking())tell(items[i].l.title)
  if(found)showFound();remember()
  // جهّز الجارتين
  setTimeout(()=>{if(job!==tick||!cur)return;const g=group(i);for(const k of [g.at(-1)+1,g[0]-1])if(items[k])for(const q of group(k))sheet(q,b).catch(()=>{})},30)
 }catch(e){if(job!==tick||!cur)return;fault(i,e)}
}
function fault(i,e){
 console.warn(e);at=i;shown=[];const p=$('#paper');p.className='';p.style.cssText='';p.innerHTML=`<div class="fault"><h3>تعذّر فتح هذه الصفحة</h3><p>${files.has(items[i].l.file)?'الملف موجود على الجهاز لكن الصفحة لم تُرسم.':'ملف «'+esc(items[i].l.title)+'» لم يصل إلى هذا الجهاز بعد.'}</p>${btn('retry','RefreshCw','إعادة المحاولة','','primary')}${btn('skip','ChevronLeft','الصفحة التالية')}</div>`
 act('retry',async()=>{if(!talking())await sync();go(i)});act('skip',()=>turn(1));label()
}
// التمرير المتصل: مواضع الصفحات كلها محجوزة، وتُرسم القريبة فقط.
let flow=null
async function continuous(i,y=null){
 const tick=++job,st=stage(),paper=$('#paper');conceal();shown=[];flow=null
 const w=st.clientWidth*Math.min(1,zoom)*(zoom>1?zoom:1),b={w:st.clientWidth,h:1e9,fit:'width',zoom},ar=new Map()
 for(const l of cur.lessons){try{const r=await ratio(l.file,1+(l.from||0)),it=items.find(x=>x.lesson===l.id),c=await cropOf(it);ar.set(l.id,r.h*(c[3]-c[1])/(r.w*(c[2]-c[0])))}catch{ar.set(l.id,1.4)}}
 if(job!==tick||!cur)return
 paper.className='col';paper.style.cssText=`width:${w}px`;paper.innerHTML=items.map((it,k)=>`<div class="slot" data-k="${k}" style="height:${w*ar.get(it.lesson)}px"></div>`).join('')
 const slots=[...paper.children],live=new Map();at=i
 const fill=async()=>{const top=st.scrollTop,H=st.clientHeight
  for(const [k,s] of live)if(s&&(slots[k].offsetTop>top+3*H||slots[k].offsetTop+slots[k].offsetHeight<top-2*H)){slots[k].replaceChildren();live.delete(k)}
  let mid=at;for(let k=0;k<slots.length;k++)if(slots[k].offsetTop<=top+H*.3)mid=k;else break
  if(mid!==at){at=mid;label()}
  const want=[];for(let k=Math.max(0,mid-1);k<slots.length&&slots[k].offsetTop<top+2*H;k++)if(!live.has(k))want.push(k)
  for(const k of want){live.set(k,null);sheet(k,b).then(s=>{if(job!==tick||!cur||!live.has(k))return;const s2=build(s),dh=s.h-slots[k].offsetHeight,above=slots[k].offsetTop+slots[k].offsetHeight<=st.scrollTop;slots[k].style.height=s.h+'px';slots[k].replaceChildren(s2.el);if(above&&Math.abs(dh)>1)st.scrollTop+=dh;live.set(k,s2);shown=[...live.values()].filter(Boolean).sort((a,b)=>(a.i!==at)-(b.i!==at));overlay()}).catch(()=>{live.delete(k);if(slots[k])slots[k].innerHTML='<div class="fault">تعذّر فتح الصفحة</div>'})}
  shown=[...live.values()].filter(Boolean).sort((a,b)=>(a.i!==at)-(b.i!==at));remember()
 }
 flow={fill};st.onscroll=()=>{if(flow&&job===tick)requestAnimationFrame(fill)}
 st.scrollLeft=(w-st.clientWidth)/2;st.scrollTop=slots[i].offsetTop+(y==null?0:Math.max(0,y*slots[i].offsetHeight-st.clientHeight*.3));label();await fill()
 if(y!=null&&wantFlash)setTimeout(()=>{const s=shown.find(s=>s.i===i);if(s)flash(s,y)},500)
}
export function turn(step){
 if(placing||!cur)return
 if(S.dir==='c'){stage().scrollBy({top:step*stage().clientHeight*.85,behavior:'smooth'});return}
 if(talking()&&ls.halfturn==='1'&&!double()&&zoom<=1.01){
  if(step>0&&!half&&items[at+1]){halfTurn();return}
  if(step<0&&half){half=null;$('#half')?.remove();return}
 }
 const g=group(at),i=step>0?g.at(-1)+1:g[0]-1
 if(!items[i])return tell(step>0?'نهاية الكتاب':'بداية الكتاب')
 go(double()&&step<0?group(i)[0]:i)
}
// نصف صفحة: أعلى الصفحة التالية يظهر فوق ما فرغت منه، ويبقى نصفك الأسفل مكانه.
async function halfTurn(){
 const tick=job;half=1;try{const s=await sheet(at+1,box());if(job!==tick||!cur||!half)return;const c=document.createElement('canvas');c.width=s.canvas.width;c.height=s.canvas.height;c.getContext('2d').drawImage(s.canvas,0,0);build({...s,canvas:c});const d=document.createElement('div');d.id='half';const e=build({...s,canvas:c}).el;d.append(e);d.style.cssText=`width:${s.w}px;height:${s.h/2}px`;$('#paper').append(d)}catch{half=null;go(at+1)}
}
export function jump(i,y=null){ // انتقال بعيد: يبقى طريق الرجوع بلمسة
 if(!items[i])return tell('رقم الصفحة خارج النطاق');if(i!==at&&!back){back={i:at,y:here()};const r=$('#return');r.hidden=false;r.innerHTML=icon('Undo2',18)+' رجوع إلى صفحة '+n(at+1)}
 return go(i,y)
}
export function jumpTo(p,o={}){const i=find(items,p);if(i<0)return tell('هذا الموضع لم يعد في الكتاب');close();found=o.find||null;wantFlash=!!o.flash;return jump(i,p.y??null).then(()=>wantFlash=false)}
function resize(z){const y=here()??(shown[0]?.c[1]+.3*(shown[0]?.h/shown[0]?.H||1));zoom=Math.max(1,Math.min(4,Math.round(z*100)/100));local(cur,{zoom});go(at,zoom>1?y:null)}
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{if(cur&&!modal.open||cur&&!$('textarea:focus,input:focus'))go(at,here())},220)})

// ——— ما فوق الصفحة: الحواشي والتظليل ———
const path=s=>'M'+s.p.map((v,i)=>i%2?v:(i?'L':'')+v).join(' ')
function overlay(){for(const s of shown)layer(s);if(flow&&found)showFound()}
function layer(s){
 const f=$('.full',s.el);$$('.pin,.hit',f).forEach(e=>e.remove());const k=1000*s.H/s.W
 const r=data.get('ink-'+s.it.lesson+'-'+s.it.page);$('.ink',f).innerHTML=ls.hideink==='1'||!r||r.deleted?'':r.strokes.map(q=>`<path d="${path({p:q.p.map((v,i)=>i%2?v*k:v*1000)})}" stroke="${q.c}" stroke-width="${q.w}" opacity="${q.t==='hl'?(q.o||.35):1}" class="${q.t}"/>`).join('')
 if(hideNotes)return
 for(const a of notes(cur))if(a.lesson===s.it.lesson&&a.page===s.it.page){
  if(s.it.half&&(a.x>=.5?1:2)!==s.it.half)continue
  const pin=document.createElement('button');pin.className='pin';pin.dataset.key=a.key;pin.setAttribute('aria-label','عرض الحاشية');pin.innerHTML=icon(a.fav?'Star':'MessageSquareText',18)
  pin.style.cssText=`left:${a.x*100}%;top:${a.y*100}%;--pen:${ls.onepen==='1'?pens[0]:pens[a.color]||pens[0]};--size:${a.radius||24}px;opacity:${a.opacity||1}`;pin.onclick=()=>bubble(a,pin);f.append(pin)
 }
}
function flash(s,y){const el=document.createElement('div');el.className='flash';el.style.top=y*100+'%';$('.full',s.el).append(el);setTimeout(()=>el.remove(),talking()?9000:4500)}
async function showFound(){for(const s of shown){const m=await marks(s.it.l.file,s.it.fp,found).catch(()=>[]);const f=$('.full',s.el);$$('.hit',f).forEach(e=>e.remove());for(const [x,y,w,h] of m){const d=document.createElement('i');d.className='hit';d.style.cssText=`left:${x*100}%;top:${y*100}%;width:${w*100}%;height:${h*100}%`;f.append(d)}}}
function conceal(){const el=$('#bubble');if(!el)return;el.hidden=true;delete el.dataset.key;el.innerHTML=''}
function bubble(a,pin){
 const el=$('#bubble');if(el.dataset.key===a.key)return conceal();a=data.get(a.key);const ro=talking()
 el.hidden=false;el.dataset.key=a.key;el.style.setProperty('--pen',pens[a.color]||pens[0])
 el.innerHTML=`<div class="line">${ro?'':btn('editNote','Pencil','','تعديل')+btn('move','Move','','نقل الرمز')}${btn('big','Expand','','توسيع')}${ro?'':btn('copy','Copy','','نسخ النص')}<div class="flex"></div>${btn('closeNote','X','','إخفاء')}</div><div class="noteText" style="font-size:${Number(a.size)||21}px;font-weight:${a.bold?700:400};color:${a.ink?'var(--pen)':'inherit'}">${esc(a.text)}${(a.alts||[]).map(t=>`<hr><small>نص آخر كُتب من جهاز ثانٍ:</small><br>${esc(t)}`).join('')}${[a.image,...(a.images||[])].filter(Boolean).map(k=>`<img data-img="${k}" alt="صورة الحاشية">`).join('')}</div>`
 $$('[data-img]',el).forEach(i=>image(i,i.dataset.img))
 el.className=pin&&pin.getBoundingClientRect().top<innerHeight/2?'bottom':'above'
 act('editNote',()=>{conceal();editNote(a)});act('move',()=>place('move',a));act('copy',()=>navigator.clipboard.writeText(`${a.text||''}\n[${cur.title}، ص ${n(a.page)}]`).then(()=>tell('نُسخ النص مع المصدر')).catch(()=>tell('حدّد النص لنسخه يدويًا')));act('big',()=>el.classList.toggle('big'));act('closeNote',conceal);bars(false)
}
export const showNote=a=>{const p=$$('.pin').find(b=>b.dataset.key===a.key);if(p)bubble(a,p)}

function cancelPlace(){placing=null;const p=$('#placing');if(p)p.hidden=true}
function place(kind,record){close();conceal();bars(false);placing={kind,record};const a=$('#placing');a.hidden=false;a.innerHTML=(kind==='pin'?'المس السطر الذي توقفت عنده':'المس موضع الحاشية')+btn('cancel','X','','إلغاء');act('cancel',cancelPlace)}
const base=h=>({book:cur.id,lesson:h.it.lesson,file:h.it.l.file,page:h.it.page,half:h.it.half})
function point(h){
 const {kind,record}=placing;cancelPlace()
 if(kind==='pin'){
  const put=m=>{save({key:'mark-'+cur.id+'-'+m,kind:'mark',mode:m,...base(h),y:h.y,s:m===view?session:pos(cur,m)?.s||session,deleted:false});flash(h.s,h.y);tell('حُفظ موضع التوقف في '+modes[m])}
  if(view!=='preview'){remember(true);return put(view)}
  popup('حفظ موضع التوقف',btn('a','BookOpen','للتحضير','','wide')+btn('b','Mic','للإلقاء','','wide'));for(const [k,m] of [['a','reading'],['b','talk']])act(k,()=>{close();const s=id();save({key:'at-'+cur.id+'-'+m,kind:'position',mode:m,...base(h),y:h.y,s,at:Date.now(),hist:pos(cur,m)?.hist||[]});save({key:'mark-'+cur.id+'-'+m,kind:'mark',mode:m,...base(h),y:h.y,s,deleted:false});flash(h.s,h.y);tell('حُفظ موضع التوقف في '+modes[m])},modal);return
 }
 if(kind==='move'){save({...data.get(record.key),...base(h),x:h.x,y:h.y});return overlay()}
 editNote({key:'note-'+id(),kind:'note',...base(h),x:h.x,y:h.y,color:kind==='fav'?1:0,size:21,fav:kind==='fav'},h)
}
// صورة السطر الذي أُخذت منه الفائدة
async function strip(h){const c=h.s.canvas,H=c.height,W=c.width,y=Math.max(0,h.y-.07)*H,hh=Math.min(H-y,.14*H),o=document.createElement('canvas'),x=h.s.c[0]*W,w=(h.s.c[2]-h.s.c[0])*W;o.width=w;o.height=hh;o.getContext('2d').drawImage(c,x,y,w,hh,0,0,w,hh);return new Promise(r=>o.toBlob(r,'image/jpeg',.85))}
export function editNote(a,h=null){
 const P=prefs(),fresh=!data.get(a.key);let imgs=[a.image,...(a.images||[])].filter(Boolean).map(k=>({k})),color=a.color||0
 popup(fresh?(a.fav?'حفظ فائدة':'إضافة حاشية'):'تعديل الحاشية',`<textarea id="content" rows="5" placeholder="اكتب أو الصق النص هنا…">${esc(a.text)}</textarea>${a.alts?.length?`<div class="alts"><small>نص آخر كُتب من جهاز ثانٍ:</small>${a.alts.map((t,i)=>`<p>${esc(t)}</p>`).join('')}${btn('merge','Plus','ضمّه إلى النص')}${btn('dropalt','Trash2','تجاهله')}</div>`:''}
 ${colorSet(pens,color,P.pens)}<p id="penname">${esc(P.pens[color])}</p>
 <label class="check"><input type="checkbox" id="fav" ${a.fav?'checked':''}> أضفها إلى دفتر الفوائد</label><label id="catl" ${a.fav?'':'hidden'}>تصنيف الفائدة<select id="cat">${P.cats.map((c,i)=>`<option value="${i}" ${i===(a.cat||0)?'selected':''}>${esc(c)}</option>`).join('')}</select></label>
 <div class="line"><label class="fileBtn">${icon('ImagePlus')} صورة<input id="img" type="file" multiple accept="image/png,image/jpeg,image/webp"></label>${h?btn('snap','Copy','صورة الموضع'):''}
 <button type="button" data-a="bold" class="${a.bold?'soft':''}">عريض</button><button type="button" data-a="ink" class="${a.ink?'soft':''}">ملوّن</button></div><div id="attached"></div>
 <details><summary>حجم النص والرمز وشفافيته</summary>${[['size','النص',16,40,a.size||21],['radius','الرمز',16,36,a.radius||24],['opacity','الوضوح',30,100,(a.opacity||1)*100]].map(([k,t,min,max,v])=>`<label class="line">${t}<input type="range" min="${min}" max="${max}" value="${v}" id="${k}"></label>`).join('')}</details>
 <div class="actions">${btn('keep','Check','حفظ','حفظ الحاشية','primary')}${fresh?'':btn('delete','Trash2','','حذف الحاشية','red')}</div>`)
 setupColors(c=>{color=c;$('#penname').textContent=P.pens[c]});$('#fav').onchange=e=>$('#catl').hidden=!e.target.checked
 const draw=()=>{$('#attached').innerHTML=imgs.map((m,i)=>`<span><img data-i="${i}" alt="مرفق">${btn('x'+i,'Trash2','','إزالة الصورة')}</span>`).join('');imgs.forEach((m,i)=>{const el=$(`[data-i="${i}"]`);if(m.k)image(el,m.k);else el.src=m.u;act('x'+i,()=>{imgs.splice(i,1);draw()})})}
 const add=fs=>{for(const f of fs)if(/^image\/(png|jpeg|webp)$/.test(f.type))imgs.push({b:f,u:URL.createObjectURL(f)});draw()};draw()
 $('#img').onchange=e=>add(e.target.files);$('#content').onpaste=e=>{if(e.clipboardData.files.length)add(e.clipboardData.files)}
 act('snap',async()=>add([await strip(h)]));for(const k of ['bold','ink'])act(k,e=>e.currentTarget.classList.toggle('soft'),modal)
 let alts=a.alts;act('merge',()=>{$('#content').value+='\n'+alts.join('\n');alts=[];$('.alts').remove()});act('dropalt',()=>{alts=[];$('.alts').remove()})
 $('#size').oninput=e=>$('#content').style.fontSize=e.target.value+'px'
 act('keep',async()=>{
  const text=$('#content').value.trim();if(!text&&!imgs.length){$('#content').placeholder='أضف نصًا أو صورة أولًا';return $('#content').focus()}
  const form={size:+$('#size').value,radius:+$('#radius').value,opacity:+$('#opacity').value/100,bold:!!$('[data-a=bold].soft'),ink:!!$('[data-a=ink].soft'),fav:$('#fav').checked,cat:+$('#cat').value}
  for(const m of imgs)if(!m.k){m.k=id();await putFile(m.k,m.b)}
  await save({...a,...form,text,color,alts:alts?.length?alts:undefined,image:imgs[0]?.k||null,images:imgs.slice(1).map(m=>m.k),created:a.created||Date.now()})
  close();if(cur){hideNotes=false;overlay();bars(false)}else dispatchEvent(new Event('newdata'));tell(form.fav?'حُفظت الفائدة':'حُفظت الحاشية')
 },modal)
 act('delete',()=>ask('حذف الحاشية','يمكنك استعادتها من المحذوفات.',()=>{save({...data.get(a.key),deleted:true,at:Date.now()});cur?overlay():dispatchEvent(new Event('newdata'))}),modal)
}

// ——— اللمس ———
function hit(x,y){for(const s of shown){const r=s.el.getBoundingClientRect();if(x>=r.left&&x<=r.right&&y>=r.top&&y<=r.bottom){const f=$('.full',s.el).getBoundingClientRect();return {s,it:s.it,x:(x-f.left)/f.width,y:(y-f.top)/f.height}}}return null}
let lastTurn=0
function gestures(){
 const st=stage();let press,down=null,held=false,pts=new Map(),dist=0,z0=1,multi=false,lastTap=0,stroke=null
 const gap=()=>{const [a,b]=[...pts.values()];return Math.hypot(a.x-b.x,a.y-b.y)},flowing=()=>S.dir==='c'
 const pinch=()=>!talking()||ls.talkzoom==='1'
 st.oncontextmenu=e=>e.preventDefault()
 st.onpointerdown=e=>{
  if(e.target.closest('button'))return
  if(tool&&(!flowing()||e.pointerType!=='touch'||pts.size===0)){const h=hit(e.clientX,e.clientY);if(!h||pts.size)return;st.setPointerCapture(e.pointerId);pts.set(e.pointerId,{x:e.clientX,y:e.clientY});stroke=penStart(h);return}
  if(!flowing())st.setPointerCapture(e.pointerId)
  clearTimeout(press);pts.set(e.pointerId,{x:e.clientX,y:e.clientY})
  if(pts.size>1){multi=true;down=null;if(pts.size===2&&pinch()&&!flowing()){dist=gap();z0=zoom}return}
  multi=false;held=false;down={x:e.clientX,y:e.clientY,t:Date.now(),l:st.scrollLeft,s:st.scrollTop}
  if(!placing&&!talking()&&hit(e.clientX,e.clientY))press=setTimeout(()=>{held=true;conceal();const h=hit(down?.x??e.clientX,down?.y??e.clientY);if(h)lineMenu(h)},530)
 }
 st.onpointermove=e=>{
  if(!pts.has(e.pointerId))return;pts.set(e.pointerId,{x:e.clientX,y:e.clientY})
  if(stroke)return penMove(stroke,e)
  if(dist&&pts.size===2){zoom=Math.max(1,Math.min(4,z0*gap()/dist));$('#paper').style.transform='scale('+zoom/z0+')';return}
  if(!down)return;const dx=e.clientX-down.x,dy=e.clientY-down.y;if(Math.hypot(dx,dy)>8)clearTimeout(press)
  if(!flowing()&&!held){st.scrollLeft=down.l-dx;st.scrollTop=down.s-dy}
 }
 const cancel=e=>{clearTimeout(press);pts.delete(e.pointerId);if(!pts.size){down=null;multi=false}if(dist){dist=0;$('#paper').style.transform='';zoom=z0}stroke=null}
 st.onpointercancel=cancel
 st.onpointerup=e=>{
  clearTimeout(press);if(!pts.delete(e.pointerId))return
  if(stroke){penEnd(stroke);stroke=null;return}
  if(dist){dist=0;const z=zoom;zoom=z0;$('#paper').style.transform='';resize(z);return}
  if(multi){if(!pts.size)multi=false;return}
  const d=down;down=null;if(!d||held)return
  const dx=e.clientX-d.x,dy=e.clientY-d.y,far=Math.hypot(dx,dy),now=Date.now()
  if(far<12){
   if(!$('#bubble').hidden)return conceal()
   if(placing){const h=hit(d.x,d.y);if(h)point(h);return}
   if(talking()&&now-d.t>450)return // راحة اليد على الشاشة ليست لمسة
   const twice=now-lastTap<300;lastTap=now
   if(twice&&!talking()&&!flowing()){lastTap=0;bars(false);return resize(zoom>1.01?1:1.7)}
   const f=S.dir==='y'?d.y/innerHeight:d.x/innerWidth,side=talking()?.15:.24
   if(S.tap&&!flowing()&&(f<side||f>1-side)){if(now-lastTurn<350)return;lastTurn=now;lastTap=0;const fwd=S.dir==='y'?f>.5:f<.5;return turn((fwd?1:-1)*(ls.invert==='1'?-1:1))}
   return bars(bare())
  }
  if(placing||flowing()||now-lastTurn<250)return
  const wide=$('#paper').offsetWidth>st.clientWidth+4,tall=$('#paper').offsetHeight>st.clientHeight+4,inv=ls.invert==='1'?-1:1
  if(S.dir==='x'&&!wide&&Math.abs(dx)>S.sens&&Math.abs(dx)>1.25*Math.abs(dy)){lastTurn=now;turn((dx>0?1:-1)*inv)}
  if(S.dir==='y'&&Math.abs(dy)>S.sens&&Math.abs(dy)>1.25*Math.abs(dx)&&(!tall||(dy<0?d.s+st.clientHeight>=st.scrollHeight-3:d.s<3))){lastTurn=now;turn((dy<0?1:-1)*inv)}
  if(tall||wide)remember()
 }
 st.onwheel=e=>{if(flowing()||e.ctrlKey)return;const tall=$('#paper').offsetHeight>st.clientHeight+4;if(tall){const a=st.scrollTop;st.scrollTop+=e.deltaY;if(st.scrollTop!==a)return remember()}const now=Date.now();if(Math.abs(e.deltaY)>15&&now-lastTurn>380){lastTurn=now;turn(e.deltaY>0?1:-1)}}
}
document.addEventListener('gesturestart',e=>cur&&e.preventDefault());document.addEventListener('touchmove',e=>{if(cur&&e.touches.length>1&&e.cancelable)e.preventDefault()},{passive:false})
function lineMenu(h){
 popup('عند هذا السطر',btn('a','MessageSquareText','إضافة حاشية','','wide')+btn('b','Star','حفظ فائدة','','wide')+btn('c','BookmarkPlus','توقفت هنا','','wide')+btn('d','ListTree','إضافة عنوان إلى الفهرس','','wide')+btn('e','Copy','نسخ نص الصفحة','','wide'))
 for(const [k,m] of [['a','note'],['b','fav'],['c','pin']])act(k,()=>{close();placing={kind:m};point(h)},modal)
 act('d',()=>{popup('عنوان في الفهرس',`<label>العنوان<input id="hd" maxlength="90"></label><label class="check"><input type="checkbox" id="sub"> عنوان فرعي</label><div class="actions">${btn('keep','Check','إضافة','','primary')}</div>`);act('keep',()=>{const t=$('#hd').value.trim();if(!t)return;const b=structuredClone(getBook(cur.id)),l=b.lessons.find(l=>l.id===h.it.lesson);(l.heads??=[]).push({t,page:h.it.page,sub:$('#sub').checked});l.heads.sort((a,b)=>a.page-b.page);l.rev=Date.now();save(b);refresh();close();tell('أُضيف إلى الفهرس')},modal)},modal)
 act('e',async()=>{const t=(await texts(h.it.l.file).catch(()=>[]))[h.it.fp-1]?.trim();close();if(!t)return tell('هذه الصفحة صورة، لا نص فيها يُنسخ');navigator.clipboard.writeText(`${t.normalize('NFKC')}\n[${cur.title}، ص ${n(h.it.page)}]`).then(()=>tell('نُسخ نص الصفحة مع المصدر'),()=>tell('لم يسمح الجهاز بالنسخ'))},modal)
}
// تعديلات وصلت من جهاز آخر: تُحدَّث الطبقات، ولا تتحرك الصفحة من تحت القارئ.
export function refresh(){if(!cur||talking())return;const b=getBook(cur.id);if(!b||!b.lessons.length)return;const it=items[at];cur=b;items=flat(b);const i=find(items,it);if(i>=0)at=i;const r=$('#range');if(r)r.max=items.length-1;label();overlay()}

// ——— القلم والتظليل ———
const inkColors=['#f2c230','#7fc97f','#7db7e8','#f08a8a','#1b1b1b','#b02a37','#1f5fa8']
function inkMode(){
 conceal();bars(false);tool={t:ls.inkt||'hl',c:ls.inkc||inkColors[0]};const el=$('#inkbar');el.hidden=false
 const draw=()=>{el.innerHTML=[['hl','Highlighter','تظليل'],['pen','PenLine','قلم'],['rub','Trash2','ممحاة']].map(([k,i,t])=>btn('t-'+k,i,'',t,tool.t===k?'soft':'')).join('')+`<span class="colors">${inkColors.map(c=>`<button style="--h:${c}" data-ink="${c}" class="${c===tool.c?'selected':''}" aria-label="لون"></button>`).join('')}</span>`+btn('undo','Undo2','','تراجع')+btn('redo','RotateCcw','','إعادة')+btn('inkeye',ls.hideink==='1'?'EyeOff':'Eye','','إظهار أو إخفاء')+btn('inkend','Check','تم','','primary')
  for(const k of ['hl','pen','rub'])act('t-'+k,()=>{tool.t=k;if(k!=='rub')ls.inkt=k;draw()});each('[data-ink]',b=>{tool.c=ls.inkc=b.dataset.ink;draw()},el)
  act('undo',()=>step(undo,redo));act('redo',()=>step(redo,undo));act('inkeye',()=>{ls.hideink=ls.hideink==='1'?'0':'1';overlay();draw()});act('inkend',()=>{tool=null;el.hidden=true})}
 ls.hideink='0';overlay();draw()
}
const inkRec=it=>({key:'ink-'+it.lesson+'-'+it.page,kind:'ink',lesson:it.lesson,page:it.page,book:cur.id,strokes:[],gone:[],...data.get('ink-'+it.lesson+'-'+it.page)})
function change(it,add,del){const r=inkRec(it),ids=new Set(del.map(s=>s.id));save({...r,strokes:[...r.strokes.filter(s=>!ids.has(s.id)),...add],gone:[...(r.gone||[]),...ids]});overlay()}
function step(a,b){const q=a.pop();if(!q)return;const add=q.del.map(s=>({...s,id:id()}));change(q.it,add,q.add);b.push({it:q.it,add,del:q.add})}
function commit(it,add,del){if(!add.length&&!del.length)return;change(it,add,del);undo.push({it,add,del});redo=[]}
function penStart(h){return {h,p:[h.x,h.y],del:[],r:$('.full',h.s.el).getBoundingClientRect()}}
function penMove(q,e){
 const x=(e.clientX-q.r.left)/q.r.width,y=(e.clientY-q.r.top)/q.r.height,k=q.h.s.H/q.h.s.W
 if(tool.t==='rub'){for(const s of inkRec(q.h.it).strokes){if(q.del.includes(s))continue;for(let i=0;i+3<s.p.length||i===0;i+=2){const ax=s.p[i],ay=s.p[i+1]*k,bx=s.p[i+2]??ax,by=(s.p[i+3]??s.p[i+1])*k,L=(bx-ax)**2+(by-ay)**2,t=L?Math.max(0,Math.min(1,((x-ax)*(bx-ax)+(y*k-ay)*(by-ay))/L)):0;if(Math.hypot(ax+t*(bx-ax)-x,ay+t*(by-ay)-y*k)<(s.t==='hl'?.016:.01)){q.del.push(s);break}}}return}
 q.p.push(+x.toFixed(4),+y.toFixed(4));if(!q.el){q.el=document.createElementNS('http://www.w3.org/2000/svg','path');q.el.setAttribute('stroke',tool.c);q.el.setAttribute('class',tool.t);q.el.setAttribute('opacity',tool.t==='hl'?.35:1);q.el.setAttribute('stroke-width',tool.t==='hl'?24:3);$('.ink',q.h.s.el).append(q.el)}
 q.el.setAttribute('d',path({p:q.p.map((v,i)=>i%2?v*1000*k:v*1000)}))
}
function penEnd(q){
 if(tool?.t==='rub')return commit(q.h.it,[],q.del);if(q.p.length<6){q.el?.remove();return}
 let p=q.p;if(tool.t==='hl'){const ys=p.filter((_,i)=>i%2),xs=p.filter((_,i)=>!(i%2)),y=ys.reduce((a,b)=>a+b)/ys.length;if(Math.max(...ys)-Math.min(...ys)<.02)p=[Math.min(...xs),y,Math.max(...xs),y]}
 commit(q.h.it,[{id:id(),t:tool.t,c:tool.c,w:tool.t==='hl'?24:3,p}],[])
}

// ——— البحث داخل الكتاب ———
export function searchBook(b=cur,q=''){
 popup('البحث في '+b.title,`<input id="q" type="search" placeholder="كلمة أو عبارة" value="${esc(q)}"><p id="qs">يتجاهل التشكيل واختلاف الهمزات.</p><div id="rows"></div>`)
 let tk=0,tm;const run=async()=>{const w=clean($('#q').value),t=++tk;if(w.length<2){$('#rows').innerHTML='';return}
  let rows=[],empty=0;for(const l of b.lessons){if(!files.has(l.file))continue;$('#qs').textContent='جارٍ البحث في '+l.title+'…';let T;try{T=await texts(l.file,(i,m)=>{if(t===tk&&$('#qs'))$('#qs').textContent=`تجهيز نص ${l.title}: ${n(i)} من ${n(m)}`})}catch{continue}if(t!==tk||!$('#q'))return
   T=T.slice(l.from||0,(l.from||0)+l.pages);if(!T.some(x=>x.trim()))empty++;T.forEach((x,i)=>{const c=clean(x);let k=loose(x).indexOf(loose(w));if(k>=0)rows.push({l,page:i+1,s:c.slice(Math.max(0,k-35),k)+'‹'+c.slice(k,k+w.length)+'›'+c.slice(k+w.length,k+w.length+45)})})}
  $('#qs').textContent=(rows.length?'وُجدت في '+countPages(rows.length):'لا نتائج')+(empty?'. وفي الكتاب ملفات مصوّرة لا يمكن البحث في نصها':'')
  $('#rows').innerHTML=rows.slice(0,200).map((r,i)=>`<button class="entry" data-r="${i}"><b>${esc(r.l.title)} · ص ${n(r.page)}</b><span>…${esc(r.s).replace('‹','<mark>').replace('›','</mark>')}…</span></button>`).join('')
  each('[data-r]',el=>{const r=rows[+el.dataset.r],p={lesson:r.l.id,page:r.page};if(cur)jumpTo(p,{find:w});else read(r.l.book?getBook(r.l.book):b,'preview',p,{find:w})},modal)}
 $('#q').oninput=()=>{clearTimeout(tm);tm=setTimeout(run,350)};$('#q').focus();if(q)run()
}

// ——— خيارات القراءة ———
const sw=(name,opts,v)=>`<div class="switch">${opts.map(([k,t])=>`<button type="button" data-${name}="${k}" class="${k===v?'active':''}">${t}</button>`).join('')}</div>`
const onsw=(name,cb)=>each(`[data-${name}]`,el=>{$$(`[data-${name}]`).forEach(e=>e.classList.toggle('active',e===el));cb(el.dataset[name])},modal)
function options(){
 const L=local(cur),wide=innerWidth>900
 popup('خيارات القراءة',`<label>تقليب الصفحات</label>${sw('turn',[['x','يمين ويسار'],['y','أعلى وأسفل'],['c','متصل']],S.dir)}
 <label>لون الصفحة</label>${sw('theme',[['light','أبيض'],['sepia','ورقي'],['dark','ليلي']],ls.theme||'light')}
 <label>حجم الصفحة</label>${sw('fit',[['full','الصفحة كاملة'],['width','بعرض الشاشة']],ls.fit==='width'?'width':'full')}
 <label>الهوامش البيضاء</label>${sw('crop',[['','كما هي'],['auto','قص تلقائي'],['manual','يدوي']],L.crop||'')}<div id="manual" ${L.crop==='manual'?'':'hidden'}></div>
 ${wide?`<label class="check"><input type="checkbox" id="double" ${ls.double==='1'?'checked':''}> صفحتان متقابلتان عند العرض الأفقي</label><label class="check"><input type="checkbox" id="shift" ${L.shift?'checked':''}> إزاحة الصفحتين بصفحة واحدة</label>`:''}
 <label class="check"><input type="checkbox" id="tapc" ${ls.tap!=='0'?'checked':''}> التقليب بلمس طرفي الشاشة</label>
 <label class="check"><input type="checkbox" id="folioc" ${ls.folio==='1'?'checked':''}> إظهار رقم الصفحة دائمًا</label>
 <label class="check"><input type="checkbox" id="hidec" ${hideNotes?'checked':''}> إخفاء رموز الحواشي</label>
 <label class="check"><input type="checkbox" id="invert" ${ls.invert==='1'?'checked':''}> عكس اتجاه التقليب</label>
 <label class="line">مسافة السحب<input type="range" id="sens" min="30" max="140" value="${S.sens}"></label>
 ${btn('marks','Bookmark','علامات التوقف والمواضع السابقة','','wide')}`)
 onsw('turn',v=>{ls.turn=v;stage().className=v==='c'?'flow':'';stage().onscroll=null;flow=null;go(at)});onsw('theme',v=>{ls.theme=v;document.body.className=document.body.className.replace(/t-\w+/,'t-'+v)})
 onsw('fit',v=>{ls.fit=v;zoom=1;local(cur,{zoom:1});go(at)});onsw('crop',v=>{local(cur,{crop:v});$('#manual').hidden=v!=='manual';manual();go(at)})
 const manual=()=>{const el=$('#manual');if(el.hidden)return;let side=items[at].fp%2?'odd':'even';const draw=()=>{const m=local(cur)[side]||[0,0,0,0];el.innerHTML=sw('side',[['odd','الصفحات الفردية'],['even','الزوجية']],side)+['أعلى','يمين','أسفل','يسار'].map((t,i)=>`<label class="line">${t}<input type="range" min="0" max="30" value="${m[i]*100}" data-m="${i}"></label>`).join('')+btn('both','Copy','طبّقه على الفردية والزوجية')+btn('orig','RotateCcw','الهوامش الأصلية')
   onsw('side',v=>{side=v;draw()});$$('[data-m]').forEach(x=>x.onchange=()=>{local(cur,{[side]:$$('[data-m]').map(q=>+q.value/100)});go(at)});act('both',()=>{const m=$$('[data-m]').map(q=>+q.value/100);local(cur,{odd:m,even:m});go(at)});act('orig',()=>{local(cur,{odd:null,even:null});draw();go(at)})};draw()};manual()
 const chk=(i,f)=>{const e=$('#'+i);if(e)e.onchange=()=>f(e.checked)}
 chk('double',v=>{ls.double=v?'1':'0';go(at)});chk('shift',v=>{local(cur,{shift:v});go(at)});chk('tapc',v=>ls.tap=v?'1':'0');chk('folioc',v=>{ls.folio=v?'1':'0';label()});chk('hidec',v=>{hideNotes=v;overlay()});chk('invert',v=>ls.invert=v?'1':'0');$('#sens').onchange=e=>ls.sens=e.target.value
 act('marks',()=>{popup('علامات التوقف','<div id="results"></div>');markList(cur)},modal)
}

// ——— أدوات الإلقاء ———
function talkMenu(){
 popup('الإلقاء',`<label>الانتقال إلى صفحة (١ – ${n(items.length)})</label><div class="line"><input id="goto" inputmode="numeric">${btn('jump',null,'انتقال','','primary')}</div><h3>الفهرس</h3>${cur.lessons.map((l,i)=>`<button class="wide" data-l="${i}">${esc(l.title)}</button>`).join('')}
 <h3>الحماية</h3><label class="check"><input type="checkbox" id="tt" ${ls.talktap==='1'?'checked':''}> التقليب بلمسة على طرف الشاشة (وإلا فبالسحب فقط)</label><label class="check"><input type="checkbox" id="hh" ${ls.halfturn==='1'?'checked':''}> التقليب بنصف صفحة</label><p>في الإلقاء لا تُضاف الحواشي ولا تُعدَّل، ولا تعمل المزامنة ولا التحديث، ولا خروج إلا بضغط مطوّل.</p>`)
 act('jump',()=>{const i=+unN($('#goto').value)-1;if(!items[i])return tell('رقم الصفحة خارج النطاق');close();jump(i)},modal);each('[data-l]',el=>{close();jump(items.findIndex(x=>x.lesson===cur.lessons[+el.dataset.l].id))},modal)
 $('#tt').onchange=e=>ls.talktap=e.target.checked?'1':'0';$('#hh').onchange=e=>ls.halfturn=e.target.checked?'1':'0'
}
function guide(){
 const g=$('#guide');g.hidden=!(talking()&&ls.guide==='1');if(g.hidden)return
 const y=+(ls.guidey||.35);g.style.top=y*100+'%';g.style.height=(ls.guideh||46)+'px';g.style.setProperty('--g',ls.guidec||'#f2c230')
 const i=$('i',g);i.onpointerdown=e=>{i.setPointerCapture(e.pointerId);i.onpointermove=m=>{const v=Math.max(.02,Math.min(.95,m.clientY/innerHeight));g.style.top=v*100+'%';ls.guidey=v}};i.onpointerup=i.onpointercancel=()=>i.onpointermove=null
}
let clock
function timer(){
 clearInterval(clock);const el=$('#timer');el.hidden=!(talking()&&ls.timer!=='0'&&ls.timer);if(el.hidden)return
 const goal=+ls.timer,tick=()=>{if(!talk)return clearInterval(clock);const m=(Date.now()-talk.t)/60000;el.textContent=n(Math.floor(m))+(goal>1?' / '+n(goal):'')+' د';el.className=goal>1?m>=goal?'over':m>=goal-Math.min(5,goal*.2)?'near':'':''};tick();clock=setInterval(tick,5000)
}
function timerMenu(){
 popup('مؤقت الإلقاء',`<p>صامت، ويتغير لونه عند اقتراب النهاية.</p>${sw('goal',[['0','إخفاء'],['1','الوقت المنقضي'],['15','١٥ د'],['20','٢٠ د'],['30','٣٠ د'],['45','٤٥ د']],ls.timer||'0')}<label>مدة أخرى بالدقائق<input id="g" inputmode="numeric"></label>${btn('zero','RotateCcw','ابدأ العدّ من الآن','','wide')}
 <h3>مؤشر السطر</h3><label class="line">السماكة<input type="range" id="gh" min="4" max="110" value="${ls.guideh||46}"></label>${sw('gc',[['#f2c230','أصفر'],['#7fc97f','أخضر'],['#7db7e8','أزرق'],['#888888','رمادي']],ls.guidec||'#f2c230')}`)
 onsw('goal',v=>{ls.timer=v;timer()});$('#g').onchange=e=>{const v=+unN(e.target.value);if(v>1){ls.timer=v;timer()}};act('zero',()=>{talk.t=Date.now();ls.talk=JSON.stringify(talk);timer();tell('بدأ العدّ من جديد')},modal);$('#gh').oninput=e=>{ls.guideh=e.target.value;guide()};onsw('gc',v=>{ls.guidec=v;guide()})
}

document.addEventListener('keydown',e=>{ // لوحة المفاتيح وأجهزة التقليب بالبلوتوث
 if(!cur||modal.open||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return
 if(e.key==='Escape'){cancelPlace();conceal();bars(true)}
 const f=['ArrowLeft','ArrowDown','PageDown',' ','Enter'].includes(e.key),b=['ArrowRight','ArrowUp','PageUp','Backspace'].includes(e.key)
 if((f||b)&&!(e.target.tagName==='BUTTON'&&(e.key===' '||e.key==='Enter'))){e.preventDefault();if(e.repeat)return;turn(f?1:-1)}
})
export const state=()=>({view,at,total:items.length,zoom,it:items[at]})
