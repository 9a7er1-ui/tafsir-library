import {init,sync,data} from './db.mjs'
import {main,ls,getBook,latest,tell} from './ui.mjs'
import {home} from './library.mjs'
import {read,cur} from './reader.mjs'
addEventListener('unhandledrejection',e=>{console.warn(e.reason);if(!cur)tell('تعذّرت العملية. تحقّق من مساحة الجهاز.')})
try{
 await init();delete ls.update
 const s=JSON.parse(ls.session||'null'),b=s&&getBook(s[0]) // إلى الصفحة مباشرة، دون انتظار الشبكة
 if(b?.lessons.length)read(b,s[1],null,{resume:true});else home()
 sync()
}catch(e){console.error(e);main.innerHTML='<div class="empty"><h2>تعذّر فتح المكتبة</h2><p>أغلق التطبيق وافتحه من جديد. كتبك محفوظة.</p></div>'}
// التحديث لا يُركَّب إلا بإذنك، ولا يظهر أثناء القراءة أو الإلقاء.
if('serviceWorker' in navigator){
 let mine=false;const had=!!navigator.serviceWorker.controller,flag=()=>{if(had){ls.update='1';if(!cur)home()}}
 navigator.serviceWorker.register('sw.js').then(r=>{if(had)navigator.serviceWorker.controller.postMessage('heal');if(r.waiting)flag();r.onupdatefound=()=>{const w=r.installing;w.onstatechange=()=>w.state==='installed'&&flag()};addEventListener('applyupdate',()=>{mine=true;r.waiting?.postMessage('go')})}).catch(()=>{})
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(mine)location.reload()})
}
