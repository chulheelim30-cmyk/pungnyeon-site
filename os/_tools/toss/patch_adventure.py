"""풍년이의 모험 토스판 (TOSS_ADV_V1): 앱 원본(pung-apps/pungadventure/www)에서 덜어내기만 함.
   이야기·엔딩·에필로그, 닉네임 랭킹 서버, 구글 광고·로그인, 다른 게임·홈페이지 링크, 영어판을 빼고 토스 기능을 연결.
   python3 patch_adventure.py <www 폴더> <출력 폴더>"""
import re,sys,shutil
s,o=sys.argv[1:3]; shutil.rmtree(o,ignore_errors=True); shutil.copytree(s,o)
p=o+'/index.html'; h=open(p,encoding='utf-8').read(); n0=len(h)
def r(a,b,n=1):
    global h
    assert h.count(a)==n,(h.count(a),a[:90]); h=h.replace(a,b)
def cut(a,b,put='',keep_b=False):
    global h
    assert h.count(a)==1,(h.count(a),a[:90]); i=h.index(a); j=h.index(b,i)+(0 if keep_b else len(b)); h=h[:i]+put+h[j:]
def cutfn(name):
    """맨 앞 칸에서 시작해 맨 앞 칸 } 로 끝나는 함수 지우기"""
    cut('\nfunction '+name+'(','\n}\n','\n')
# 1) 영어 사전, 구글 광고, 웹 차단, 이용 통계 스크립트
cut('window.__I18N=','\n','window.__I18N={};\n')
r("if (l !== 'ko' && l !== 'en') l = /^ko/i.test(navigator.language || 'ko') ? 'ko' : 'en';","l = 'ko';")
i=h.index('window.PA_ADS_CONFIG'); a=h.rindex('<script>',0,i); b=h.index('<meta charset="utf-8">',i); h=h[:a]+h[b:]
i=h.index('/*PE_TRACK v1'); a=h.rindex('<script>',0,i); b=h.index('<!--/PE_TRACK-->',i)+len('<!--/PE_TRACK-->'); h=h[:a]+h[b:]
# 2) 닉네임 랭킹 모듈 → 토스 점수판
cut('/* ==========================================================================\n * 풍년게임즈 닉네임 랭킹','})(window);\n',"""/* 토스 점수판 (TOSS_ADV_V1) */
const TS = window.__AIT__ || {};
window.PungRank = { me: () => ({}), start() {}, submit(g, s) { TS.saveScore && TS.saveScore(s); return Promise.resolve({}); }, maybeInvite() {}, canInvite: () => false, legacy() {}, flush() {}, homeBoardHTML: () => '',
  open() { if (!(TS.openRank && TS.openRank())) TS.toast('토스 앱을 업데이트하면 순위를 볼 수 있어요'); return Promise.resolve({}); }, shareInvite() {}, bonusCount: async () => 0, bonusClaim: async () => false, toast(t) { TS.toast(t); } };
TS.toast = t => { const d = document.createElement('div'); d.textContent = t; d.style.cssText = 'position:absolute;left:50%;bottom:70px;transform:translateX(-50%);z-index:90;background:rgba(40,24,80,.92);color:#fff;border-radius:14px;padding:10px 18px;font-size:16px;white-space:nowrap'; document.getElementById('wrap').appendChild(d); setTimeout(() => d.remove(), 2600); };
""")
r("PungRank.submit('pungadventure', score()); PungRank.maybeInvite('pungadventure', score(), { host: wrap });","TS.submitScore && TS.submitScore(score()); tossReview(); setTimeout(() => TS.saveNow && TS.saveNow(), 800);")
r("sh.innerHTML" if False else "try { if (!PungRank.me()) { const rb","try { if (!PungRank.me()) { const rb")
# 3) 이야기·엔딩: 장면을 띄우지 않고 바로 다음으로
cut("function opOpen(autoTap, sc, kind, done) {","\n}\n","function opOpen(autoTap, sc, kind, done) { if (done) done(); } // 토스판: 이야기 없음\n")
for f in ('opScenes','endScenes','chapterScenes','seasonScenes','storyChapter','braveScenes','opScene'): cutfn(f)
r('seasonScenes(e)','null'); r('endScenes(m)','null'); r('braveScenes()','null')
cut("$('th-grid').addEventListener('click'","openTheater(); };".replace('openTheater(); };',"'replay', back); });"),'')
cut("if (!localStorage.getItem('pa2_op')","{ once: true }); }",'')
# 이야기·일기·장 표지 전용 그림
drop=['x_cv2']+['cv%d'%k for k in range(2,11)]+['ch1','ch2','ch3','e_meet','e_wake','e_home','s_bridge','s_letter','s_brave','s_friends','s_nightpath','s_starlake','s_starcat']+['dp%d'%k for k in range(9)]
for k in drop:
    h,c=re.subn(r'"%s":\s*\{"src":\s*"data:[^"]*"[^{}]*\},?\s*'%k,'',h); 
    if not c and k not in('cv4','cv9'): print('그림 없음',k)
