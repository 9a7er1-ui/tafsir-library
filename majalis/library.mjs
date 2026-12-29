// المكتبة وإدارتها، والحواشي والفوائد، والمجالس، والإعدادات.
import {data,save,id,file,files,putFile,dropFile,sha,sync,state as syncState,progress,problems,refs,merge} from './db.mjs'
import {remote,normal} from './cloud.mjs'
import * as U from './ui.mjs'
import {openBlob,doc,shot,forget} from './render.mjs'
import {read,cur,refresh,jump,jumpTo,editNote,showNote,searchBook,testAwake,state as rs} from './reader.mjs'
const {$,$$,ls,esc,n,unN,icon,btn,act,each,main,modal,popup,close,ask,tell,work,clean,countPages,countLessons,colors,labels,pens,prefs,setPrefs,colorSet,setupColors,selected,statusNames,statusOrder,statusColor,modes,all,books,getBook,flat,pos,find,latest,notes,missing,initMode,date,when,mins,local,image,download,script}=U
let tab='Library',query='',shelf=ls.shelf||''
const stamp=()=>`<svg class="stamp" viewBox="-40 -40 80 80" fill="none" stroke="currentColor" stroke-width=".95">${Array.from({length:8},(_,j)=>`<g transform="rotate(${j*45})"><path d="M0 -5Q-14 -18 0 -32Q14 -18 0 -5ZM0 -12L-3 -18L0 -25L3 -18Z"/><path d="M0 -31L-2 -35L0 -39L2 -35Z" fill="currentColor"/><circle cy="-10" r="1.5"/></g>`).join('')}<circle r="6"/><circle r="3" fill="currentColor"/></svg>`
const cover=b=>b.cover?`<div class="cover pic" style="--h:${colors[b.color]}"><img data-cover="${b.cover}" alt=""></div>`:`<div class="cover c${b.color}" style="--h:${colors[b.color]}"><div class="frame">${[0,1,2,3].map(()=>'<i class="corner">'+stamp()+'</i>').join('')}<div class="deco">${stamp()}</div><strong class="${b.title.length>18?'small':''}">${esc(b.title)}</strong><div class="orn">◆</div></div></div>`
const syncText={local:'محفوظ على هذا الجهاز',ok:'تمت المزامنة',offline:'دون اتصال',pending:'بانتظار المزامنة',running:'جارٍ المزامنة',partial:'ملفات لم تكتمل',error:'تعذّرت المزامنة'}
const syncIcon={local:'HardDriveDownload',ok:'CloudCheck',offline:'CloudOff',pending:'CloudUpload',running:'RefreshCw',partial:'CloudAlert',error:'CloudAlert'}
function syncLabel(){const x=$('.tools [data-a="cloud"]');if(x)x.innerHTML=icon(syncIcon[syncState])+'<span>'+syncText[syncState]+(syncState==='running'&&progress?' '+n(progress):'')+'</span>'}
addEventListener('syncstate',syncLabel)
let stale=false;const renew=()=>{stale=false;if(cur)refresh();else home()}
addEventListener('newdata',()=>{if(modal.open||$('input:focus'))stale=true;else renew()})
modal.addEventListener('close',()=>setTimeout(()=>{if(stale&&!modal.open)renew()}))
document.addEventListener('focusout',()=>setTimeout(()=>{if(stale&&!modal.open&&!$('input:focus'))renew()},50))

const percent=b=>{const it=flat(b);let m=0;for(const v of ['reading','talk']){const i=find(it,pos(b,v));if(i>m)m=i}return it.length?Math.round((m+1)/it.length*100):0}
const used=b=>Math.max(0,...['reading','talk'].map(v=>pos(b,v)?.at||pos(b,v)?.rev||0))
export function home(){
 if(cur)return
 document.body.className=ls.theme==='dark'?'dark':'';scrollTo(0,0)
 const p=latest(),b=getBook(p?.book)||books().find(b=>b.lessons.length&&!b.archived)
 const nav=[['Library','مكتبتي','LibraryBig'],['Talks','مجالسي','Mic'],['Notes','الحواشي والفوائد','NotebookPen'],['Marks','علامات التوقف','Bookmark']]
 main.innerHTML=`<div class="top"><div class="wrap line"><div class="brand"><img src="favicon.svg" alt="">مجالس</div><nav>${nav.map(([k,t,i])=>btn(k,i,t,t,k===tab?'active':'')).join('')}</nav><div class="tools">${btn('cloud','Cloud','','المزامنة')}${btn('settings','Settings','','الإعدادات')}</div></div></div><section class="wrap library"></section>`
 for(const [k] of nav)act(k,()=>{tab=k;query='';home()});act('settings',settings);act('cloud',cloud);syncLabel()
 const sec=$('.library')
 if(tab!=='Library'){sec.innerHTML=`<div class="row"><h1>${nav.find(x=>x[0]===tab)[1]}</h1></div><div id="results"></div>`;({Notes:noteList,Marks:markList,Talks:talkList})[tab]();return}
 const items=b&&flat(b),t=b?items[Math.max(0,find(items,p?.book===b.id?p:null))]:null,last=+(ls.backup||0),old=books().length&&Date.now()-last>14*864e5&&!remote.on()
 sec.innerHTML=`${ls.update==='1'?`<div class="strip">${icon('Info')}<span>نسخة أحدث من التطبيق جاهزة.</span>${btn('update',null,'حدّث الآن','','soft')}</div>`:''}${old?`<div class="strip">${icon('TriangleAlert')}<span>${last?'مضى أكثر من أسبوعين على آخر نسخة احتياطية.':'لا توجد نسخة احتياطية لمكتبتك بعد.'}</span>${btn('backup',null,'احفظها الآن','','soft')}</div>`:''}
 ${b?`<section class="hero"><div class="art"></div><div class="heroCopy"><div class="eyebrow">${icon('BookOpen',20)} ${p?'متابعة '+(p.mode==='talk'?'الإلقاء':'القراءة'):'ابدأ القراءة'}</div><h1>${esc(b.title)}</h1><div class="sub">${b.mode==='single'?'':esc(t.l.title)+' <span>•</span> '}الصفحة ${n(t.page)} من ${n(t.l.pages)}</div><div class="ctas">${btn('resume','BookOpenText',p?'متابعة':'بدء القراءة','','cream')}${btn('talknow','Mic','الإلقاء','','ghost')}${btn('list','List','الفهرس','','ghost')}</div></div></section>`:''}
 <div class="row toolbar"><h1>مكتبتي</h1><span class="counter">${n(books().filter(b=>!b.archived).length)}</span><div class="flex"></div>${btn('search','Search','','بحث')}${btn('sort','ListFilter','','الترتيب')}${btn('view',ls.list==='1'?'LayoutGrid':'List','','تغيير العرض')}${btn('new','Plus','إضافة كتاب','إضافة كتاب','primary')}</div>
 <input id="filter" type="search" placeholder="ابحث في الكتب والدروس، أو في نصوصها" value="${esc(query)}" ${query?'':'hidden'}><div id="shelves"></div><div id="grid"></div>`
 act('resume',()=>read(b,p?.book===b.id&&initMode()!=='preview'?p.mode:initMode()));act('talknow',()=>startTalk(b));act('list',()=>toc(b));act('new',()=>bookForm());act('view',()=>{ls.list=ls.list==='1'?'0':'1';home()});act('sort',sortMenu);act('backup',cloud);act('update',()=>dispatchEvent(new Event('applyupdate')))
 const inp=$('#filter');act('search',()=>{inp.hidden=!inp.hidden;if(inp.hidden){query='';inp.value='';grid()}else inp.focus()});inp.oninput=()=>{query=inp.value;grid()}
 const sh=prefs().shelves.filter(s=>books().some(b=>b.shelf===s)),arch=books().some(b=>b.archived);if(shelf&&shelf!=='*'&&!sh.includes(shelf)||shelf==='*'&&!arch)shelf=''
 if(sh.length||arch){$('#shelves').innerHTML=[['','الكل'],...sh.map(s=>[s,s]),...(arch?[['*','الأرشيف']]:[])].map(([k,t])=>`<button data-sh="${esc(k)}" class="${k===shelf?'on':''}">${esc(t)}</button>`).join('');each('[data-sh]',el=>{shelf=ls.shelf=el.dataset.sh;home()})}
 grid()
}
const sorters={manual:(a,b)=>(a.order??1e9)-(b.order??1e9)||b.created-a.created,name:(a,b)=>a.title.localeCompare(b.title,'ar',{numeric:true}),used:(a,b)=>used(b)-used(a),added:(a,b)=>b.created-a.created}
const sorted=l=>l.sort((a,b)=>(b.pinned?1:0)-(a.pinned?1:0)||sorters[ls.sort||'added'](a,b))
function sortMenu(){popup('ترتيب الكتب',[['added','تاريخ الإضافة'],['used','آخر استخدام'],['name','الاسم'],['manual','ترتيبي الخاص']].map(([k,t])=>btn('s-'+k,(ls.sort||'added')===k?'Check':'Dot',t,'','wide')).join('')+btn('arrange','GripVertical','اضبط ترتيبي الخاص','','wide')+`<label class="check"><input type="checkbox" id="pc" ${ls.percent!=='0'?'checked':''}> إظهار نسبة الإنجاز</label>`)
 for(const k in sorters)act('s-'+k,()=>{ls.sort=k;close();home()});$('#pc').onchange=e=>{ls.percent=e.target.checked?'1':'0';grid()}
 act('arrange',()=>arrange('ترتيب الكتب',books().sort(sorters.manual).map(b=>[b.id,b.title]),async ids=>{for(const [i,k] of ids.entries()){const b=getBook(k);if(b.order!==i)await save({...b,order:i})}ls.sort='manual';home()}))}
