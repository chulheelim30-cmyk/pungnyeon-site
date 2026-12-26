from playwright.sync_api import sync_playwright
import random
random.seed(3)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in ((390,844),(360,640)):
        cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2); pg=cx.new_page(); er=[]
        pg.on('pageerror',lambda e:er.append(str(e)))
        pg.goto('http://localhost:8124/t_dessert/',wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        btn=lambda t: pg.locator('.je-ov.on .je-btn',has_text=t)
        labels=lambda: [x.replace('\n',' ') for x in pg.locator('.je-ov.on .je-btn').all_inner_texts()]
        calls=lambda n:[c for c in pg.evaluate('window.__calls') if c[0]==n]
        def nopr():
            for _ in range(3):
                o=pg.locator('.pr-ov.on')
                if not o.count(): return
                print('  랭킹 창', o.first.locator('button').all_inner_texts()); o.first.locator('button').last.click(); pg.wait_for_timeout(500)
        G=lambda k: pg.evaluate('k=>__t.G[k]',k)
        print('==',w,'홈',labels())
        btn('최고 점수 도전').click(); pg.wait_for_timeout(900)
        def tool(): pg.evaluate("()=>{}"); y=pg.evaluate('__t.L.toolY'); pg.mouse.click(w/2,y); pg.wait_for_timeout(500)
        # 1) 포크 0개일 때 창 3단계
        for step in range(3):
            pg.evaluate("__t.G.mallet=0;__t.G.busy=false"); tool(); ls=labels()
            print(' 포크 창',step+1,ls, [t.replace('\n',' ') for t in pg.locator('.je-ov.on .je-card p').all_inner_texts()])
            if step==0: pg.screenshot(path=f'fork{w}.png')
            if not ls: print('  토스트',pg.locator('.je-toast').all_inner_texts()); break
            btn(ls[0]).first.click(); pg.wait_for_timeout(600); print('  포크 수',G('mallet'),'busy',G('busy'))
        def finish():
            for i in range(60):
                if pg.locator('.je-ov.on').count(): return True
                pg.evaluate("()=>{const{G,mk,ROWS,COLS}=__t;if(G.busy)return;for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++)if(r>0)G.g[r][c]=mk(7+((r*2+c)%5));G.score+=1500}")
                L=pg.evaluate('({x:__t.L.bx,c:__t.L.cs,y:__t.L.by})')
                pg.mouse.click(L['x']+L['c']*(i%5+.5),L['y']+L['c']*2); pg.wait_for_timeout(900)
            return False
        for g in range(4):
            assert finish(),'끝나지 않음'
            pg.wait_for_timeout(400); nopr(); ls=labels()
            if g==0: print(' 실패 창',ls)
            btn('결과 보기').first.click(); pg.wait_for_timeout(3000); nopr(); ls=labels(); print(' 결과',g+1,ls)
            if g==0:
                pg.evaluate("localStorage.removeItem('x');JE.store.set('tsDay','')")
                btn('한 판 더').first.click(); pg.wait_for_timeout(900); continue
            br=pg.locator('.je-ov.on .pk-brag'); print('  큰 단추',br.inner_text())
            if '포크' in br.inner_text():
                pg.screenshot(path=f'over{w}.png'); br.click(force=True); pg.wait_for_timeout(1500); print('  공유 뒤',br.inner_text()); pg.screenshot(path=f'shared{w}.png')
                btn('한 판 더').first.click(); pg.wait_for_timeout(900); print('  다음 판 시작 포크',G('mallet')); continue
            btn('한 판 더').first.click(); pg.wait_for_timeout(900); print('  시작 포크',G('mallet'))
        pg.evaluate("JE.kit.meta.share()"); pg.wait_for_timeout(700)
        print(' 기록',[(c[1]['log_name'],c[1]['params']) for c in calls('log')])
        print(' 보낸 글',[c[1]['message'] for c in calls('sendMessage')],'리뷰',len(calls('review')),'점수',len(calls('score')),'오류',er)
        cx.close()
    b.close()
