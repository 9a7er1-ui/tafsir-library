# فحص المصحف قبل أي رفع: python3 tools/mushaf-check.py  (يتطلب: python3 -m http.server 8765)
from playwright.sync_api import sync_playwright
need=['#rExit','#rPanel','#rSearch','#rSet','#rBack','#rSaveQ','#rttl','#phpill','#lrail','#sidep']
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},service_workers='block')
    pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('tl.state',JSON.stringify({s:2,a:255,src:['saadi'],cmp:False,tmode:'tilawa',tafOpen:False}).replace('False','false'))")
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('#tabs [data-v=tilawa]').click()");pg.wait_for_timeout(3000)
    bad=[s for s in need if not pg.query_selector(s)]
    w=pg.evaluate("document.querySelectorAll('#rstage .mw').length")
    pg.mouse.click(*pg.evaluate("(()=>{const r=document.querySelectorAll('#rstage .mw')[1].getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"));pg.wait_for_timeout(1500)
    tabs=pg.evaluate("document.querySelectorAll('#rbubble .wmenu button').length")
    pg.evaluate("pageStep(1)");pg.wait_for_timeout(1500)
    ok=not bad and w>20 and tabs==5 and not errs
    print('missing:',bad,'words:',w,'wordtabs:',tabs,'errors:',errs);print('PASS' if ok else 'FAIL');raise SystemExit(0 if ok else 1)