// قائمة تُرتَّب بالسحب أو بالأسهم
function arrange(title,rows,done){
 popup(title,`<div id="arr">${rows.map(([k,t])=>`<div class="arr" data-k="${k}"><i class="grip">${icon('GripVertical')}</i><span>${esc(t)}</span>${btn('up','ChevronUp','','تقديم')}${btn('dn','ChevronDown','','تأخير')}</div>`).join('')}</div><div class="actions">${btn('keep','Check','حفظ الترتيب','','primary')}</div>`)
 const box=$('#arr');for(const r of $$('.arr')){act('up',()=>r.previousElementSibling?.before(r),r);act('dn',()=>r.nextElementSibling?.after(r),r);const g=$('.grip',r);g.onpointerdown=e=>{e.preventDefault();g.setPointerCapture(e.pointerId);r.classList.add('drag');g.onpointermove=m=>{const o=[...box.children].find(x=>{const q=x.getBoundingClientRect();return x!==r&&m.clientY>q.top&&m.clientY<q.bottom});if(o){const q=o.getBoundingClientRect();m.clientY<q.top+q.height/2?o.before(r):o.after(r)}}};g.onpointerup=g.onpointercancel=()=>{r.classList.remove('drag');g.onpointermove=null}}
 act('keep',()=>{const ids=$$('.arr').map(r=>r.dataset.k);close();done(ids)},modal)
}
function grid(){
 const q=clean(query),g=$('#grid'),list=sorted(books().filter(b=>q?[b.title,b.author,...b.lessons.map(l=>l.title)].some(t=>clean(t).includes(q)):shelf==='*'?b.archived:!b.archived&&(!shelf||b.shelf===shelf)))
 g.className=ls.list==='1'?'list':''
 g.innerHTML=list.map(b=>`<article><button data-book="${b.id}" aria-label="فتح ${esc(b.title)}">${cover(b)}</button><div class="bmeta"><button data-toc="${b.id}"><b>${b.pinned?icon('MapPin',15):''}${esc(b.title)}</b><span>${b.mode==='single'&&b.lessons[0]?countPages(b.lessons[0].pages):b.lessons.length?countLessons(b.lessons.length):'لا دروس بعد'}${ls.percent!=='0'&&used(b)?' · '+n(percent(b))+'٪':''}${missing(b).length?' · <em>ناقص</em>':''}</span></button>${btn('more-'+b.id,'Ellipsis','','تفاصيل '+b.title)}</div></article>`).join('')||`<div class="empty">${icon('Library',40)}<h2>${q?'لم نجد كتابًا بهذا الاسم':'أضف أول كتاب إلى مكتبتك'}</h2>${q?'':`<p>اختر ملفات PDF من جهازك، أو استعد نسختك الاحتياطية من «مجالس» السابق.</p>${btn('start','Plus','إضافة كتاب','','primary')}${btn('restore0','Upload','استعادة نسخة احتياطية')}`}</div>`
 if(q.length>1&&books().length)g.insertAdjacentHTML('beforeend',`<div class="deep">${btn('deep','TextSearch','ابحث عن «'+esc(query)+'» داخل نصوص الكتب','','soft')}</div>`)
 act('deep',()=>searchBook({title:'كل الكتب',mode:'series',lessons:[],all:1,...allBooks()},query));act('start',()=>bookForm());act('restore0',cloud)
 $$('[data-cover]').forEach(i=>image(i,i.dataset.cover))
 each('[data-book]',el=>{const b=getBook(el.dataset.book);b.lessons.length?read(b,initMode()):toc(b)});each('[data-toc]',el=>toc(getBook(el.dataset.toc)));list.forEach(b=>act('more-'+b.id,()=>toc(b)))
}
// كتاب مؤقت يضم كل الدروس لغرض البحث وحده؛ فتح النتيجة يردّ إلى كتابها.
const allBooks=()=>({id:'*',lessons:books().filter(b=>!b.archived).flatMap(b=>b.lessons.map(l=>({...l,title:b.title+(b.mode==='single'?'':' · '+l.title),book:b.id})))})
export async function startTalk(b){const m=missing(b);if(m.length)return ask('ملفات ناقصة','لم تصل إلى هذا الجهاز بعد: '+m.map(l=>l.title).join('، ')+'. هل تبدأ مع ذلك؟',()=>read(b,'talk'),'ابدأ مع ذلك');read(b,'talk')}

