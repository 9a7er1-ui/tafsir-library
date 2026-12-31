# فحص «الميزات المعتمدة»: يتأكد أن كل ميزة في FEATURES.md ما زالت موجودة في الكود.
# شغّله قبل أي دمج:  python3 tools/features-check.py   (يخرج برمز ١ إن نقصت ميزة)
import re,sys,os,json
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
H=open('index.html',encoding='utf-8').read();W=open('sw.js',encoding='utf-8').read()
F=lambda p:os.path.exists(p)
C=[
# --- عام
('اسم التطبيق «تبيان»',lambda:'<title>تبيان' in H and json.load(open('manifest.json',encoding='utf-8'))['name']=='تبيان'),
('أيقونة التطبيق بكل المقاسات',lambda:all(F(x) for x in ['icon.png','apple-touch-icon.png','icon-192.png','favicon.png']) and 'apple-touch-icon.png' in H),
('الأرقام الهندية في الواجهة (toAr)',lambda:'const toAr' in H or 'function toAr' in H),
('العمل بدون إنترنت: تنزيل التفاسير والمصحف',lambda:'id="dlData"' in H and 'id="dlMushaf"' in H),
('النسخة الاحتياطية والاستعادة',lambda:'id="bkNow"' in H and 'id="bkRestore"' in H),
('زر تحديث التطبيق ورقم الإصدار',lambda:'id="updNow"' in H and 'رقم الإصدار على جهازك' in H),
('مزامنة دفتري عبر GitHub',lambda:'id="ghsave"' in H or 'id="syncnow"' in H),
('منع إطفاء الشاشة (wakeLock) وخياره في إعدادات المصحف والتفسير',lambda:"navigator.wakeLock.request('screen')" in H and "chk('mfAwake'" in H and 'id="setAwake"' in H),
('أقسام إعدادات التفسير تنطوي وتنسدل',lambda:"setsec.fold" in H),
('ملء الشاشة',lambda:'id="fullScreenBtn"' in H),
# --- المصحف
('المصحف بخط المجمع QCF',lambda:'data/qpc.json' in W),
('الفهرس كاملًا: السور والأجزاء والأحزاب والأرباع والصفحات',lambda:all(x in H for x in ["'السور'","'الأجزاء'","'الأحزاب'","'الأرباع'","'الصفحات'"])),
('لوحة الفهرس واليوم والختمة والفواصل والتمييزات',lambda:all(x in H for x in ['الختمة','الفواصل','التمييزات'])),
('زر الرجوع في اللوحة يغلق بأي ضغطة',lambda:"closest('[data-x]')" in H),
('سطر الصفحة بخط رواء: اسم السورة الأولى فقط + رقم الصفحة + الجزء + رمز المصحف',lambda:'esc(sname(ss[0]))' in H and 'function rwFace' in H and '/* v144' in H),
('الضغط على اسم السورة يفتح الفهرس',lambda:'data-hd="s"' in H),
('الضغط على رقم الصفحة يظهر «الإعدادات» و«التفسير» فقط',lambda:'id="pnMenu"' in H and 'data-pm="set"' in H and 'data-pm="taf"' in H),
('الضغط تحت آخر سطر يظهر الشريط السفلي',lambda:'e.clientY>last' in H),
('الشريط العلوي للمصحف مخفي',lambda:'#rtop{display:none!important}' in H),
('مسطرة الصفحات بشكل رواء (الحبة الخضراء والفقاعة)',lambda:'id="slTag"' in H and 'id="slBub"' in H),
('عدسة البحث وزر الرجوع أسفل الصفحة بحجم ولون واحد، والرجوع ظاهر دائمًا',lambda:'id="rFind"' in H and '#rbot #rBack{display:flex!important' in H),
('تقريب كلمات الأسطر القصيرة المتوسطة',lambda:"l.classList.add('center','short')" in H and 'mline.center:not(.pg12)' in H),
('بطاقة الكلمة: المختصر والمعنى والإعراب والتصريف والقراءات',lambda:all(x in H for x in ['wordCardHTML','mkHTML','qiraatOf'])),
('ملفات المختصر الخفيفة data/x',lambda:F('data/x/002.json') and 'data/x/' in H),
('سرعة التقليب في الإعدادات',lambda:'id="mfSpeed"' in H),
('تواصل الصفحات',lambda:"chk('mfCont'" in H),
('تحريك النص آليًا',lambda:'function spAuto' in H),
# --- v153
('الختمات في أول إعدادات المصحف ولكل واحدة صفحتها',lambda:'id="mfKh"' in H and 'function switchKh' in H and 'C.page=st.page' in H),
('نافذة الإعدادات لا تنزاح يمينًا ويسارًا',lambda:'.dlg .box{overflow-x:hidden!important' in H),
# --- v152
('الختمات في النسخة الاحتياطية والمزامنة',lambda:'function khMerge' in H and 'return {kh:U.kh,khs:' in H),
('الختمات الثلاث تظهر معًا',lambda:"['hifz','tilawa','tafsir'].map(card)" in H),
('سحب المسطرة من التطبيق وفوق شريط الجهاز',lambda:"$('#rbot .slw')" in H and '#rbot,#rbot *{touch-action:none}' in H and 'safe-area-inset-bottom,0px) + 6px' in H),
('التظليل رمادي خلف النص',lambda:'.tsr{background:light-dark(#cfd0d2' in H and "Highlight(TS.r)" not in H),
('الآيباد: الشريط الجانبي لا يغطي الكلمات',lambda:'function railFit' in H and 'id="railTab"' in H),
('زر «موضع الآية»',lambda:'function ayahSpot' in H),
('ابن عثيمين: آل عمران ١٦٠ و١٧٢ في موضعهما',lambda:(lambda U:all(next(x for x in U if x['from']==a)['t'].startswith('ثم قال') and len(next(x for x in U if x['from']==a)['t'])<20000 for a in (160,172)))(json.load(open('data/s003.json',encoding='utf-8'))['src']['uthaymeen'])),
('المتشابهات وأسباب النزول لكل السور',lambda:(lambda d:len(d['mut'])>100 and len(d['asbab']['wahidi'])>70)(json.load(open('data/s002.json',encoding='utf-8')))),
# --- الختمات والمظهر
('ثلاث ختمات: التفسير والتلاوة والحفظ',lambda:"const KHN={tafsir:'التفسير',tilawa:'التلاوة',hifz:'الحفظ'}" in H and 'id="khSeg"' in H and 'const curKh=' in H),
('التلاوة والحفظ: المعنى بالضغط الطويل على الكلمة والمختصر على رمز الآية',lambda:'async function plainCardHTML' in H and 'if(khRead()){' in H),
('الشريطان شبه شفافين والسفلي أنزل',lambda:'#v-tilawa .rbar.bot,#v-tilawa .rbar.top{background:color-mix' in H),
('نافذة خيارات الآية تُغلق بأي ضغطة',lambda:'function hideAct()' in H and "if(!e.target.closest('#ract'))hideAct()" in H),
('نهاري وليلي فقط بلا خيارات ألوان الصفحة',lambda:'id="mfPg"' not in H and 'id="mfSp"' not in H and "'setPb'" not in H and "['calm','هادئ']" not in H),
('الوضع الليلي واضح (ألوان متكيّفة)',lambda:'color:light-dark(#3f6b3f,#9fc29f);width:44px' in H and '.spwh{color:light-dark(#8a0f2a' in H),
('فيديو احتياطي لعدم انطفاء الشاشة',lambda:'const NSV_SRC=' in H and 'function nsOn()' in H),
# --- الوضع الأفقي
('الآيباد الأفقي: صفحتان، صفحة+تفسير، صفحة، آية ثم مختصرها، تحريك',lambda:all("['%s',"%k in H for k in ['two','panel','one','mix','auto'])),
('الآيفون الأفقي: صفحة، صفحة+المختصر، آية ثم مختصرها، تحريك',lambda:all('data-ph="%s"'%k in H for k in ['one','panel','mix','auto'])),
('الآيفون الأفقي: الأزرار مخفية وتظهر بلمسة على المصحف',lambda:"#v-tilawa.ph-on:not(.pill-on) #phpill{display:none!important}" in H and "if(phoneOn()){$('#rbubble').classList.remove('on');$('#v-tilawa').classList.toggle('pill-on');return}" in H),
('الآيفون الأفقي: المعنى بالضغط الطويل فقط',lambda:"if(phoneOn()){if(lay()!=='one')return;" in H),
('الآيفون الأفقي مع التفسير: المختصر فقط ولا استجابة للكلمات',lambda:"if(phoneOn()||lay()==='mix')return 'mukhtasar'" in H and '#v-tilawa.ph-panel #spTabs{display:none}' in H),
('التفسير الجانبي يظهر فور التدوير',lambda:"SP.want!==key" in H),
# --- التفسير
('تقابل التفسيرين',lambda:'تقابل' in H or 'cmp' in H),
('دفتري ومختاراتي والفوائد والتدبر',lambda:'دفتري' in H),
('تلوين الحديث ودرجته وأحكامي وتصحيحاتي (من داخل التفسير)',lambda:all(x in H for x in ['function ovGrades','function ovFixes','ovOpenGrade'])),
('مقدمات السور الخاصة بالمستخدم',lambda:'intro' in H),
('تلوين الحديث مع «النبيء» (التحرير والتنوير)',lambda:"النبيء?|نبيء?" in H),
('البحث في النص: فوري، بلا رجوع للأولى، بلا تجمّد',lambda:all(x in H for x in ['function sqShow(pn)','CSS.highlights.set(\'sq\'','P._dk=dock-H;',"behavior:'instant'"]) and 'sqres' not in H),
('نقل النص إلى السورة السابقة/التالية',lambda:all(x in H for x in ['async function ovMoveSurah(dir)','data-act="mvsprev"','data-act="mvsnext"'])),
('التحرير والتنوير: كل مقطع يبدأ من عنوان آيته',lambda:__import__('json').load(open('data/s002.json',encoding='utf-8'))['src']['tahrir'][2]['t'].startswith('[٣][سُورَة الْبَقَرَة')),
('إطار الآية الحمراء ولو لآية واحدة، وإخفاء التكرار تحته',lambda:'passageHTML(D.s,x,a,TAFK.has(k))' in H and 'function dupLead(ps,s,x)' in H),
('التظليل من التطبيق نفسه على اللمس (بلا قائمة المتصفح)',lambda:'function tsSet(box,u,v)' in H and '.tsel #v-read,.tsel #v-read *{user-select:none' in H),
('الشريط السفلي لا يعلق على لمسة قديمة',lambda:"if(e.isPrimary)selectionMotion.pointers.clear()" in H),
('زر «نسخ» في شريط التظليل',lambda:'data-act="copy"' in H and 'async function copySelection()' in H),
# --- v155
('القراءات من مركز تفسير وحده في التفسير وبطاقة الكلمة واللوحة الجانبية',lambda:all(x in H for x in ['function ayahQiraat(q)','data-src="markaz"','return Q?ayahQiraat(Q[a])',"if(t==='qiraat')return await wordQiraat(s,a,i)"]) and all(F(f'data/q/{s:03d}.json.gz') for s in range(1,115))),
('تقابل التفسيرين: سهم الصعود يُكمل حتى قائمة التفاسير',lambda:"if((e.key!=='ArrowUp'&&" in H and 'pageBy(-40)' in H),
# --- v156
('تفاسيري الخاصة: الإضافة والمزامنة والبحث والمسح عند الخروج',lambda:all(x in H for x in ['async function pvImport(file)','async function pvSync()','async function pvSearch(q,max)','<h3>تفاسيري الخاصة</h3>','await pvAttach(d)',"store.set('tl.sb.sess',null);pvWipe()"])),
('التفاسير الخاصة ليست في المستودع',lambda:not any(b'"fmt":"tibyan-private' in open(os.path.join(r,f),'rb').read(300) for r,_,fs in os.walk('.') if '.git' not in r.split(os.sep) for f in fs)),
('مساحة القراءة: الصف العلوي يختفي عند النزول في التقابل والآيفون (v172)',lambda:all(x in H for x in ['body.hdhid:has(#v-read.on) header.top{','const phOne=()=>',"B.classList.toggle('hdhid',hide&&out)",'.stbar.stbar.bare{'])),
('شريطا التقابل يظهران معًا، وكل عمود يتحرك وحده (v173)',lambda:all(x in H for x in ['.panes.two.fit:not(.dk) .phd{position:sticky','.panes.two.fit:not(.dk) .ptitle{position:sticky','if(sel&&sel.scrollTop>1){e.preventDefault();sel.scrollTop-=40;return}'])),
('الإعدادات في الشريط العنابي، والزر السفلي للتفسير المفتوح من المصحف (v173)',lambda:'body:not(.tilawa) #tafSet{display:none!important}' in H and 'id="tafSet"' in H and 'id="gear"' in H),
('السهم يصعد بالعمود المقروء ويبقى الآخر في موضعه (v172)',lambda:'const cols=()=>{' in H and 'if(ps.every(p=>p.scrollTop<=1))PSEL=null}syncSel()}' in H and 'body:has(#v-read.on) #upBtn{display:flex}' in H),
('التفسير المقسّم في كل الأجهزة والمقابلة: الصفحة كلها للتفسير عند النزول (v169، v172)',lambda:"V.classList.toggle('mhfree',mx)" in H and '.panes.two .mhbar{position:relative;top:0}' in H and 'body #v-read.mhfull.mhfree .mhbar{position:relative;top:0}' in H and '#v-read.mhfull>.ayahbar:not(:first-child){display:none}' in H and 'id="pasteBtn"' in H),
('السورة ورقم الآية بين القوسين بحجم رقم الحاشية (v168)',lambda:'.ayr{font-size:.6em;line-height:0}' in H and 'return ayCit(paneRaw(k))' in H),
('رقم الحاشية أصغر من النص (٦٠٪) ومرفوع قليلًا (v167)',lambda:'.txt .fnm{position:relative;top:-.5em;font-size:.6em;line-height:0;' in H),
('العودة إلى المكان نفسه عند فتح التطبيق: الصفحة أو التفسير بسطره وقسمه (v166)',lambda:all(x in H for x in ['async function atBack()','setTimeout(atBack,60)','function atSave()',"window.addEventListener('pagehide',atSave)",'o.mh=[MH.m,MH.sec]'])),
('منع القفل يُطلب من جديد فورًا إن أوقفه الجهاز (v166)',lambda:"x.addEventListener('release'" in H and 'setTimeout(wake,' in H),
('الملف الخاص المضاف أثناء عمل آخر ينتظر ولا يُتجاهل (v165)',lambda:'if(pvBusy){toast(' in H and 'while(pvBusy)await' in H),
('المائدة ٥٢: «دَآئِرَةٌ» كلمة واحدة، ومعاني كلماتها في مواضعها (v164)',lambda:'رَ ةٌ' not in open('data/quran.json',encoding='utf-8').read() and [x['pos'] for x in json.load(open('data/m/005.json',encoding='utf-8')) if x['a']==52][11:13]==[[12,12],[13,13]]),
('هود ١٣: «ٱفْتَرَىٰهُ» بالرسم العثماني في كل المواضع (v176)',lambda:all('افْتَرَاهُ ۖ قُلْ فَأْتُوا۟' not in open(f,encoding='utf-8').read() for f in ['data/quran.json','data/s002.json','data/s010.json','data/s011.json']) and 'ٱفْتَرَىٰهُ' in json.load(open('data/quran.json',encoding='utf-8'))['text']['11:13']),
('أول فتح يبدأ بابن كثير، وفهرس البحث لا يُحمَّل إلا عند البحث (v176)',lambda:"src:['kathir','tabari']" in H and 'const sidxWarm=' in H and 'setTimeout(()=>{try{loadSidx()' not in H),
('البحث في القرآن بالإملاء المعتاد، وتلوين الكلمة المطابقة وحدها (v177)',lambda:all(x in H for x in ['const QK=t=>','const QKt=t=>','QKT[k].includes(kq)','function hl(text,q){const c=hlTok(text,q)'])),
('عبس ٢٥: «أَنَّا» بالهمزة (v157)',lambda:'"80:25":"\u0623' in open('data/quran.json',encoding='utf-8').read()),
# --- v158
('الحواشي عند أرقامها: السهم على اللابتوب والضغط على اللمس، وفي البحث',lambda:all(x in H for x in ['function fnSplit(raw)','function fnLink(ps,blocks)','function fnLate(prev,next)','function fnOpen(m,pin)',"e.pointerType!=='mouse'||e.buttons",'template class="fns"','const fr=fnHits(pn,q)']) and "fn=loc?fnPrep(raw,source,x):null" in H),
('رقم الحاشية لا يُخرج الكلمة عن السطر في سفاري (v159)',lambda:'replace(FN_UNIT,' in H and '.txt .fnw{display:inline-block' in H),
# --- v160
('التفسير الخاص المقسّم: الأقسام بترتيبها، وملء النافذة',lambda:all(x in H for x in ['function mhBody(k,x)','#v-read.mhfull','if(x.p)return mhBody(k,x)']) and re.findall(r"^(?:const MHS=\[| )\['(\w)','",H,re.M)==list('gmtsrlbiqn')),
('التفسير الخاص المقسّم: الحواشي والفوائد إلى دفتري، والبحث في قسم، ومقدمات السورة، والمقارنة لغير الجوال',lambda:all(x in H for x in ['mhPop(d,m)','class="mhfn"','function mhSend(','function mhFind(k)','const mhNo2='])),
('التقابل: يبدأ من إطار الآية المختارة تمامًا، ولا نص فوق أسماء التفاسير (v175)',lambda:'async function mhAim(go)' in H and 'mhAim(go)}' in H and '.phd{position:sticky;top:-4px' in H),
('التفسير المقسّم: البحث آخر شريط الأقسام، ومقدمات السورة عند الآية الأولى (v174)',lambda:'class="mhs" data-mhf data-n="البحث"' in H and '#v-read.mhfull>#atext,' not in H and '#v-read.mhfull>#sintro' not in H),
('التفسير الخاص المقسّم: التظليل للعناوين وحدها، لا للشرح (v161)',lambda:'.mhx .txt p.mhv,.mhx .txt p.sh{background:' in H and 'mhcur' not in H),
('شريط الأقسام لا يخرج عن شاشة الآيفون (v162)',lambda:'.mhsecs:has(.mhs:nth-child(7)) .mhs{min-width:28px' in H),
('التفسير الخاص المقسّم: بنرات ما قبل الآيات فوق إطارها (v163)',lambda:all(x in H for x in ['const mhPreH=',"sec==='t'&&(!aya||aya===z.from)?mhPreH(k,z):''",'.mhpre>summary{'])),
('شكل شريط الأقسام ولونه في إعدادات التفسير (v161)',lambda:'id="setMhb"' in H and 'id="setMhc"' in H and 'function mhSetOpt(' in H),
# --- v178
('التفسير المقسّم: «الآية | المقطع | السورة» وآخر خيار استعمله القارئ (v178)',lambda:all(x in H for x in ["[['aya','الآية'],['seg','المقطع'],['all','السورة']]","store.set('tl.mhm',d.mhm)",'function mhPick(x,us,sec,a)','للمقطع كله']) and 'المفصّل</button>' not in H),
('التفسير المقسّم: الانتقال إلى آية أخرى يفتح قسم التفسير (v178)',lambda:"if(!MH.want)MH.sec='t'}" in H),
('السحب: بين أقسام المقسّم، وبين الآيات في غيره (v178)',lambda:'swGo(d,pn)' in H and 'function mhSwitch(pn,sec)' in H),
('الحاشية تفتح التفسير المحال إليه ثم ترجع إلى السطر نفسه (v178)',lambda:all(x in H for x in ['const MHBK=','data-bk="${k}"','async function mhReturn()','id="mhBk"'])),
('التفسير المقسّم أول القائمة بعلامته، ونص كل آية معها (v178)',lambda:'.chip.mhk' in H and 'function mhFixV(x,us,s)' in H),
# --- v170
('القرّاء: قسم الإدارة والرمز والإيقاف واختيار التفاسير',lambda:all(x in H for x in ['id="rdSec"','function rdForm(r)','function rdShow(name,code)','id="rdNewC"','id="rdDel"'])),
('القرّاء: الدخول بالرمز ومخزن مستقل ودفتر مستقل',lambda:all(x in H for x in ["RP=RD?'rd.':''",'function rdGate(msg,stop)','async function rdSync()',"'tibyan-private-r'"]) and os.path.exists('manifest-r.json')),
('القرّاء: أيقونة الشاشة الرئيسية تفتح نسخة القارئ (v171)',lambda:'function rdAsk()' in H and "g('rd.on')" in H),
('القرّاء: المصدر مع كل نسخ، ولا تعديل للنص، والمخفي لا يظهر',lambda:all(x in H for x in ['function rdSrc(o)',"document.addEventListener('copy'",'if(RD)loc=null;','if(RDHID.has(k))return;'])),
# --- v179
('المقسّم: الآية بعد المناسبة لا تُحذف، والآية المفسَّرة مظللة، والمناسبة مع آيتها (v179)',lambda:'function mhFixA(x,us,s)' in H and 'mhcut' not in H and 'return mhFixA(x,mhFixV(x,out,s),s)' in H),
('المقسّم: ترقيم «الآية» مستقل يبدأ من ١ (v179)',lambda:'toAr(++nr)' in H and '.mhno::before' in H),
('السحب بلا حركة للنص، وفتح القسم بلا رجفة (v179)',lambda:'function mhY(pn,p)' in H and 'function swIn(' not in H and 'if(ax===2)ok=false' in H),
# --- v180
('المقسّم: الآية الموصولة بما بعدها تظهر التالية أسفلها، والتفسير بعد سبب النزول في قسمه (v180)',lambda:'mhnx' in H and H.count('mhFixS(')==4),
# --- v181
('إطار الآية الواحدة في الوسط، وبلونه في المقسّم، وإخفاء إطار المقطع في «السورة»، والآية الكبيرة أعلى الصفحة (v181)',lambda:'.pane .passage.one{text-align:center' in H and '.mhx .passage.one{color' in H and '!all?mhFrame(z,aya)' in H),
('المقسّم: الآية الكبيرة تتبع الآية المختارة (v182)',lambda:'function bigAyah(' in H and H.count('hdGo(')>=4),
# --- v183
('المقسّم: إحالات الحواشي بأزرار، والحروف المقطعة كاملة (v183)',lambda:all(x in H for x in ['const MHRF={','function mhFixR(x,s)','async function mhLet(','async function mhJump(','اذهب إليها'])),
('موضع القراءة: الرجوع والتدوير والانتقال بين المفسرين (v183)',lambda:all(x in H for x in ['details:not([open])','function tafLeave(','function tafTrack(','aft?.()'])),
]
# ما حُذف عمدًا بطلبه — يجب ألا يعود
GONE=[
('قراءات الموسوعة القرآنية والنشر',lambda:'D.src.nashr' not in H and 'd.src.nashr' not in H and 'النشر في القراءات العشر' not in H),
('قسم الأحاديث في الإعدادات',lambda:'الأحاديث: درجة الحديث وتصحيحاتي' not in H),
('الإعراب الآلي Treebank',lambda:'Treebank' not in H),
('سطر السورة والآيات في التفسير المقسّم (v174)',lambda:'class="mhnav"' not in H and 'data-mhg' not in H),
('زر «المزيد» ونافذته',lambda:'id="moreBtn"' not in H),
]
bad=0
for n,f in C:
    try:ok=bool(f())
    except Exception as e:ok=False
    print(('✓ ' if ok else '✗ ناقصة: ')+n);bad+=not ok
for n,f in GONE:
    ok=bool(f());print(('✓ محذوفة كما طُلب: ' if ok else '✗ عادت وهي محذوفة بطلبه: ')+n);bad+=not ok
print('PASS' if not bad else f'FAIL ({bad})');sys.exit(1 if bad else 0)
