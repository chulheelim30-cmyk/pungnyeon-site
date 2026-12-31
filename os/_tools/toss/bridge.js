/* TOSS_BRIDGE_V4 (2026-12-31): 광고는 공통 규칙 ad_policy.js(원스토어와 같음). ID는 build.py --ads 로 넣음. V3 = V2 + 판 완료 기록(전환 지표), 리뷰 요청, 도전장·공유는 토스 링크로만.
   광고 그룹 ID가 비면 광고 없이 보상(방문자 500명 전). 공유 리워드(contactsViral)는 2026-10-23 종료라 쓰지 않음 */
import './ad_policy.js';
import { Ads, SafeArea, generateHapticFeedback, Share, Game, Analytics, Review } from '@apps-in-toss/web-framework';
const w = window; const CFG = w.TOSS_CFG || {};
w.__pkEvtShown = 1;
const H = { tap: 'tap', light: 'tickWeak', medium: 'basicMedium', heavy: 'basicMedium', success: 'success', error: 'error', warning: 'wiggle' };
let last = 0;
const quiet = f => { try { const p = f(); if (p && p.catch) p.catch(() => {}); return p; } catch (e) {} };
const log = (name, params) => quiet(() => Analytics.log({ log_name: name, log_type: 'event', params: params || {} }));
const day = () => { const d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); };
function plays() { let o = {}; try { o = JSON.parse(localStorage.getItem('toss:plays') || '{}'); } catch (e) {} if (o.d !== day()) o = { d: day(), n: 0 }; o.n++; try { localStorage.setItem('toss:plays', JSON.stringify(o)); } catch (e) {} return o.n; }
/* 공유 창이 닫히면 true. 실제로 보냈는지는 토스가 알려 주지 않음 */
async function shareLink(text) { const url = await Share.createLink({ path: 'intoss://' + CFG.appName }); await Share.sendMessage({ message: (text ? text + '\n' : '') + url }); w.__AIT__.sharedAt = Date.now(); return true; }
w.__AIT__ = Object.assign(w.__AIT__ || {}, {
  isToss: true, log, shareLink,
  safeArea() { try { const s = SafeArea.get(); return s && typeof s.top === 'number' ? s : null; } catch (e) { return null; } },
  haptic(t) { const n = Date.now(); if (n - last < 80) return; last = n; quiet(() => generateHapticFeedback({ type: H[t] || 'tap' })); },
  submitScore(s) { /* 한 판이 끝날 때마다 엔진이 부름 */
    quiet(() => Game.setLeaderboardScore({ score: String(s) }));
    const n = plays(); log('game_complete', { score: Number(s) || 0, play_no_today: n }); if (n === 3) log('play_3_games', {});
  },
  /* 엔진의 '친구에게 도전장': 글 속 스토어·홈페이지 주소를 빼고 토스 링크만 보냄 */
  async share(o) { log('share_challenge', {}); return shareLink(String((o && o.text) || '').replace(/https?:\/\/\S+/g, '').trim()); }
});
quiet(() => { if (Review.request.isSupported()) w.__AIT__.requestReview = () => { log('review_request', {}); return Review.request(); }; });
/* 게임 안 어떤 공유 단추든 토스 링크만 나가게 */
try { Object.defineProperty(navigator, 'share', { configurable: true, value: d => w.__AIT__.share({ text: (d && d.text) || '' }) }); Object.defineProperty(navigator, 'canShare', { configurable: true, value: () => false }); } catch (e) {}
const ok = h => !h || h.charAt(0) === '#' || /pungnyeon\.kr\/privacy/.test(h) || h.indexOf('javascript:') === 0;
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href]'); if (a && !ok(a.getAttribute('href'))) { e.preventDefault(); e.stopPropagation(); } }, true);
const wo = w.open; w.open = function (u) { return ok(String(u || '')) ? wo.apply(w, arguments) : null; };
const st = document.createElement('style');
st.textContent = '#pk-evt,#pr-nudge,a[href*="play.google"],a[href*="youtube"],a[href*="youtu.be"],a[href="https://pungnyeon.kr"],a[href*="pungnyeon.kr/i/"],#pk-evt-go,[data-pk="games"],[data-pk="inv"],#pr-invite,#pr-web{display:none!important}';
(document.head || document.documentElement).appendChild(st);
/* ---- 광고: 미리 불러오고, 끝까지 봤다는 신호(userEarnedReward)가 온 때만 보상 ---- */
const sup = (() => { try { return Ads.loadFullScreenAd.isSupported() && Ads.showFullScreenAd.isSupported(); } catch (e) { return false; } })();
const slot = { rewarded: { on: false, p: null }, interstitial: { on: false, p: null } };
function load(k) {
  const s = slot[k]; if (!sup || !CFG[k]) return Promise.resolve(false); if (s.on) return Promise.resolve(true); if (s.p) return s.p;
  return s.p = new Promise(res => {
    const end = v => { s.on = v; s.p = null; res(v); };
    try { Ads.loadFullScreenAd({ options: { adGroupId: CFG[k] }, onEvent: e => { if (e.type === 'loaded') end(true); }, onError: () => end(false) }); } catch (e) { end(false); }
  });
}
function show(k) {
  slot[k].on = false;
  return new Promise(res => {
    let got = false, seen = false, fin = false;
    const end = v => { if (fin) return; fin = true; res({ got, seen, ok: v }); load(k); };
    try {
      Ads.showFullScreenAd({ options: { adGroupId: CFG[k] }, onEvent: e => {
        if (e.type === 'userEarnedReward') got = true;
        else if (e.type === 'show' || e.type === 'impression') seen = true;
        else if (e.type === 'failedToShow') end(false);
        else if (e.type === 'dismissed') setTimeout(() => end(true), got ? 0 : 600); /* 보상 신호가 조금 늦게 오는 경우 */
      }, onError: () => end(false) });
    } catch (e) { end(false); }
  });
}
w.__AD_POLICY__(w.__AIT__, {
  hasRewarded: () => sup && !!CFG.rewarded,
  hasInterstitial: () => sup && !!CFG.interstitial,
  interstitialReady: async () => { if (!slot.interstitial.on) { load('interstitial'); return false; } return true; },
  interstitial: async () => { const r = await show('interstitial'); return r.ok || r.seen; },
  rewarded: async () => { if (!(await load('rewarded'))) return 'nofill'; const r = await show('rewarded'); return r.got ? 'ok' : r.ok ? 'closed' : 'nofill'; }
});
load('rewarded'); load('interstitial');