// ——— إضافة الكتب والدروس ———
const upload=`<label class="drop">${icon('FileUp',30)}<span id="fn"></span><input type="file" id="pick" multiple accept="application/pdf,.pdf"></label>`
export function bookForm(b=null,append=false,replace=null){
 let mode=b?.mode||'series',chosen=[],pic=null,cov=b?.cover||null
 const secs=[...new Set((b?.lessons||[]).map(l=>l.section).filter(Boolean))]
 popup(append?replace?'استبدال الملف':'إضافة دروس':b?'تعديل الكتاب':'إضافة كتاب',`
 ${!b?'<div class="switch">'+btn('series','BookCopy','كتاب متجدد','','active')+btn('single','Book','كتاب كامل')+'</div><p id="ex">أضف دروسًا الآن أو لاحقًا واقرأها ككتاب واحد.</p>':''}
 ${!append?`<label>اسم الكتاب<input id="name" maxlength="90" placeholder="اكتب اسم الكتاب" value="${esc(b?.title)}"></label><label>المؤلف<input id="author" maxlength="90" placeholder="اختياري" value="${esc(b?.author)}"></label><label>التصنيف<input id="shelf" list="shl" maxlength="40" placeholder="مثل: فقه، تفسير، خطب" value="${esc(b?.shelf)}"><datalist id="shl">${prefs().shelves.map(s=>`<option value="${esc(s)}">`).join('')}</datalist></label><label>لون الغلاف</label>${colorSet(colors,b?.color??books().length%8,labels)}<div class="line"><label class="fileBtn">${icon('ImagePlus')} صورة للغلاف<input id="cov" type="file" accept="image/png,image/jpeg,image/webp"></label>${b?.lessons.length?btn('first','FileText','الصفحة الأولى'):''}${cov?btn('nocov','Trash2','','إزالة الصورة'):''}</div><p id="covs"></p>`:''}
 ${!b||append?upload:''}${append&&!replace?`<label>القسم<input id="section" list="secl" maxlength="60" placeholder="اختياري، مثل: كتاب الطهارة" value="${esc(secs.at(-1))}"><datalist id="secl">${secs.map(s=>`<option value="${esc(s)}">`).join('')}</datalist></label>`:''}<p id="err" role="alert">${replace?'تبقى الحواشي عند أرقام صفحاتها، وتُحفظ النسخة السابقة لتعود إليها.':''}</p><div class="actions">${btn('save','Check',append?replace?'استبدال':'إضافة الدروس':b?'حفظ':'حفظ الكتاب','','primary')}</div>`)
 setupColors();const pick=$('#pick')
 const update=()=>{if(!pick)return;pick.multiple=mode==='series'&&!replace;$('#fn').textContent=chosen.length===1?chosen[0].name:chosen.length===2?'ملفان':chosen.length?n(chosen.length)+' ملفات':pick.multiple?'اختر ملفات PDF من جهازك':'اختر ملف PDF من جهازك'}
 for(const v of ['series','single'])act(v,()=>{mode=v;$$('.switch button').forEach(el=>el.classList.toggle('active',el.dataset.a===v));$('#ex').textContent=v==='series'?'أضف دروسًا الآن أو لاحقًا واقرأها ككتاب واحد.':'ارفع الكتاب كاملًا في ملف PDF واحد.';if(v==='single')chosen=chosen.slice(0,1);update()},modal)
 if(pick){update();const choose=f=>{chosen=[...f].sort((a,b)=>a.name.localeCompare(b.name,'ar',{numeric:true}));if(!pick.multiple)chosen=chosen.slice(0,1);if(!append&&!$('#name').value&&chosen.length===1)$('#name').value=chosen[0].name.replace(/\.pdf$/i,'');update()};pick.onchange=()=>choose(pick.files);const d=$('.drop');d.ondragover=e=>e.preventDefault();d.ondrop=e=>{e.preventDefault();choose(e.dataTransfer.files)}}
 if($('#cov'))$('#cov').onchange=e=>{pic=e.target.files[0];$('#covs').textContent=pic?.name||''}
 act('first',async()=>{const l=b.lessons[0],c=await shot(l.file,1+(l.from||0),500);pic=await new Promise(r=>c.toBlob(r,'image/jpeg',.85));$('#covs').textContent='ستكون الصفحة الأولى غلافًا'},modal);act('nocov',()=>{cov=pic=null;$('#covs').textContent='سيعود الغلاف المزخرف'},modal)
 act('save',async()=>{
  const title=append?b.title:$('#name').value.trim(),color=append?b.color:selected(),section=$('#section')?.value.trim()||'',author=$('#author')?.value.trim(),sf=$('#shelf')?.value.trim()
  if(!title||((!b&&mode==='single'||append)&&!chosen.length)||chosen.some(f=>!/\.pdf$/i.test(f.name)))return $('#err').textContent='تحقّق من اسم الكتاب ومن أن الملفات بصيغة PDF.'
  const dup=[],known=new Map(books().flatMap(k=>k.lessons.filter(l=>l.sha).map(l=>[l.sha,[k.title,l.title]])))
  const key=b?.id||id()
  const added=await work('حفظ الكتاب',async part=>{
   const out=[];for(const [i,f] of chosen.entries()){
    part(`${n(i+1)} من ${n(chosen.length)}: ${f.name}`);let d;try{d=await openBlob(f)}catch{throw Error('تعذّر فتح '+f.name+'. تحقّق من سلامته ومن أنه غير مقفل بكلمة سر.')}
    const pages=d.numPages;await d.getPage(pages);await d.destroy();const h=await sha(f);if(known.has(h)&&!replace){dup.push([f.name,known.get(h)]);}
    const k=id();await putFile(k,new Blob([f],{type:'application/pdf'}));const back=await file(k);if(back?.size!==f.size)throw Error('لم يكتمل حفظ الملف. تحقّق من مساحة الجهاز.')
    out.push({id:id(),title:f.name.replace(/\.pdf$/i,''),pages,file:k,sha:h,size:f.size,rev:Date.now(),...(section?{section}:{})})}
   if(pic){cov=id();await putFile(cov,pic)}
   const book=b?structuredClone(getBook(b.id)):{id:key,key:'book-'+key,created:Date.now(),kind:'book',lessons:[],mode}
   if(replace){const o=book.lessons.find(l=>l.id===replace.id),x=out[0];o.prev={file:o.file,pages:o.pages,sha:o.sha,size:o.size,from:o.from};Object.assign(o,{file:x.file,pages:x.pages,sha:x.sha,size:x.size,from:0,rev:Date.now()})}
   else{let j=section?book.lessons.findLastIndex(l=>l.section===section):-1;if(j>=0)book.lessons.splice(j+1,0,...out);else book.lessons.push(...out)}
   if(!append){Object.assign(book,{title,color,author,shelf:sf,cover:cov});if(sf&&!prefs().shelves.includes(sf))await setPrefs({shelves:[...prefs().shelves,sf]})}
   await save(book);return true})
  if(!added)return;query='';home();const k=getBook(key);if(append||!k.lessons.length)toc(k)
  tell(dup.length?`حُفظ. تنبيه: «${dup[0][0]}» موجود من قبل في «${dup[0][1][0]}»`:'حُفظ على هذا الجهاز')
 },modal)
}

