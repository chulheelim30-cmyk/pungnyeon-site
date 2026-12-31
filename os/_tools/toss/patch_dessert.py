"""디저트풍 토스판 전용: 공유하고 포크 받기(하루 1번), 광고 없을 때 '광고' 문구 빼기. python3 patch_dessert.py <폴더>"""
import sys
p=sys.argv[1]+'/index.html'; h=open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global h
    assert h.count(a)==n,(h.count(a),a[:70]); h=h.replace(a,b)
# 이어하기 문구 (광고 없을 때)
r("{ label: '광고 보고 이어하기', cls: 'ad'","{ label: (window.__AIT__||{}).noAds ? '이어하기' : '광고 보고 이어하기', cls: 'ad'",2)
r("continueDesc: '광고를 보면 위쪽 두 줄을 비우고<br>포크 1개를 더 받아요.'","continueDesc: ((window.__AIT__||{}).noAds ? '' : '광고를 보면 ') + '위쪽 두 줄을 비우고<br>포크 1개를 더 받아요.'")
# 결과 화면: 큰 '자랑하기' 단추로 공유하면 다음 판 포크 1개 (하루 1번)
r("onStart: () => reset(),","onStart: () => { reset(); tsBonus(); },")
r('<button class="pk-brag" data-pk="share">📣 친구한테 자랑하기!</button>','<button class="pk-brag" data-pk="share">${window.__tsBrag ? window.__tsBrag() : "📣 친구한테 자랑하기!"}</button>')
r("if (b.dataset.pk === 'share') { M.share(); return; }","if (b.dataset.pk === 'share') { Promise.resolve(M.share()).then(() => window.__tsShared && window.__tsShared(b)); return; }")
# 포크가 없을 때
r("const FORK_AD_MAX = 2;","""/* TOSS_SHAREFORK_V1: 토스 공유 링크를 보내면 포크 1개, 하루 1번 */
const TS = window.__AIT__ || {}, tsDay = () => new Date().toDateString();
const tsCan = () => !!TS.shareLink && JE.store.get('tsDay', '') !== tsDay();
let tsBusy = false;
async function tsShare(give) {
  if (tsBusy || !tsCan()) return false; tsBusy = true;
  try { const bs = Math.round(JE.best.get('main') || 0); await TS.shareLink(bs ? `디저트풍에서 ${bs.toLocaleString()}점! 이 점수 이길 수 있어?` : '유행 디저트 합치는 게임 같이 할래?'); JE.store.set('tsDay', tsDay()); TS.log && TS.log('share_fork', {}); JE.sfx.coin(); give(); return true; }
  catch (e) { JE.ui.toast('공유 창을 열지 못했어요. 잠시 뒤 다시 해 주세요'); return false; }
  finally { tsBusy = false; }
}
function tsBonus() { if (JE.store.get('tsBonus', 0)) { JE.store.set('tsBonus', 0); G.mallet = Math.min(FORK_MAX, G.mallet + 1); G.forkPulse = G.t + 3; } }
window.__tsBrag = () => tsCan() ? '📣 자랑하고 포크 1개 받기!' : '📣 친구한테 자랑하기!';
window.__tsShared = b => { if (!tsCan() || Date.now() - (TS.sharedAt || 0) > 5000) return; JE.store.set('tsDay', tsDay()); JE.store.set('tsBonus', 1); TS.log && TS.log('share_fork', {}); JE.sfx.coin(); if (b) b.textContent = '다음 판에 포크 1개 더!'; };
const FORK_AD_MAX = TS.noAds ? 1 : 2;""")
a=h.index("  JE.ui.modal(`<h2>포크가 없어요</h2>"); b=h.index("  ]);\n}",a)+len("  ]);\n}")
old=h[a:b]; assert old.count('FORK_AD_MAX')==1
h=h[:a]+"""  const plus = () => { G.mallet = Math.min(FORK_MAX, G.mallet + 1); G.forkPulse = G.t + 3; K.pop('포크 +1', L.W / 2, L.toolY - 40, { size: 24, c1: '#d7f6ff', c2: '#3ec5ff' }); JE.sfx.coin(); };
  const left = FORK_AD_MAX - (G.forkAds | 0), btns = [];
  if (left > 0) btns.push({ label: TS.noAds ? '포크 1개 받기' : '광고 보고 포크 받기', cls: 'ad', onClick: async () => { if (await JE.ads.rewarded('fork')) { G.forkAds = (G.forkAds | 0) + 1; plus(); } done(); } });
  if (tsCan()) btns.push({ label: '친구에게 알리고 포크 1개 받기', cls: left > 0 ? 'ghost' : '', onClick: async () => { await tsShare(plus); done(); } });
  btns.push({ label: '닫기', cls: 'ghost', onClick: done });
  JE.ui.modal(`<h2>포크가 없어요</h2><p>${left > 0 ? (TS.noAds ? '이번 판에 한 번 그냥 드려요.' : '광고를 보면 포크 1개를 받아요.<br>이번 판 ' + left + '번 남음') : '친구에게 알리면 하루 한 번 포크를 드려요.'}</p>`, btns);
}"""+h[b:]
r("if ((G.forkAds | 0) >= FORK_AD_MAX) { JE.ui.toast(","if ((G.forkAds | 0) >= FORK_AD_MAX && !tsCan()) { JE.ui.toast(")
r("(G.forkAds | 0) >= FORK_AD_MAX ? `포크 ${G.mallet}개` : ((window.__AIT__ || {}).noAds ? '포크 받기' : '광고 보고 포크'))","((G.forkAds | 0) >= FORK_AD_MAX && !tsCan()) ? `포크 ${G.mallet}개` : (TS.noAds ? '포크 받기' : '광고 보고 포크'))")
open(p,'w',encoding='utf-8').write(h); print('patched')
