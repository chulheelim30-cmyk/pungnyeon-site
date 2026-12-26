from playwright.sync_api import sync_playwright
import time
O='/home/claude/en/ts_'
SAFE={'가로':(844,390,{'top':0,'bottom':21,'left':47,'right':47}),'작은가로':(640,360,None),'세로':(390,844,{'top':47,'bottom':34,'left':0,'right':0})}
with sync_playwright() as p:
    b=p.chromium.launch()
    for nm,(w,h,sf) in SAFE.items():
        cx=b.new_context(viewport={'width':w,'height':h},locale='ko-KR',has_touch=True); pg=cx.new_page(); er=[]; net=[]
        pg.on('pageerror',lambda e:er.append(str(e)[:200])); pg.on('request',lambda r:net.append(r.url[:70]) if not r.url.startswith(('http://localhost','data:','blob:')) else 0)
        if sf: pg.add_init_script('window.__fakeSafe=%s'%str(sf))
        t=time.time(); pg.goto('http://localhost:8152/t_adv/',wait_until='domcontentloaded'); pg.wait_for_function("window.__G&&document.getElementById('go')"); t1=time.time()-t
        J=pg.evaluate; txt=lambda: J("()=>[...document.querySelectorAll('.ov:not([hidden]),#pz.on')].map(e=>e.id+': '+e.innerText.replace(/\\s+/g,' ')).join(' || ')"); C=lambda n: len([1 for c in J('window.__calls') if c[0]==n])
        pg.wait_for_timeout(1500); print('==',nm,'첫 화면 %.1f초'%t1,'|',txt()); pg.screenshot(path=O+nm+'0.png')
        J("window.__back()"); print(' 홈 뒤로가기:',txt()[-60:]); pg.screenshot(path=O+nm+'bye.png'); J("document.getElementById('bye-no').click()")
        for i in ('fdex-btn','deco-btn'): J("i=>document.getElementById(i).click()",i); pg.wait_for_timeout(300); a=txt()[:110]; J("window.__back()"); print(' 창',i,a,'→ 닫힘', J("[...document.querySelectorAll('.ov')].filter(e=>!e.hidden).map(e=>e.id).join()"))
        J("document.getElementById('rank-btn').click()"); print(' 점수판',C('openLeaderboard'),'가로 요청',C('orient'))
        J("document.getElementById('go').click()"); pg.wait_for_timeout(1500)
        J("window.__back()"); pg.wait_for_timeout(300); print(' 달리는 중 뒤로가기:',txt()); pg.screenshot(path=O+nm+'pause.png'); J("window.__back()"); pg.wait_for_timeout(300)
        # 보스: 10·50단계 이야기 없이 넘어가는지
        for prog in (9,49):
            J("n=>{localStorage.setItem('pa2_prog',n);__start()}",prog); pg.wait_for_timeout(500)
            J("()=>{__startBoss();window.__iv=setInterval(()=>{const G=__G;G.hp=3;G.food=90;__PL.hurt=2;if(!document.getElementById('pick').hidden)document.querySelector('#pick-grid .pc')?.click();if(G.boss&&G.boss.hp>0&&G.boss.in>=1)G.boss.hp=.001},100)}")
            st=[];
            for _ in range(28):
                pg.wait_for_timeout(500); x=J("[__G.state,document.getElementById('op').hidden,localStorage.getItem('pa2_prog'),__G.bannerTxt]")
                if not st or st[-1]!=x: st.append(x)
            J("clearInterval(__iv)"); print(' 보스',prog+1,'단계:',st[-3:],'이야기 화면 뜸',any(s[0]=='story' or not s[1] for s in st))
        if nm=='가로': pg.screenshot(path=O+'after50.png')
        # 죽고 이어 달리기 1번, 두 번째는 결과
        for g in range(6):
            J("__start()"); pg.wait_for_timeout(300); J("n=>{__G.bonus=(__G.bonus||0)+n*1000}",g+1)
            kill="()=>{const G=__G;G.fever=0;G.rest=0;G.boss=null;G.nap=0;G.food=0;G.hp=0;}"
            J(kill)
            for _ in range(12):
                pg.wait_for_timeout(500); J("()=>{if(__G.state==='play'){__G.food=0}}"); s=J("__G.state")
                if s!='play': break
            pg.wait_for_timeout(1100)
            if g==0: print(' 지침:',s,txt()); pg.screenshot(path=O+nm+'rv.png')
            if J("!document.getElementById('revive').hidden"): J("document.getElementById('rv-yes').click()"); pg.wait_for_timeout(300)
            if g==0: print(' 이어 달리기 뒤',J("__G.state"))
            for _ in range(16):
                J("()=>{const G=__G;if(G.state==='play'){__PL.hurt=0;G.fever=0;G.rest=0;G.food=0;G.nap=0}}"); pg.wait_for_timeout(400)
                if J("!document.getElementById('over').hidden"): break
            if g==0: pg.wait_for_timeout(500); print(' 결과:',txt()); pg.screenshot(path=O+nm+'over.png'); J("document.getElementById('ov-share').click()"); pg.wait_for_timeout(300)
        pg.wait_for_timeout(2000); c=J('window.__calls')
        print(' 공유 글',[x[1]['message'] for x in c if x[0]=='sendMessage'],'리뷰',C('review'),'기록',[x[1]['log_name'] for x in c if x[0]=='log'],'점수 제출',C('score'))
        print(' 화면 글',J("[...document.querySelectorAll('body *')].filter(e=>!/SCRIPT|STYLE/.test(e.tagName)&&!e.children.length&&/광고|초대|닉네임|이야기|홈페이지|에필로그/.test(e.textContent)).map(e=>e.id+':'+e.textContent.slice(0,40))"),'밖으로 나간 통신',net,'오류',er)
        J("window.__back()"); J("window.__back()"); J("document.getElementById('bye-yes').click()"); pg.wait_for_timeout(200); print(' 끝내기 호출',C('close')); cx.close()
    b.close()