// ——— الفهرس وخيارات الكتاب ———
export function toc(b){
 if(!b)return;b=getBook(b.id)||b
 let mode=cur?rs().view:initMode();const can=!cur,S=cur?rs():null,now=S?.it,items=flat(b);let sec=null
 const talks=all().filter(r=>r.kind==='talk'&&r.book===b.id),c=b.cycle||1
 popup(b.title,`<div class="switch">${Object.entries(modes).map(([v,t])=>btn('m-'+v,null,t,t,mode===v?'active':'')).join('')}</div>
 ${b.lessons.length?`<div class="line spread"><h3>الفهرس</h3><div class="flex"></div>${btn('thumbs','LayoutGrid','','مصغرات الصفحات')}${btn('srch','TextSearch','','البحث في الكتاب')}${btn('continue','BookOpen','متابعة','','soft')}</div>`:''}
 <div id="lessons">${b.lessons.map((l,j)=>`${l.section&&l.section!==sec?`<h4>${esc(sec=l.section)}</h4>`:(sec=l.section||null,'')}<div class="lesson ${now?.lesson===l.id?'now':''}"><button data-open="${j}"><span class="index">${n(j+1)}</span><div><b>${esc(l.title)}</b><small>${countPages(l.pages*(l.split?2:1))}${l.status?` · <i class="dot" style="background:${statusColor[l.status]}"></i> ${esc(statusNames[l.status])}`:''}${files.has(l.file)?'':' · <em>لم يصل إلى هذا الجهاز</em>'}</small></div></button>${can?btn('details'+j,'Ellipsis','','خيارات الدرس'):''}</div>${(l.heads||[]).map((h,k)=>`<div class="head ${h.sub?'sub':''}"><button data-head="${j},${h.page}">${esc(h.t)} <small>ص ${n(h.page)}</small></button>${can?`<button data-hx="${j},${k}" class="square" aria-label="حذف العنوان">${icon('X',16)}</button>`:''}</div>`).join('')}`).join('')}</div><div id="outline"></div>
 ${cur?`<label>الانتقال إلى صفحة (١ – ${n(items.length)})</label><div class="line"><input id="goto" inputmode="numeric" placeholder="${n(S.at+1)}">${btn('jump',null,'انتقال','','primary')}</div>`:''}
 ${can?`${b.lessons.length?btn('ready','CircleCheck','افحص جاهزيته للإلقاء','','wide'):''}${b.mode==='series'?btn('add','Plus','إضافة دروس','','wide')+btn('order','GripVertical','ترتيب الدروس','','wide'):''}${btn('mix','Layers','أضف صفحات من كتاب آخر','','wide')}${btn('edit','Pencil','تعديل الاسم والغلاف والتصنيف','','wide')}${b.mode==='single'?btn('single','Settings','خيارات الملف والترقيم','','wide'):''}
 ${btn('pinb','MapPin',b.pinned?'إلغاء التثبيت':'تثبيت في أول المكتبة','','wide')}${btn('arch','Archive',b.archived?'إعادة من الأرشيف':'أرشفة الكتاب','','wide')}${talks.length?btn('cycle','Repeat',`بدء دورة جديدة (الحالية: ${n(c)})`,'','wide'):''}${b.lessons.length?btn('download','FileDown','تصدير الكتاب PDF','','wide'):''}${btn('copyb','BookCopy','نسخة إضافية من الكتاب','','wide')}${btn('del','Trash2','نقل إلى المحذوفات','','wide red')}`:''}`)
 for(const v in modes)act('m-'+v,()=>{mode=v;$$('.switch button',modal).forEach(el=>el.classList.toggle('active',el.dataset.a==='m-'+v))},modal)
 const open=p=>cur&&mode===rs().view?jumpTo(p):mode==='talk'&&!cur?read(b,'talk',p):read(b,mode,p)
 act('continue',()=>mode==='talk'?startTalk(b):read(b,mode),modal);each('[data-open]',el=>open({lesson:b.lessons[+el.dataset.open].id,page:1}),modal)
 each('[data-head]',el=>{const [j,p]=el.dataset.head.split(',').map(Number);open({lesson:b.lessons[j].id,page:p})},modal)
 each('[data-hx]',el=>{const [j,k]=el.dataset.hx.split(',').map(Number),x=structuredClone(b);x.lessons[j].heads.splice(k,1);x.lessons[j].rev=Date.now();save(x);toc(x)},modal)
 act('jump',()=>{const i=+unN($('#goto').value)-1;if(!items[i])return tell('رقم الصفحة خارج النطاق');close();jump(i)},modal)
 act('thumbs',()=>thumbs(b,open),modal);act('srch',()=>searchBook(b),modal);act('ready',()=>readyCheck(b),modal);act('add',()=>bookForm(b,true),modal);act('mix',()=>mixForm(b),modal);act('edit',()=>bookForm(b),modal);act('single',()=>lessonEdit(b,0),modal)
 act('order',()=>arrange('ترتيب الدروس',b.lessons.map(l=>[l.id,(l.section?l.section+' · ':'')+l.title]),async ids=>{const x=structuredClone(getBook(b.id));x.lessons.sort((p,q)=>ids.indexOf(p.id)-ids.indexOf(q.id));await save(x);home();toc(x)}),modal)
 act('pinb',()=>{save({...b,pinned:!b.pinned});close();home()},modal);act('arch',()=>{save({...b,archived:!b.archived});close();home()},modal)
 act('cycle',()=>ask('دورة جديدة','تعود حالات الدروس إلى «لم يبدأ» ويبقى سجل الدورة السابقة كاملًا.',()=>{const x=structuredClone(getBook(b.id));x.cycle=c+1;x.lessons.forEach(l=>Object.assign(l,{status:0,rev:Date.now()}));save(x);home()},'ابدأ الدورة',false),modal)
 act('copyb',()=>{const k=id(),x=structuredClone(b);save({...x,id:k,key:'book-'+k,title:b.title+' (نسخة)',created:Date.now(),pinned:false,trash:[],lessons:x.lessons.map(l=>({...l,id:id(),rev:Date.now()})),base:0,rev:0});data.get('book-'+k).base=0;close();home();tell('أُنشئت نسخة مستقلة')},modal)
 act('del',()=>ask('نقل الكتاب إلى المحذوفات','يمكنك استعادته من الإعدادات.',()=>{save({...getBook(b.id),deleted:true,at:Date.now()});home()}),modal)
 b.lessons.forEach((l,j)=>act('details'+j,()=>lessonEdit(b,j),modal));act('download',()=>exportBook(b),modal)
 if(b.lessons.length===1&&files.has(b.lessons[0].file))outline(b,open)
}
// الفهرس المضمَّن في ملف PDF إن وُجد
async function outline(b,open){
 const box=$('#outline'),l=b.lessons[0];try{const d=await doc(l.file),o=await d.getOutline();if(!o?.length||!box.isConnected)return;const rows=[]
 const walk=async(a,lv)=>{for(const x of a){if(rows.length>400)return;let p=0;try{const q=typeof x.dest==='string'?await d.getDestination(x.dest):x.dest;if(q)p=(await d.getPageIndex(q[0]))+1-(l.from||0)}catch{}if(p>0&&p<=l.pages)rows.push([x.title,p,lv]);if(x.items?.length&&lv<2)await walk(x.items,lv+1)}}
 await walk(o,0);if(!box.isConnected)return;box.innerHTML='<h4>فهرس الملف</h4>'+rows.map(([t,p,lv],i)=>`<div class="head" style="padding-inline-start:${lv*18}px"><button data-ol="${p}">${esc(t)} <small>ص ${n(p)}</small></button></div>`).join('');each('[data-ol]',el=>open({lesson:l.id,page:+el.dataset.ol}),box)}catch{}
}
function thumbs(b,open){
 const it=flat(b).filter(x=>x.half<2);popup('صفحات '+b.title,`<div id="thumbs">${it.map((x,i)=>`<button data-i="${i}"><div></div><small>${n(i+1)}</small></button>`).join('')}</div>`,'big')
 each('[data-i]',el=>{const x=it[+el.dataset.i];open({lesson:x.lesson,page:x.page})},modal)
 let q=Promise.resolve();const io=new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){io.unobserve(e.target);const x=it[+e.target.dataset.i];q=q.then(async()=>{if(!e.target.isConnected)return;const c=await shot(x.l.file,x.fp,150),k=document.createElement('canvas');k.width=c.width;k.height=c.height;k.getContext('2d').drawImage(c,0,0);$('div',e.target).replaceChildren(k)}).catch(()=>{})}},{root:modal,rootMargin:'300px'});$$('#thumbs button').forEach(e=>io.observe(e))
}
function lessonEdit(b,j){
 const l=b.lessons[j],secs=[...new Set(b.lessons.map(l=>l.section).filter(Boolean))],single=b.mode==='single'
 popup(single?'خيارات الملف':'خيارات الدرس',`${single?`<label>الصفحة التي يبدأ منها ترقيم الكتاب المطبوع<input id="off" inputmode="numeric" placeholder="مثل ١٢" value="${b.off?n(b.off+1):''}"></label>`:`<label>العنوان<input id="name" value="${esc(l.title)}"></label><label>القسم<input id="section" list="secl" value="${esc(l.section)}" placeholder="اختياري"><datalist id="secl">${secs.map(s=>`<option value="${esc(s)}">`).join('')}</datalist></label>`}<label>الحالة<select id="status">${statusOrder.map(i=>`<option value="${i}" ${i===(l.status||0)?'selected':''}>${statusNames[i]}</option>`).join('')}</select></label>
 <label class="check"><input type="checkbox" id="split" ${l.split?'checked':''}> الصفحة المصوّرة تحوي صفحتين متقابلتين: اعرضهما منفصلتين</label><div class="actions">${btn('save','Check','حفظ','','primary')}${btn('replace','Repeat','استبدال الملف')}${single?'':btn('remove','Trash2','','إزالة الدرس','red')}</div>${l.prev&&files.has(l.prev.file)?btn('undo','Undo2','استعادة النسخة السابقة من الملف','','wide'):''}`)
 const done=f=>{const x=structuredClone(getBook(b.id)),q=x.lessons.find(y=>y.id===l.id);f(x,q);if(q)q.rev=Date.now();save(x);home();toc(x)}
 act('save',()=>{const t=$('#name')?.value.trim(),s=+$('#status').value,sp=$('#split').checked,se=$('#section')?.value.trim(),off=$('#off')?Math.max(0,(+unN($('#off').value)||1)-1):0;done((x,q)=>{if(t)q.title=t;q.status=s;q.split=sp;if(!single)q.section=se;else x.off=off})},modal)
 act('replace',()=>bookForm(b,true,l),modal);act('undo',()=>done((x,q)=>{const o={file:q.file,pages:q.pages,sha:q.sha,size:q.size,from:q.from};Object.assign(q,q.prev);q.prev=o}),modal)
 act('remove',()=>ask('إزالة الدرس','يُحفظ في المحذوفات مع حواشيه.',()=>{const x=structuredClone(getBook(b.id)),i=x.lessons.findIndex(y=>y.id===l.id);(x.trash??=[]).push({...x.lessons.splice(i,1)[0],at:Date.now()});save(x);home();toc(x)}),modal)
}
// مجلس من صفحات مختارة: تُضاف كأنها درس، والملف الأصلي لا يُنسخ ولا يُمس.
function mixForm(b){
 const src=books().flatMap(k=>k.lessons.map(l=>({k,l})));if(!src.length)return tell('لا توجد كتب بعد')
 popup('أضف صفحات إلى '+b.title,`<label>من<select id="src">${src.map((s,i)=>`<option value="${i}">${esc(s.k.title)}${s.k.mode==='single'?'':' · '+esc(s.l.title)}</option>`).join('')}</select></label><div class="line"><label>من صفحة<input id="p1" inputmode="numeric" value="١"></label><label>إلى صفحة<input id="p2" inputmode="numeric"></label></div><label>عنوانها في المجلس<input id="name"></label><p id="err"></p><div class="actions">${btn('save','Check','إضافة','','primary')}</div>`)
 const fill=()=>{const s=src[+$('#src').value];$('#p2').value=n(s.l.pages);$('#name').value=s.k.mode==='single'?s.k.title:s.l.title};fill();$('#src').onchange=fill
 act('save',()=>{const s=src[+$('#src').value],p=+unN($('#p1').value),q=+unN($('#p2').value);if(!(p>=1&&q>=p&&q<=s.l.pages))return $('#err').textContent=`الصفحات من ١ إلى ${n(s.l.pages)}.`
  const x=structuredClone(getBook(b.id));if(x.mode==='single')x.mode='series';x.lessons.push({id:id(),title:$('#name').value.trim()||s.l.title,pages:q-p+1,from:(s.l.from||0)+p-1,file:s.l.file,sha:s.l.sha,size:s.l.size,split:s.l.split,rev:Date.now()});save(x);home();toc(x)},modal)
}

