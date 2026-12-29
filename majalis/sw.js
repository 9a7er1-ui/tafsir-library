// كل ملفات التطبيق تُخزَّن معًا، فإما نسخة كاملة أو تبقى السابقة.
const V='majalis-app-2'
const FILES=['cloud.mjs','config.mjs','db.mjs','evening.svg','favicon.svg','font/NotoNaskhArabic-Bold.ttf','font/NotoNaskhArabic-Regular.ttf','font/NotoSansArabic-Bold.ttf','font/NotoSansArabic-Regular.ttf','grain.svg','icon.png','icons.mjs','index.html','keep.mjs','jszip.js','library.mjs','main.mjs','majalis.css','manifest.webmanifest','pdf-lib.js','pdf/pdf.min.mjs','pdf/pdf.worker.min.mjs','pdf/standard_fonts/FoxitDingbats.pfb','pdf/standard_fonts/FoxitFixed.pfb','pdf/standard_fonts/FoxitFixedBold.pfb','pdf/standard_fonts/FoxitFixedBoldItalic.pfb','pdf/standard_fonts/FoxitFixedItalic.pfb','pdf/standard_fonts/FoxitSerif.pfb','pdf/standard_fonts/FoxitSerifBold.pfb','pdf/standard_fonts/FoxitSerifBoldItalic.pfb','pdf/standard_fonts/FoxitSerifItalic.pfb','pdf/standard_fonts/FoxitSymbol.pfb','pdf/standard_fonts/LiberationSans-Bold.ttf','pdf/standard_fonts/LiberationSans-BoldItalic.ttf','pdf/standard_fonts/LiberationSans-Italic.ttf','pdf/standard_fonts/LiberationSans-Regular.ttf','pdf/wasm/jbig2.wasm','pdf/wasm/openjpeg.wasm','pdf/wasm/openjpeg_nowasm_fallback.js','pdf/wasm/qcms_bg.wasm','reader.mjs','render.mjs','ui.mjs']
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'}))))))
// إن مُسح شيء من النسخة المحفوظة يُعاد تنزيله؛ الجواب true إذا كانت كاملة.
const heal=async()=>{const c=await caches.open(V),miss=[];for(const f of FILES)if(!await c.match(f))miss.push(f);if(miss.length)await c.addAll(miss.map(f=>new Request(f,{cache:'reload'})));return true}
self.addEventListener('message',e=>{if(e.data==='go')self.skipWaiting();if(e.data==='heal')e.waitUntil(heal().catch(()=>false).then(r=>e.ports[0]?.postMessage(r)))})
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('majalis-app-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())))
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin||!u.href.startsWith(registration.scope))return
 e.respondWith(caches.open(V).then(c=>c.match(e.request.mode==='navigate'?'index.html':e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))
})
