from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for g in ('blockpung',):
        for w,h in ((390,844),(360,640)):
            pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=2); er=[]; ext=[]
            pg.on('pageerror',lambda e:er.append(str(e))); pg.on('requestfailed',lambda r:ext.append(r.url[:60]))
            pg.goto(f'http://localhost:8124/t_{g}/',wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
            lb=lambda:[x.replace('\n',' ') for x in pg.locator('.je-ov.on .je-btn').all_inner_texts()]
            home=lb(); pg.screenshot(path=f's_{g}{w}.png')
            vis=[t for t in pg.locator('.je-ov.on button:visible, .je-ov.on a:visible').all_inner_texts()]
            s=([x for x in home if '시작' in x or '도전' in x] or [None])[-1]
            if s: pg.locator('.je-ov.on .je-btn',has_text=s).last.click()
            else: pg.mouse.click(w/2,h*0.692 if h==844 else h*0.7)
            pg.wait_for_timeout(1500); pg.screenshot(path=f'p_{g}{w}.png')
            pg.evaluate("()=>{const F=JE.kit._F;F&&F.fail&&F.fail()}")
            for _ in range(110):
                pg.wait_for_timeout(1000); f=lb()
                if f: break
            x=pg.locator('.je-ov.on .je-btn',has_text='결과 보기'); x.count() and x.first.click(); pg.wait_for_timeout(1500); r=lb(); pg.screenshot(path=f'r_{g}{w}.png')
            pg.evaluate("()=>{JE.store.set('rv',{n:9,best:5,asked:0,at:0});JE.kit.meta.maybeReview(99);JE.kit.meta.share()}"); pg.wait_for_timeout(3200)
            c=pg.evaluate('window.__calls'); txt=pg.inner_text('body')
            print(g,w,'홈',vis,'실패',f,'결과',r,'글',[k[1]['message'] for k in c if k[0]=='sendMessage'],'리뷰',sum(k[0]=='review' for k in c),'기록',[k[1]['log_name'] for k in c if k[0]=='log'],'광고글',('광고' in txt),'오류',er); pg.close()
    b.close()