// ——— فحص الجاهزية قبل الإلقاء ———
export async function readyCheck(b){
 popup('جاهزية «'+b.title+'»','<div id="chk"></div>');const box=$('#chk');let bad=0
 const row=(ok,t,h='')=>{if(ok===false)bad++;box.insertAdjacentHTML('beforeend',`<div class="chk ${ok===true?'ok':ok===null?'tip':'no'}">${icon(ok===true?'CircleCheck':ok===null?'Info':'TriangleAlert')}<div><b>${t}</b>${h?`<small>${h}</small>`:''}</div></div>`)}
 const broken=[],p=pos(b,'talk');for(const f of new Set(b.lessons.map(l=>l.file))){const l=b.lessons.find(l=>l.file===f);if(!box.isConnected)return;try{const d=await doc(f),pg=await d.getPage(Math.min(d.numPages,(l.from||0)+l.pages));await pg.getTextContent()}catch{broken.push(l.title)}}
 if(!box.isConnected)return
 row(!broken.length,broken.length?'ملفات لا تفتح: '+broken.map(esc).join('، '):b.lessons.length===1?'الملف محفوظ على الجهاز ويفتح':'كل الدروس محفوظة على الجهاز وتفتح ('+n(b.lessons.length)+')',broken.length?'أعد المزامنة أو أضفها من جديد.':'')
 const off=await new Promise(r=>{const w=navigator.serviceWorker?.controller;if(!w)return r(false);const c=new MessageChannel();c.port1.onmessage=e=>r(e.data===true);setTimeout(()=>r(false),15000);w.postMessage('heal',[c.port2])});row(off,off?'يعمل دون إنترنت':'لم يكتمل تنزيل التطبيق للعمل دون إنترنت',off?'':'أغلقه وافتحه مرة وأنت متصل، ثم أعد الفحص.')
 const w=await testAwake();row(w,w?'الشاشة ستبقى مضيئة':'تعذّر إبقاء الشاشة مضيئة',w?'':'اجعل القفل التلقائي في إعدادات الجهاز على «أبدًا» قبل الدرس.')
 const per=await navigator.storage?.persisted?.().catch(()=>false);row(per?true:null,per?'المكتبة محمية من الحذف التلقائي':'المكتبة محفوظة، والجهاز لم يؤكّد حمايتها من الحذف التلقائي',per?'':'احتفظ بنسخة احتياطية.')
 if(ls.update==='1')row(null,'نسخة أحدث تنتظر','لن تُركَّب أثناء الإلقاء.')
 try{const q=await navigator.getBattery?.();if(q&&!q.charging&&q.level<.3)row(false,'البطارية منخفضة: '+n(Math.round(q.level*100))+'٪')}catch{}
 row(null,'قبل أن تصعد','فعّل «عدم الإزعاج»، و«الوصول الموجّه» من إعدادات الآيباد حتى لا تخرجك إيماءات الجهاز.')
 box.insertAdjacentHTML('beforeend',`<h3 class="${bad?'red':''}">${bad?'يحتاج إلى معالجة قبل الإلقاء':'جاهز للإلقاء، بإذن الله'}</h3><div class="actions">${btn('gotalk','Mic','ابدأ الإلقاء','','primary')}</div>`);act('gotalk',()=>startTalk(b),modal)
}