# 4) 이어 달리기: 광고가 없는 동안(500명 전)은 한 판에 한 번 그냥
r("const REVIVE_MAX = Infinity;","const REVIVE_MAX = TS.noAds ? 1 : (TS.contMax || Infinity);")
r("function reviveAd() {\n","function reviveAd() {\n  if (TS.noAds) { rvStop(); doRevive(); return; }\n")
r("__T`남은 기회 ${REVIVE_MAX - (G.revived | 0)}/${REVIVE_MAX}번`","''")
r('<div class="sub">광고를 보면 이어 달릴 수 있어요<b id="rv-left"></b></div>','<div class="sub">한 판에 한 번, 이어 달릴 수 있어요<b id="rv-left"></b></div>')
r('▶ 광고 보고 이어 달리기','▶ 이어 달리기')
r('<div id="rv-ad" hidden><h2>광고 자리</h2><div class="sub">출시 버전에서는 여기에 짧은 광고가 나와요</div>','<div id="rv-ad" hidden>')
# 5) 단추: 다른 게임·이야기·언어·전체화면·초대 빼고, 결과 화면에 자랑하기
r('<button class="btn ghost" id="ov-inv" hidden style="margin-left:6px">👥 친구 초대</button>','<button class="btn ghost" id="ov-share" style="margin-left:6px;background:#ffd6e4;color:#8a2a50">📣 자랑하기</button>')
r("try { $('ov-inv').hidden = !(window.PungRank && PungRank.canInvite && PungRank.canInvite()); } catch (e) {}","")
r("$('ov-inv').addEventListener('click', () => { try { PungRank.shareInvite('pungadventure'); } catch (e) {} });","""$('ov-share').addEventListener('click', () => { Promise.resolve(TS.share && TS.share({ text: `풍년이의 모험에서 ${score().toLocaleString()}점! 나보다 멀리 달릴 수 있어?` })).catch(() => TS.toast('공유 창을 열지 못했어요. 잠시 뒤 다시 해 주세요')); });
function tossReview() { try { const n = +(localStorage.getItem('ts_n') || 0) + 1; localStorage.setItem('ts_n', n); const pb = +(localStorage.getItem('ts_b') || 0), s = score(); if (s > pb) localStorage.setItem('ts_b', s); const at = +(localStorage.getItem('ts_rv') || 0), c = +(localStorage.getItem('ts_rc') || 0); if (n < 5 || s <= pb || c >= 3 || Date.now() - at < 20 * 864e5 || !TS.requestReview) return; localStorage.setItem('ts_rv', Date.now()); localStorage.setItem('ts_rc', c + 1); setTimeout(() => { try { const q = TS.requestReview(); q && q.catch && q.catch(() => {}); } catch (e) {} }, 1500); } catch (e) {} }""")
# 안 쓰는 코드 비우기(홈페이지 컬러링북, 다른 게임 창, 초대 이어하기, 이야기 목록)
cut("/* COLORING_V148","function storyEnding()","function cbShow() {}\nfunction storyEnding()")
cut("$('games-btn').addEventListener('click', () => { /*GAMESBTN_V176*/","\n});\n","")
cut("$('rv-inv').addEventListener('click'","\n});\n","")
r('<br><button class="btn ghost" id="rv-inv" hidden style="margin-top:10px">👥 친구 초대하면 광고 없이 이어하기</button>','')
r("try { $('rv-inv').hidden = !(window.PungRank && PungRank.canInvite && PungRank.canInvite()); } catch (e) {} ","")
cut("const THV = [","\n];\n","const THV = [];\n")
# 6) 화면: 배경은 끝까지 채우고, 글자·단추만 안전 영역(노치)과 토스 단추 자리를 피해 안쪽으로
r("ROT = h > w;\n  if (ROT) [w, h] = [h, w];","""ROT = h > w; const sa = (TS.safeArea && TS.safeArea()) || {}, z = k => Math.max(0, +sa[k] || 0);
  if (ROT) [w, h] = [h, w]; const IL = ROT ? z('top') + 48 : z('left'), IR = ROT ? z('bottom') : z('right'), IT = ROT ? z('right') : z('top'), IB = ROT ? 0 : Math.min(12, z('bottom'));""")
