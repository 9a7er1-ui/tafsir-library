const {run,ok,open,add,num,first,js,touch,recs,D}=require('./k');run('قراءة',async b=>{const p=await open(b);await add(p,'شرح الفقه',['l0.pdf','l1.pdf','l2.pdf']);ok('كتاب متجدد بثلاثة دروس',(await recs(p)).find(r=>r.kind==='book').lessons.length===3);
await first(p);ok('فتح',await num(p)==='١ / ١٢',await num(p));
await touch(p,[{x:250,y:600},{x:600,y:600}]);ok('سحب لليمين يتقدم',await num(p)==='٢ / ١٢',await num(p));await touch(p,[{x:2,y:600},{x:500,y:600}]);ok('سحب من الحافة',await num(p)==='٣ / ١٢');await touch(p,[{x:818,y:600},{x:300,y:600}]);ok('رجوع',await num(p)==='٢ / ١٢');
await touch(p,[{x:500,y:400}],{hold:700});ok('قائمة السطر تبقى بعد رفع الإصبع',await p.evaluate(()=>document.querySelector('dialog').open&&document.querySelector('dialog').innerText.includes('حفظ فائدة')));
await p.locator('dialog [data-a=b]').click();await p.fill('#content','فائدة: «إنما الأعمال بالنيات»');await p.locator('[data-a=snap]').click();await p.locator('dialog [data-a=keep]').click();await p.waitForTimeout(400);ok('فائدة بصورة الموضع',(await recs(p)).some(r=>r.kind==='note'&&r.fav&&r.image));
await p.locator('.pin').click();ok('الحاشية تظهر',await p.locator('.noteText').isVisible());await p.waitForTimeout(300);await p.screenshot({path:D+'/n1.png'});await p.locator('.pin').click();ok('وتختفي',!(await p.locator('#bubble').isVisible()));
// تظليل وتراجع
await js(p,'pen');await touch(p,[{x:700,y:300},{x:300,y:303}]);let ink=async()=>(await recs(p)).find(r=>r.kind==='ink')?.strokes.length||0;ok('تظليل',await ink()===1);await js(p,'undo');ok('تراجع',await ink()===0);await js(p,'redo');ok('إعادة',await ink()===1);await js(p,'t-rub');await touch(p,[{x:500,y:260},{x:500,y:340}],{steps:12});ok('ممحاة',await ink()===0);await js(p,'undo');await js(p,'inkend');
// ضغطتان للتكبير
await js(p,'zoomin');await p.waitForTimeout(300);const w=await p.evaluate(()=>document.querySelector('.sheet').offsetWidth);await js(p,'leave');await p.waitForSelector('.library');await p.locator('[data-a=resume]').click();await p.waitForSelector('.sheet canvas');ok('التكبير محفوظ للكتاب',w===await p.evaluate(()=>document.querySelector('.sheet').offsetWidth)&&w>820,w);await js(p,'zoomout');await p.waitForTimeout(300);
// انتقال ورجوع
await p.evaluate(()=>{const r=document.querySelector('#range');r.value=9;r.dispatchEvent(new Event('change'))});await p.waitForTimeout(400);ok('انتقال بعيد',await num(p)==='١٠ / ١٢');await p.locator('#return').click();await p.waitForTimeout(400);ok('رجوع بلمسة',await num(p)==='٢ / ١٢',await num(p));
// بحث
await js(p,'find');await p.fill('#q','العالمين');await p.waitForSelector('[data-r]');ok('بحث عربي',await p.locator('[data-r]').count()===12,await p.locator('#qs').innerText());await p.locator('[data-r]').nth(5).click();await p.waitForTimeout(700);ok('تظليل النتيجة',await p.locator('.hit').count()>0,await num(p));
// أغلق فجأة
await p.keyboard.press('ArrowLeft');await p.waitForTimeout(250);const a=await num(p);const c=p.context();await p.close();const q=await c.newPage();await q.goto(require('./k').U);await q.waitForSelector('.sheet canvas');ok('إغلاق مفاجئ',await num(q)===a,a);
// زر الرجوع في المتصفح
await q.evaluate(()=>history.back());await q.waitForTimeout(500);ok('إيماءة الرجوع لا تُخرج',await num(q)===a);
for(const [m,sh] of [['crop','auto'],['theme','dark'],['turn','c']]){await js(q,'opts');await q.locator(`dialog [data-${m}="${sh}"]`).click();await q.waitForTimeout(600);await q.locator('dialog [data-a=close]').click()}
await q.waitForTimeout(500);ok('تمرير متصل',await q.locator('.slot .sheet').count()>=1,await num(q));await q.evaluate(()=>document.querySelector('#stage').scrollBy(0,2600));await q.waitForTimeout(900);const n2=await num(q);ok('التمرير يغيّر الصفحة',n2!==a,n2);await q.screenshot({path:D+'/flow.png'});await q.reload();await q.waitForSelector('.sheet canvas');await q.waitForTimeout(500);ok('الموضع بعد إعادة الفتح في المتصل',await num(q)===n2,await num(q));
})