// ——— الحواشي والفوائد وعلامات التوقف والمجالس ———
export function noteList(b){
 const P=prefs();let color=-1,fav=false,cat=-1
 $('#results').innerHTML=`<input type="search" placeholder="بحث في الحواشي والفوائد" id="find"><div class="chips">${`<button data-f="all" class="on">الكل</button><button data-f="fav">دفتر الفوائد</button>`}${P.pens.map((t,i)=>`<button data-f="c${i}"><i class="dot" style="background:${pens[i]}"></i>${esc(t)}</button>`).join('')}</div><select id="cats" hidden><option value="-1">كل التصنيفات</option>${P.cats.map((c,i)=>`<option value="${i}">${esc(c)}</option>`).join('')}</select><div class="line"><select id="nsort"><option value="new">الأحدث أولًا</option><option value="page">بترتيب الصفحات</option></select>${btn('nexp','FileDown','تصدير')}</div><div id="rows"></div>`
 let list=[];const place=a=>{const k=getBook(a.book),i=find(flat(k),a);return k.title+String(i).padStart(6,'0')}
 const draw=()=>{const q=clean($('#find').value);list=notes(b).filter(a=>(color<0||(a.color||0)===color)&&(!fav||a.fav)&&(cat<0||(a.cat||0)===cat)&&clean((a.text||'')+' '+getBook(a.book).title).includes(q));if($('#nsort').value==='page')list.sort((x,y)=>place(x).localeCompare(place(y)))
  $('#rows').innerHTML=list.map((a,j)=>{const k=getBook(a.book),l=k.lessons.find(l=>l.id===a.lesson);return `<button class="entry" data-note="${j}" style="--pen:${pens[a.color]||pens[0]}"><b>${a.fav?icon('Star',15)+' ':''}${esc(k.title)}${k.mode==='single'?'':' · '+esc(l.title)} · ص ${n(a.page)}</b><span>${esc(a.text?.slice(0,150)||'صورة')}${a.fav?' · '+esc(P.cats[a.cat||0]):''}${a.alts?.length?' · <em>نصان مختلفان من جهازين</em>':''}${l.file!==a.file?' · تغيّر الملف':''}</span></button>`}).join('')||'<div class="empty">لا توجد حواشٍ هنا. اضغط مطوّلًا بجانب أي سطر في الكتاب لإضافة حاشية أو فائدة.</div>'
  each('[data-note]',async el=>{const a=list[+el.dataset.note],k=getBook(a.book),l=k.lessons.find(l=>l.id===a.lesson),p=a.page>l.pages?{...a,page:l.pages}:a;if(p!==a){save({...a,page:l.pages,file:l.file});tell('كانت الحاشية في صفحة لم تعد موجودة، فنُقلت إلى آخر الدرس')}
   if(cur)await jumpTo(p);else read(k,'preview',p);setTimeout(()=>showNote(a),700)},$('#rows'))}
 each('[data-f]',el=>{$$('[data-f]').forEach(x=>x.classList.toggle('on',x===el));const f=el.dataset.f;fav=f==='fav';color=f[0]==='c'?+f.slice(1):-1;$('#cats').hidden=!fav;if(!fav){cat=-1;$('#cats').value='-1'}draw()},$('#results'))
 $('#cats').onchange=e=>{cat=+e.target.value;draw()};$('#nsort').onchange=draw;$('#find').oninput=draw;draw()
 act('nexp',()=>{if(!list.length)return tell('لا شيء للتصدير');const rows=[...list],title=fav?'دفتر الفوائد':'الحواشي'+(b?' على '+b.title:'');popup('تصدير '+title,btn('w','FileText','ملف Word','','wide')+btn('p','FileDown','طباعة أو PDF','','wide'));act('w',()=>exportWord(title,rows),modal);act('p',()=>exportPrint(title,rows),modal)})
}
const src=a=>{const k=getBook(a.book),l=k.lessons.find(l=>l.id===a.lesson);return `${k.title}${k.author?'، '+k.author:''}${k.mode==='single'?'':'، '+l.title}، ص ${n(k.mode==='single'&&k.off&&a.page>k.off?a.page-k.off:a.page)}`}
async function exportWord(title,rows){work('تجهيز الملف',async()=>{
 if(!window.JSZip)await script('jszip');const x=t=>esc(t).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'')
 const para=(t,sz,bold,col)=>String(t).split('\n').map(s=>`<w:p><w:pPr><w:bidi/><w:spacing w:after="100"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Traditional Arabic" w:hAnsi="Traditional Arabic" w:cs="Traditional Arabic"/>${bold?'<w:b/><w:bCs/>':''}<w:color w:val="${col}"/><w:sz w:val="${sz}"/><w:szCs w:val="${sz}"/><w:rtl/></w:rPr><w:t xml:space="preserve">${x(s)}</w:t></w:r></w:p>`).join('')
 const z=new JSZip();z.file('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
 z.file('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
 z.file('word/document.xml',`<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>${para(title,44,1,'10584D')}${rows.map(a=>para(a.text||'(صورة)',32,0,'222222')+para('['+src(a)+']',24,0,'8A6A2F')).join('')}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/><w:bidi/></w:sectPr></w:body></w:document>`)
 download(await z.generateAsync({type:'blob',mimeType:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'}),title+'.docx')})}
function exportPrint(title,rows){close();const d=document.createElement('div');d.id='print';d.innerHTML=`<h1>${esc(title)}</h1>`+rows.map(a=>`<section><p>${esc(a.text||'(صورة)')}</p><small>[${esc(src(a))}]</small></section>`).join('');document.body.append(d);addEventListener('afterprint',()=>d.remove(),{once:true});print()}
export function markList(b){
 const L=[];for(const a of all())if(['position','mark'].includes(a.kind)&&(!b||a.book===b.id)){const k=getBook(a.book);if(!k||!k.lessons.some(l=>l.id===a.lesson))continue;L.push({...a,t:a.at||a.rev,w:a.kind==='mark'?'توقفت هنا':'آخر موضع'});if(b)for(const h of a.hist||[])if(k.lessons.some(l=>l.id===h.lesson))L.push({...h,book:a.book,mode:a.mode,w:'موضع سابق'})}
 L.sort((x,y)=>y.t-x.t);$('#results').innerHTML=L.map((a,j)=>{const k=getBook(a.book);return `<button class="entry" data-mark="${j}"><b>${esc(k.title)} · ${modes[a.mode]}</b><span>${a.w} · ${k.mode==='single'?'':esc(k.lessons.find(l=>l.id===a.lesson).title)+' · '}ص ${n(a.page)}<br><small>${when(a.t)}</small></span></button>`}).join('')||'<div class="empty">تظهر هنا مواضع التحضير والإلقاء عند بدء القراءة.</div>'
 each('[data-mark]',el=>{const a=L[+el.dataset.mark];if(cur&&cur.id===a.book&&rs().view===a.mode)jumpTo(a,{flash:a.w==='توقفت هنا'});else read(getBook(a.book),a.mode,a,{flash:a.w==='توقفت هنا'})},$('#results'))
}
function talkList(){
 const T=all().filter(r=>r.kind==='talk'&&getBook(r.book)).sort((a,b)=>b.start-a.start),B=books().filter(b=>!b.archived&&b.mode==='series'&&b.lessons.length&&(used(b)||b.lessons.some(l=>l.status))).sort((a,b)=>used(b)-used(a)),name=(k,p)=>{const l=[...k.lessons,...(k.trash||[])].find(l=>l.id===p.lesson);return (l?l.title+'، ':'')+'ص '+n(p.page)}
 $('#results').innerHTML=(B.length?'<h3>الدرس القادم</h3>'+B.map(b=>{const now=b.lessons.find(l=>l.status===2)||b.lessons.find(l=>l.status!==3),d=b.lessons.filter(l=>l.status===3).length,last=T.find(t=>t.book===b.id&&t.cycle===(b.cycle||1));return `<div class="entry"><b>${esc(b.title)}</b><span>${now?'القادم: '+esc(now.title)+(now.status===2?' (لم يكتمل)':''):'اكتمل الكتاب'}<br>أُلقي ${n(d)} من ${n(b.lessons.length)}${last?' · آخر مجلس '+date(last.start):''}</span><progress max="${b.lessons.length}" value="${d}"></progress><div class="line">${now?btn('t-'+b.id,'Mic','ابدأ الإلقاء','','soft'):''}${now?btn('r-'+b.id,'CircleCheck','افحص الجاهزية'):''}</div></div>`}).join(''):'')+
 (T.length?'<h3>المجالس السابقة</h3>'+T.map((t,i)=>`<button class="entry" data-t="${i}"><b>${esc(getBook(t.book).title)}${(t.cycle||1)>1?' · الدورة '+n(t.cycle):''}</b><span>${when(t.start)} · ${mins(t.end-t.start)}<br>من ${esc(name(getBook(t.book),t.from))} إلى ${esc(name(getBook(t.book),t.to))}${t.text?'<br>'+esc(t.text):''}</span></button>`).join(''):B.length?'':'<div class="empty">بعد كل إلقاء يُسجَّل المجلس هنا: تاريخه ومدته ومن أين بدأت وأين وقفت.</div>')
 for(const b of B){act('t-'+b.id,()=>startTalk(b));act('r-'+b.id,()=>readyCheck(b))}
 each('[data-t]',el=>{const t=T[+el.dataset.t];popup('المجلس',`<p>${when(t.start)}<br>${mins(t.end-t.start)}</p><label>ملاحظة<textarea id="tn" rows="4">${esc(t.text)}</textarea></label><div class="actions">${btn('keep','Check','حفظ','','primary')}${btn('del','Trash2','','حذف السجل','red')}</div>`);act('keep',()=>{save({...t,text:$('#tn').value.trim()});close();home()},modal);act('del',()=>ask('حذف السجل','يُحذف سجل هذا المجلس وحده.',()=>{save({...t,deleted:true,at:Date.now()});home()}),modal)})
}

// ——— الإعدادات ———
function settings(){
 popup('الإعدادات',`<label>الوضع عند فتح كتاب على هذا الجهاز<select id="defaultMode">${Object.keys(modes).map(v=>`<option value="${v}" ${initMode()===v?'selected':''}>${modes[v]}</option>`).join('')}</select></label>
 <label>المظهر</label><div class="switch">${[['light','نهاري'],['sepia','ورقي'],['dark','ليلي']].map(([k,t])=>btn('th-'+k,null,t,t,(ls.theme||'light')===k?'active':'')).join('')}</div>
 ${btn('names','Palette','أسماء ألوان الحواشي وتصنيفات الفوائد','','wide')}${btn('health','CircleCheck','سلامة المكتبة','','wide')}${btn('cloud2','Cloud','المزامنة والنسخ الاحتياطي','','wide')}${btn('trash','ArchiveRestore','المحذوفات','','wide')}${btn('help','CircleHelp','دليل الاستخدام','','wide')}<p><small>الإصدار ${n(self.VERSION||'')}</small></p>`)
 $('#defaultMode').onchange=e=>ls.mode=e.target.value;for(const k of ['light','sepia','dark'])act('th-'+k,()=>{ls.theme=k;home();settings()},modal)
 act('cloud2',cloud,modal);act('health',health,modal);act('trash',trash,modal)
 act('names',()=>{const P=prefs();popup('الأسماء والتصنيفات',`<h3>ألوان الحواشي</h3>${P.pens.map((t,i)=>`<label class="line"><i class="dot" style="background:${pens[i]}"></i><input data-pen value="${esc(t)}" maxlength="30"></label>`).join('')}<label class="check"><input type="checkbox" id="one" ${ls.onepen==='1'?'checked':''}> اجعل رموز الحواشي كلها ذهبية</label><h3>تصنيفات الفوائد (كل تصنيف في سطر)</h3><textarea id="cats" rows="10">${esc(P.cats.join('\n'))}</textarea><p>أضف الجديد في آخر القائمة، فالفوائد مرتبطة بترتيب التصنيف.</p><div class="actions">${btn('keep','Check','حفظ','','primary')}</div>`)
  act('keep',()=>{const c=$('#cats').value.split('\n').map(s=>s.trim()).filter(Boolean);setPrefs({pens:$$('[data-pen]').map((x,i)=>x.value.trim()||P.pens[i]),cats:c.length?c:P.cats});ls.onepen=$('#one').checked?'1':'0';close();home()},modal)},modal)
 act('help',()=>popup('دليل مجالس',`<h3>القراءة</h3><p>المس وسط الصفحة لإظهار الأدوات أو إخفائها. اسحب إلى اليمين للتقدم، واضغط مطوّلًا على السطر لإضافة حاشية أو فائدة أو «توقفت هنا». بعد أي انتقال بعيد يظهر زر يعيدك إلى موضعك.</p><h3>قبل الدرس</h3><p>افتح فهرس الكتاب واختر «افحص جاهزيته للإلقاء». فعّل «عدم الإزعاج» و«الوصول الموجّه».</p><h3>أثناء الإلقاء</h3><p>التقليب بالسحب أو بجهاز التقليب، ولا تتأثر الصفحة باللمس العارض. الخروج بالضغط المطوّل على «خروج». عند الانتهاء اضغط «توقفت هنا» والمس السطر، فتجده مظللًا في المجلس القادم.</p><h3>إن حدث شيء</h3><p>لو أُغلق التطبيق فجأة فافتحه من جديد، فستعود إلى الصفحة نفسها مباشرة. ولو انقطع الإنترنت فلا يتغير شيء.</p>`),modal)
}
function trash(){
 const T=[];for(const b of data.values()){if(b.kind==='book'){if(b.deleted)T.push([b,null,b.title]);else for(const l of b.trash||[])T.push([b,l,b.title+' · '+l.title])}if(b.kind==='note'&&b.deleted)T.push([b,'note','حاشية: '+(b.text||'صورة').slice(0,40)])}
 popup('المحذوفات',(T.map(([, ,t],j)=>btn('rest'+j,'Undo2','استعادة '+esc(t),'استعادة','wide')).join('')||'<p>لا توجد محذوفات.</p>')+(T.some(x=>x[1]!=='note')?btn('purge','Trash2','حذف ملفاتها نهائيًا من هذا الجهاز','','wide red'):''))
 T.forEach(([b,l],j)=>act('rest'+j,()=>{if(l==='note'||!l)save({...b,deleted:false});else{const x=structuredClone(data.get(b.key));x.trash=x.trash.filter(q=>q.id!==l.id);x.lessons.push({...l,at:undefined,rev:Date.now()});save(x)}close();home();tell('تمت الاستعادة')},modal))
 act('purge',()=>ask('حذف نهائي','لا يمكن التراجع إلا من نسخة احتياطية أو من جهاز آخر.',async()=>{for(const b of [...data.values()])if(b.kind==='book'){if(b.deleted&&b.lessons.length)await save({...b,lessons:[],trash:[],cover:null});else if(b.trash?.length)await save({...b,trash:b.trash.map(l=>({id:l.id,title:l.title,at:l.at,gone:1})).filter(()=>false)})}
  const need=new Set([...data.values()].flatMap(refs));for(const f of [...files])if(!need.has(f))await dropFile(f);tell('حُذفت الملفات')}),modal)
}
const size=b=>b>1e6?n((b/1048576).toFixed(b>1e7?0:1))+' ميجابايت':n(Math.ceil(b/1024))+' كيلوبايت'
async function health(){
 popup('سلامة المكتبة','<div id="hl"><div class="wait"><i></i>جارٍ الفحص…</div></div>');const need=[...new Set(books().flatMap(refs))];let tot=0;const bad=[]
 const meta=new Map(books().flatMap(b=>b.lessons.map(l=>[l.file,{...l,book:b.title}])))
 for(const f of need){if(!$('#hl'))return;const x=files.has(f)&&await file(f);if(!x){bad.push([f,'ناقص']);continue}tot+=x.size;const m=meta.get(f);if(m?.sha&&await sha(x)!==m.sha)bad.push([f,'تالف'])}
 if(!$('#hl'))return;const per=await navigator.storage?.persisted?.(),est=await navigator.storage?.estimate?.()||{}
 $('#hl').innerHTML=`<table>${[['الكتب',n(books().length)],['الدروس',n(books().reduce((a,b)=>a+b.lessons.length,0))],['الملفات السليمة على الجهاز',n(need.length-bad.length)+' من '+n(need.length)],['حجم المكتبة',size(tot)],['المساحة المتاحة',est.quota?size(est.quota-est.usage):'—'],['العمل دون إنترنت',navigator.serviceWorker?.controller?'متاح':'لم يكتمل'],['حماية من الحذف التلقائي',per?'نعم':'لم يؤكّدها الجهاز'],['المزامنة',syncText[syncState]],['آخر نسخة احتياطية',ls.backup?date(+ls.backup):'لا توجد']].map(([a,b])=>`<tr><td>${a}</td><td>${b}</td></tr>`).join('')}</table>${bad.map(([f,w])=>`<p class="red">${w}: ${esc(meta.get(f)?.book||'صورة')} · ${esc(meta.get(f)?.title||'')}</p>`).join('')}${bad.length&&remote.on()?btn('fix','RefreshCw','أعد تنزيلها','','primary'):''}`
 act('fix',async()=>{for(const [f] of bad)if(files.has(f))await dropFile(f);close();await sync();tell(syncText[syncState])},modal)
}

// ——— المزامنة والنسخ الاحتياطي ———
export function cloud(){
 const on=remote.on(),show=c=>c.match(/.{4}/g).join(' ')
 popup('المزامنة والنسخ الاحتياطي',`${remote.ready()?`<h3>${syncText[syncState]}</h3>${on?`<p>آخر مزامنة: ${ls.lastsync?when(+ls.lastsync):'لم تكتمل بعد'}</p>${problems.size?`<p class="red">${n(problems.size)} من الملفات لم تكتمل، وبقية المكتبة متزامنة.</p>`:''}${btn('sync','RefreshCw','مزامنة الآن','','wide')}${btn('code','Smartphone','ربط جهاز آخر','','wide')}${btn('rotate','Lock','تغيير الرمز وفصل الأجهزة الأخرى','','wide')}${btn('unlink','CloudOff','إيقاف المزامنة على هذا الجهاز','','wide')}`:`<p>أدخل رمز الربط مرة واحدة على كل جهاز. لا حساب ولا كلمة مرور، ومن لا يملك الرمز لا يرى مكتبتك.</p><label>رمز الربط<input id="pair" dir="ltr" autocomplete="off" autocapitalize="characters" placeholder="XXXX XXXX XXXX XXXX XXXX"></label><div class="actions">${btn('link','Check','ربط','','primary')}${btn('create','Plus','هذا أول جهاز: أنشئ رمزًا')}</div>`}`:'<h3>المكتبة على هذا الجهاز وحده</h3><p>المزامنة بين الأجهزة لم تُفعّل بعد. انقل مكتبتك بالنسخة الاحتياطية.</p>'}
 <h3>النسخة الاحتياطية</h3><p>${ls.backup?'آخر نسخة: '+when(+ls.backup):'لم تُحفظ نسخة بعد.'} احفظها في «الملفات» أو OneDrive.</p>${btn('zip','Download','حفظ نسخة احتياطية كاملة','','wide')}<label class="fileBtn wide">${icon('Upload')} استعادة نسخة احتياطية<input type="file" id="restore" accept=".zip,application/zip"></label>`)
 act('sync',async()=>{await sync();if(modal.open)cloud();tell(syncText[syncState])},modal)
 act('code',()=>popup('ربط جهاز آخر',`<p>افتح «مجالس» على الجهاز الآخر، ثم المزامنة، وأدخل هذا الرمز:</p><p class="code" dir="ltr">${show(ls.pair)}</p><p>لا تعطه أحدًا، فمن يملكه يرى مكتبتك.</p>${btn('cp','Copy','نسخ الرمز','','wide')}`)||act('cp',()=>navigator.clipboard.writeText(show(ls.pair)).then(()=>tell('نُسخ الرمز')),modal),modal)
 const link=async(c,fn)=>{const ok=await work('جارٍ الربط',async()=>{try{if(await fn(c)===false)throw Error('توجد مكتبة مربوطة من قبل. أدخل رمزها.')}catch(e){throw e.code==='code'?Error('الرمز غير صحيح'):e}ls.pair=c;return true});if(ok){for(const r of data.values())if(!r.dirty&&!r.base)await save(r,{keepRev:true});sync();home();cloud()}}
 act('link',()=>{const c=normal($('#pair').value);if(c.length!==20)return tell('الرمز عشرون حرفًا ورقمًا');link(c,remote.check)},modal);act('create',()=>link(remote.newCode(),remote.claim),modal)
 act('rotate',()=>ask('تغيير الرمز','ستتوقف المزامنة على أجهزتك الأخرى حتى تدخل الرمز الجديد فيها.',async()=>{const c=remote.newCode();try{await remote.rotate(c);ls.pair=c;cloud();tell('تغيّر الرمز')}catch{tell('تعذّر تغيير الرمز')}}),modal)
 act('unlink',()=>ask('إيقاف المزامنة','تبقى الكتب على هذا الجهاز.',()=>{delete ls.pair;sync();home()}),modal)
 act('zip',backup,modal);$('#restore').onchange=e=>{const f=e.target.files[0];if(f)ask('استعادة النسخة','تُدمج مع المكتبة الحالية ويبقى الأحدث، ولا يُحذف شيء.',()=>restore(f),'استعادة',false)}
}
export const backup=()=>work('حفظ نسخة احتياطية',async part=>{
 if(!window.JSZip)await script('jszip');const z=new JSZip();z.file('majalis.json',JSON.stringify({version:2,made:Date.now(),rs:[...data.values()].map(({dirty,base,...r})=>r)}))
 let i=0;for(const f of files){part(`${n(++i)} من ${n(files.size)}`);z.file('files/'+f,await (await file(f)).arrayBuffer())}
 const b=await z.generateAsync({type:'blob',compression:'STORE'});download(b,'مجالس-'+new Date().toISOString().slice(0,10)+'.zip');ls.backup=Date.now()})
export const restore=f=>work('استعادة المكتبة',async part=>{
 if(!window.JSZip)await script('jszip');let z,m;try{z=await JSZip.loadAsync(await f.arrayBuffer());m=JSON.parse(await z.file('majalis.json').async('string'))}catch{throw Error('هذا الملف ليس نسخة احتياطية من «مجالس»')}
 const K=['note','book','position','mark','ink','talk','prefs'],safe=k=>k==null||/^[\w-]+$/.test(k)
 if(![1,2].includes(m.version)||!Array.isArray(m.rs)||m.rs.some(r=>!K.includes(r.kind)||!safe(r.key)||![r.id,r.book,r.lesson,r.file,...refs({...r,deleted:false})].every(safe)||r.kind==='book'&&(!Array.isArray(r.lessons)||!colors[r.color]||r.lessons.some(l=>!safe(l.id)||!(l.pages>0&&l.pages<1e5)))))throw Error('النسخة غير صالحة')
 const E=Object.keys(z.files).filter(p=>/^files\/[\w-]+$/.test(p));let i=0
 for(const p of E){part(`${n(++i)} من ${n(E.length)}`);const k=p.slice(6);if(!files.has(k)){const a=await z.files[p].async('arraybuffer'),h=new Uint8Array(a.slice(0,4)),pdf=h[0]===37&&h[1]===80;await putFile(k,new Blob([a],{type:pdf?'application/pdf':'image/'+(h[0]===137?'png':h[0]===82?'webp':'jpeg')}))}}
 for(const r of m.rs){const o=data.get(r.key);await save(o?merge(o,r):r,{keepRev:true})}
 home();tell('استُعيدت المكتبة: '+n(m.rs.filter(r=>r.kind==='book'&&!r.deleted).length)+' من الكتب')})
function exportBook(b){work('تجهيز الكتاب',async part=>{
 if(!window.PDFLib)await script('pdf-lib');const {PDFDocument,rgb,LineCapStyle}=PDFLib,out=await PDFDocument.create()
 for(const l of b.lessons){part(l.title);const d=await PDFDocument.load(await (await file(l.file)).arrayBuffer());const ps=await out.copyPages(d,Array.from({length:l.pages},(_,i)=>i+(l.from||0)))
  ps.forEach((p,i)=>{out.addPage(p);const r=data.get('ink-'+l.id+'-'+(i+1));if(!r||r.deleted||p.getRotation().angle)return;const {width:w,height:h}=p.getSize();for(const s of r.strokes){const c=rgb(...[1,3,5].map(k=>parseInt(s.c.slice(k,k+2),16)/255));for(let j=0;j+3<s.p.length;j+=2)p.drawLine({start:{x:s.p[j]*w,y:h-s.p[j+1]*h},end:{x:s.p[j+2]*w,y:h-s.p[j+3]*h},thickness:s.w*w/1000,color:c,opacity:s.t==='hl'?.35:1,lineCap:s.t==='hl'?undefined:LineCapStyle.Round})}})}
 download(new Blob([await out.save()],{type:'application/pdf'}),b.title+'.pdf')})}
