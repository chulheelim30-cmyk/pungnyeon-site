from playwright.sync_api import sync_playwright
import sys
SDK=open('sdk.js').read(); fails=[]
G4=('blockpung','dessertpung','stonetower','hapchyeoten')
def ck(n,c,x=''):
    print(('  통과 ' if c else '  ★실패 ')+n,x if not c else ''); 
    if not c: fails.append(n)
with sync_playwright() as p:
    b=p.chromium.launch()
    def op(tag,g,m='ok'):
        c=b.new_context(viewport={'width':360,'height':640}); pg=c.new_page(); pg.er=[]; pg.on('pageerror',lambda e:pg.er.append(str(e)[:150]))
        c.route(lambda u:'localhost' not in u and 'h5sdk' not in u,lambda r:r.abort())
        pg.goto(f'http://localhost:8177/w/{tag}/{g}/index.html?m={m}',wait_until='domcontentloaded'); pg.wait_for_timeout(2500); pg.evaluate("document.querySelectorAll('.je-ov.on').forEach(e=>e.remove())"); pg.evaluate("(()=>{const h=document.getElementById('bp-home');h&&h.remove();__x.start()})()"); pg.wait_for_timeout(700); return pg
    ad=lambda pg:pg.locator('.je-ov.on .je-btn.ad')
    txt=lambda pg:' '.join(pg.locator('.je-ov.on').all_inner_texts()).replace('\n',' ')
    def fail(pg):
        pg.evaluate('__x.fail()')
        for _ in range(12):
            pg.wait_for_timeout(400)
            if pg.locator('.je-ov.on .je-btn').count(): break
    for g in G4:
        print('##',g)
        pg=op('tno',g); fail(pg); t=txt(pg); ck('ID 없음: 이어하기 단추 있고 광고 글 없음',ad(pg).count()==1 and '광고' not in t,t)
        pg.screenshot(path=f'tno_{g}.png'); ad(pg).click(); pg.wait_for_timeout(900); ck('ID 없음: 바로 이어짐',pg.evaluate('__x.G.state')=='play' if g!='dessertpung' else pg.evaluate('__x.F.state')=='play')
        fail(pg); ck('ID 없음: 두 번째는 단추 없음',ad(pg).count()==0,txt(pg)); ck('ID 없음: 광고 호출 0, 전면 차례 아님',pg.evaluate("__calls.filter(x=>x[0]==='show'||x[0]==='load').length===0 && !__AIT__.interDue()")); ck('오류 없음',not pg.er,pg.er); pg.context.close()
        pg=op('tid',g); 
        ck('판 수 1판에 1번만',pg.evaluate("localStorage.getItem('pk_ad_plays')")=='1',pg.evaluate("localStorage.getItem('pk_ad_plays')"))
        for k in range(3):
            fail(pg); t=txt(pg)
            if k==0: pg.screenshot(path=f'tid_{g}.png'); ck('ID 있음: 광고 보고 글·남은 횟수','광고' in t and '3' in t,t)
            ad(pg).click(); pg.wait_for_timeout(400); busy=pg.locator('#pk-adwait').count(); pg.wait_for_timeout(5200)
            ck(f'ID 있음: {k+1}번째 광고 보고 이어짐(확인 뒤 지급)',busy==1 and pg.evaluate("(__x.F||__x.G).state")=='play' and pg.locator('#pk-adwait').count()==0,(busy,pg.evaluate("(__x.F||__x.G).state"),txt(pg)))
        fail(pg); ck('ID 있음: 네 번째는 단추 없음',ad(pg).count()==0,txt(pg)); r=pg.evaluate("__calls.filter(x=>x[0]==='show').map(x=>x[1])"); ck('보상형 ID로 3번만 호출',r==['ait-ad-test-rewarded-id']*3,r); ck('오류 없음',not pg.er,pg.er); pg.context.close()
        for m,n in (('nofill','광고 없음'),('close','중간에 닫음'),('throw','오류'),):
            pg=op('tid',g,m); fail(pg); ad(pg).click(); pg.wait_for_timeout(1600); ck(f'{n}: 보상 없음, 화면 안 막힘',pg.evaluate("(__x.F||__x.G).state")!='play' and pg.locator('#pk-adwait').count()==0 and not pg.er,(pg.evaluate("(__x.F||__x.G).state"),pg.er)); 
            if m=='nofill': pg.screenshot(path=f'nofill_{g}.png'); ck('광고 없음: 결과 창이 나옴',pg.locator('.je-ov.on .je-btn').count()>0 or pg.wait_for_timeout(2500) or pg.locator('.je-ov.on .je-btn').count()>0)
            pg.context.close()
        pg=op('tid',g,'hang'); fail(pg); ad(pg).click(); pg.wait_for_timeout(12600); q=pg.locator('#pk-adwait button'); ck('응답 없음: 12초 뒤 그만 기다리기',q.count()==1); pg.screenshot(path=f'hang_{g}.png'); q.click(); pg.wait_for_timeout(600); ck('응답 없음: 풀리고 보상 없음',pg.locator('#pk-adwait').count()==0 and pg.evaluate("(__x.F||__x.G).state")!='play'); pg.context.close()
        for m,n in (('old','옛 토스 앱'),):
            pg=op('tid',g,m); fail(pg); t=txt(pg); ck(f'{n}: 광고 없이 1번',ad(pg).count()==1 and '광고' not in t and pg.evaluate('JE.kit.CONT_MAX')==1,t); pg.context.close()
        # 전면: 6판·9판째, 3분 간격
        pg=op('tid',g); r=pg.evaluate("""async()=>{const o=[],D=Date.now;let off=0;Date.now=()=>D()+off;for(let n=1;n<=13;n++){localStorage.setItem('pk_ad_plays','0');for(let i=0;i<0;i++);}
            localStorage.setItem('pk_ad_plays','0');return 0}"""); pg.reload(); pg.wait_for_timeout(2500)
        r=pg.evaluate("""async()=>{localStorage.setItem('pk_ad_plays','0');const o=[];const D=Date.now;let off=0;Date.now=()=>D()+off;const c=()=>__calls.filter(x=>x[0]==='show'&&/inter/.test(x[1])).length;
            for(let n=1;n<=15;n++){__AIT__.adPlayed();const k=c(),d=__AIT__.interDue();if(d)await __AIT__.showInterstitialAd();if(c()>k)o.push(n);off+= n<9?70000:20000;await new Promise(r=>setTimeout(r,200))} return o}""")
        ck('전면: 첫 5판 없음, 3판마다, 3분 미만이면 건너뜀',r==[6,9,15] or r==[6,9],r); print('   전면이 나온 판',r); pg.context.close()
        pg=op('tid',g,'noint'); r=pg.evaluate("async()=>{localStorage.setItem('pk_ad_plays','6');const t=Date.now();const d=__AIT__.interDue();await __AIT__.showInterstitialAd();return [d,Date.now()-t,__calls.filter(x=>x[0]==='show'&&/inter/.test(x[1])).length]}"); ck('전면 준비 안 됨: 기다리지 않고 넘어감',r[0] and r[1]<1000 and r[2]==0,r); pg.context.close()
    for g in ('blockpung','dessertpung'):
        print('## 미션',g)
        for tag,mx in (('tno',1),('tid',3)):
            pg=op(tag,g); n=0
            pg.evaluate("__x.ms()"); pg.wait_for_timeout(900)
            for k in range(5):
                pg.evaluate("__x.msFail('횟수를 다 썼어요')"); pg.wait_for_timeout(1500); a=ad(pg)
                if not a.count(): break
                a.click(); pg.wait_for_timeout(5600 if tag=='tid' else 900); n+=1
            ck(f'미션 {tag}: 추가 기회 {mx}번',n==mx,n); pg.evaluate("document.querySelectorAll('.je-ov.on').forEach(e=>e.remove());__x.ms()"); pg.wait_for_timeout(900); pg.evaluate("__x.msFail('횟수를 다 썼어요')"); pg.wait_for_timeout(1500); ck(f'미션 {tag}: 다시 하면 횟수 되돌아옴',ad(pg).count()==1); ck('오류 없음',not pg.er,pg.er); pg.context.close()
    pg=op('tid','stonetower','late'); fail(pg); ad(pg).click(); pg.wait_for_timeout(2500); print('## 늦은 보상 신호'); ck('닫힌 뒤 늦게 와도 지급',pg.evaluate('__x.G.state')=='play')
    b.close()
print('\n실패',len(fails),fails)
