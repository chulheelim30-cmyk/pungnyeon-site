/* TOSS_BRIDGE_V2 (2026-12-24): 게임 엔진의 window.__AIT__ 자리에 앱인토스 SDK 연결. 광고 그룹 ID가 비면 광고 없이 보상(방문자 500명 전). */
import { SafeArea, generateHapticFeedback, Share, Game } from '@apps-in-toss/web-framework';
const w = window; const CFG = w.TOSS_CFG || {};
w.__pkEvtShown = 1;
const H = { tap: 'tap', light: 'tickWeak', medium: 'basicMedium', heavy: 'basicMedium', success: 'success', error: 'error', warning: 'wiggle' };
let last = 0;
const quiet = f => { try { const p = f(); if (p && p.catch) p.catch(() => {}); return p; } catch (e) {} };
w.__AIT__ = Object.assign(w.__AIT__ || {}, {
  isToss: true,
  safeArea() { try { const s = SafeArea.get(); return s && typeof s.top === 'number' ? s : null; } catch (e) { return null; } },
  haptic(t) { const n = Date.now(); if (n - last < 80) return; last = n; quiet(() => generateHapticFeedback({ type: H[t] || 'tap' })); },
  submitScore(s) { quiet(() => Game.setLeaderboardScore({ score: String(s) })); },
  async showRewardedAd() { return true; },
  async showInterstitialAd() {},
  async shareLink(text) { const url = await Share.createLink({ path: 'intoss://' + CFG.appName }); await Share.sendMessage({ message: (text ? text + '\n' : '') + url }); return true; }
});
const ok = h => !h || h.charAt(0) === '#' || /pungnyeon\.kr\/privacy/.test(h) || h.indexOf('javascript:') === 0;
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href]'); if (a && !ok(a.getAttribute('href'))) { e.preventDefault(); e.stopPropagation(); } }, true);
const wo = w.open; w.open = function (u) { return ok(String(u || '')) ? wo.apply(w, arguments) : null; };
const st = document.createElement('style');
st.textContent = '#pk-evt,#pr-nudge,a[href*="play.google"],a[href*="youtube"],a[href*="youtu.be"],a[href="https://pungnyeon.kr"],a[href*="pungnyeon.kr/i/"],#pk-evt-go,[data-pk="games"],[data-pk="inv"],#pr-invite,#pr-web{display:none!important}';
(document.head || document.documentElement).appendChild(st);
