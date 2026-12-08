// مكتبة التفسير — العمل بدون إنترنت
const SHELL='tafsir-shell-v37', DATA='tafsir-data-v7';
const CORE=['./','index.html','manifest.json','icon.png','img/surah-frame.webp','data/quran.json','data/qpc.json','data/meta.json','data/surah-names.json',
 'fonts/amiri-arabic-400-normal.woff2','fonts/amiri-arabic-700-normal.woff2','fonts/amiri-quran-arabic-400-normal.woff2',
 'fonts/noto-kufi-arabic-arabic-400-normal.woff2','fonts/noto-kufi-arabic-arabic-700-normal.woff2','fonts/noto-naskh-arabic-arabic-400-normal.woff2','fonts/noto-naskh-arabic-arabic-700-normal.woff2','fonts/noto-sans-arabic-arabic-400-normal.woff2','fonts/noto-sans-arabic-arabic-700-normal.woff2','fonts/scheherazade-new-arabic-400-normal.woff2','fonts/scheherazade-new-arabic-700-normal.woff2','fonts/surahs.ttf','fonts/bsml.ttf','files.json'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(SHELL).then(c=>c.addAll(CORE)).catch(()=>{}))});
// ملفات بيانات صُحّحت في هذا الإصدار: تُحذف من المحفوظ ليُجلب الجديد دون إعادة تنزيل كل شيء
const STALE=['data/s001.json','data/s002.json','data/s078.json','data/sidx.json','data/s003.json','data/s018.json','data/s021.json','data/s026.json','data/s028.json','data/s029.json','data/s030.json','data/s031.json','data/s032.json','data/s033.json','data/s035.json','data/s037.json','data/s039.json','data/s041.json','data/s042.json','data/s056.json','data/s060.json','data/s005.json','data/s007.json','data/s009.json','data/s016.json','data/s025.json','data/s038.json','data/s044.json','data/s048.json','data/s058.json','data/s061.json','data/s072.json','data/s073.json','data/s083.json'];
self.addEventListener('activate',e=>e.waitUntil(caches.open(DATA).then(c=>Promise.all(STALE.map(u=>c.delete(u,{ignoreSearch:true})))).then(()=>caches.keys()).then(ks=>Promise.all(ks.filter(k=>(k.startsWith('tafsir-shell')&&k!==SHELL)||(k.startsWith('tafsir-data')&&k!==DATA)).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
  const shell=r.mode==='navigate'||/\/(index\.html|sw\.js|manifest\.json|files\.json)?$/.test(u.pathname)||/\/data\/(quran|qpc|meta)\.json$/.test(u.pathname);
  if(shell){ // الشبكة أولًا ليصلك آخر تحديث، ثم المحفوظ
    e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(SHELL).then(c=>c.put(r.mode==='navigate'?'index.html':r,cp))}return res})
      .catch(()=>caches.match(r,{ignoreSearch:true}).then(h=>h||caches.match('index.html'))));return}
  // البيانات والخطوط: المحفوظ أولًا، ثم الشبكة مع الحفظ
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(h=>h||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(DATA).then(c=>c.put(r,cp))}return res})))});
