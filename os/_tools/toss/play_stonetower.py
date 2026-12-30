from playwright.sync_api import sync_playwright
import random
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in ((390,844),(360,640)):
        pg=b.new_page(viewport={'width':w,'height':h}); er=[]; ext=[]
        pg.on('pageerror',lambda e:er.append(str(e)[:120])); pg.on('request',lambda r:ext.append(r.url[:50]) if 'localhost' not in r.url and not r.url.startswith(('data:','blob:')) else None)
        pg.goto('http://localhost:8124/t_stonetower/',wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        lb=lambda:[x.replace('\n',' ') for x in pg.locator('.je-ov.on .je-btn:visible').all_inner_texts()]
        pg.locator('.je-ov.on .je-btn',has_text='쌓기 시작').click(); pg.wait_for_timeout(1200)
        seen=[]; random.seed(3)
        for i in range(170):
            f=lb()
            if f:
                if f not in seen: seen.append(f); pg.screenshot(path=f'x{w}_{len(seen)}.png')
                t=next((x for x in f if '결과 보기' in x or '그만' in x),None)
                if t: pg.locator('.je-ov.on .je-btn',has_text=t[:5]).first.click(); pg.wait_for_timeout(2500); r=lb(); seen.append(r); pg.screenshot(path=f'x{w}_r.png'); break
                pg.locator('.je-ov.on .je-btn:visible').first.click()
            else: pg.mouse.click(w/2,h*.6)
            pg.wait_for_timeout(random.choice([300,450,600]))
        pg.wait_for_timeout(1500); c=pg.evaluate('window.__calls')
        print(w,'창',seen,'\n 기록',[(k[1]['log_name'],k[1]['params']) for k in c if k[0]=='log'],'점수판',[k[1] for k in c if k[0]=='score'],'오류',er,'외부',sorted(set(ext)),'광고글','광고' in pg.inner_text('body')); pg.close()
    b.close()