r("K = h / LH; LW =","K = h / LH; HL = IL / K; HR = IR / K; HT = IT / K; TN = ROT ? 0 : Math.round(112 / K); [['l', IL], ['r', IR], ['t', IT], ['b', IB]].forEach(([k, v]) => document.documentElement.style.setProperty('--s' + k, v + 'px')); LW =")
r("let LW = 844, LH = 390,","let TN = 0, HL = 0, HR = 0, HT = 0; /* 토스 단추 자리, 안전 영역 */ let LW = 844, LH = 390,")
r("\nfunction hud() {","\nfunction inSafe(f) { const L = LW; ctx.save(); ctx.translate(HL, HT); LW = L - HL - HR; try { f(); } finally { LW = L; ctx.restore(); } }\nfunction hud() { inSafe(hudIn); }\nfunction hudIn() {")
r("ctx.translate(LW - 16, G.boss ? 82 : 106); ctx.scale(z, z);","ctx.translate(LW - 16 - HR, (G.boss ? 82 : 106) + HT); ctx.scale(z, z);")
r("const x = jump ? 58 / K : LW - 58 / K,","const x = jump ? 58 / K + Math.max(0, HL - 16 / K) : LW - 58 / K - Math.max(0, HR - 16 / K),")
r("put(ART.piece(), LW - 170, 26, { s: 0.8 });","put(ART.piece(), LW - 170 - TN * 0.92, 26, { s: 0.8 });")
r("text(__T`별: ${G.pieces}/6`, LW - 150, 27,","text(__T`별: ${G.pieces}/6`, LW - 150 - TN * 0.92, 27,")
r("text(`SCORE: ${score().toLocaleString()}`, LW - 16, 54,","text(`점수 ${score().toLocaleString()}`, LW - 16, 58,")
h=re.sub(r'env\(safe-area-inset-(t|r|b|l)[a-z]*(,\s*0px)?\)',r'var(--s\1,0px)',h)
r("addEventListener('resize', resize);","if (TS.onSafe) TS.onSafe(() => setTimeout(resize, 60)); addEventListener('resize', resize);")
r("$('go').addEventListener('click', start);","$('go').addEventListener('click', () => { TS.started = 1; start(); });")
# 7) 일시정지 단추를 게임 틀 안으로, 뒤로가기는 토스 방식으로
r("document.body.appendChild(b);\n  const o = document.createElement('div'); o.id = 'pz';","wrap.appendChild(b);\n  const o = document.createElement('div'); o.id = 'pz';")
r("document.body.appendChild(o);\n  const playing","wrap.appendChild(o);\n  const playing")
cut("  try { history.pushState({ pz: 1 }, ''); } catch (e) {}\n","\n  addEventListener('popstate'",'  addEventListener(\'popstate\'') if "\n  addEventListener('popstate'" in h else None
cut("  addEventListener('popstate'","if (x) x.click(); } } });","""  const bye = document.createElement('div'); bye.className = 'ov'; bye.id = 'bye'; bye.hidden = true; bye.style.cssText = 'z-index:70;background:rgba(20,14,50,.6)'; bye.innerHTML = '<div class="card"><h2>게임을 끝낼까요?</h2><div class="sub">기록은 저장돼 있어요</div><button class="btn" id="bye-no">계속하기</button><button class="btn ghost" id="bye-yes">끝내기</button></div>'; wrap.appendChild(bye);
  bye.querySelector('#bye-no').onclick = () => { bye.hidden = true; }; bye.querySelector('#bye-yes').onclick = () => { TS.close && TS.close(); };
  if (TS.onBack) TS.onBack(() => {
    if (!bye.hidden) { bye.hidden = true; return; } if (window.__pauseHold) return resume(); if (playing()) return pz();
    if (!$('revive').hidden) return declineRevive(); if (!$('over').hidden) return goHome(); if (!$('pick').hidden) return;
    const open = [...document.querySelectorAll('.ov')].find(e => !e.hidden && e.id !== 'home'); const x = open && open.querySelector('.cl-x,#fd-x,#vw-close,button.ghost'); if (x) x.click(); else bye.hidden = false;
  });
  document.addEventListener('visibilitychange', () => { try { if (AC) document.hidden ? AC.suspend() : AC.resume(); } catch (e) {} });""")
st='#lang-btn,#fsbtn,#games-btn,#op-btn,#lic,#pr-hb-slot,#rv-inv,.home .en,#diary-btn{display:none!important}#priv{right:max(14px,var(--sr,0px))!important}.home{top:54%!important}'
r('</style></head><body>',st+'</style></head><body>')
r('<meta name="robots" content="noindex,nofollow">','')
h=re.sub(r'<meta property="og:[^>]*>\n?|<meta name="twitter:[^>]*>\n?|<link rel="(apple-touch-)?icon"[^>]*>\n?','',h)
open(p,'w',encoding='utf-8').write(h); print('원본 %.1fMB → %.1fMB'%(n0/1e6,len(h)/1e6))
