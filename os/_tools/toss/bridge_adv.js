/* 풍년이의 모험 토스판 추가 연결 (TOSS_ADV_V1, 2026-12-26): 가로 화면, 안전 영역, 토스 점수판, 뒤로가기, 소리 */
import './bridge.js';
import { SafeArea, Screen, Game, Storage, graniteEvent } from '@apps-in-toss/web-framework';
const w = window, A = w.__AIT__;
const quiet = f => { try { const p = f(); if (p && p.catch) p.catch(() => {}); return p; } catch (e) {} };
const sup = f => { try { return !f.isSupported || f.isSupported(); } catch (e) { return false; } };
const land = () => { if (sup(Screen.setOrientation)) quiet(() => Screen.setOrientation({ type: 'landscape' })); };
land(); w.addEventListener('pageshow', land);
w.addEventListener('pagehide', () => quiet(() => Screen.setOrientation({ type: 'portrait' })));
A.saveScore = s => quiet(() => Game.setLeaderboardScore({ score: String(s) }));
A.openRank = () => { if (!sup(Game.openLeaderboard)) return false; A.log('open_rank', {}); quiet(() => Game.openLeaderboard()); return true; };
A.close = () => { quiet(() => Screen.setOrientation({ type: 'portrait' })); quiet(() => Screen.close()); };
A.onBack = cb => quiet(() => graniteEvent.addEventListener('backEvent', { onEvent: cb, onError: () => {} }));
A.onSafe = cb => quiet(() => SafeArea.subscribe({ onEvent: cb }));

/* 기록 이중 저장: 아이폰은 웹 저장소가 비워질 수 있어 토스 앱 저장소에도 같은 기록(pa2_*, ts_*)을 남기고, 비어 있으면 되살림 */
const KEY = 'pa2_save_v1', mine = k => /^(pa2_|ts_)/.test(k || '') && !/^pa2_(fs|low)$/.test(k);
const snap = () => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (mine(k)) o[k] = localStorage.getItem(k); } return o; };
const played = o => +(o.pa2_best || 0) > 0 || +(o.pa2_prog || 0) > 0;
let lastSave = '', ready = false;
const save = () => { if (!ready) return; const o = snap(); if (!played(o)) return; const j = JSON.stringify(o); if (j === lastSave) return; lastSave = j; quiet(() => Storage.setItem(KEY, j)); };
A.restored = (async () => {
  try {
    const j = await Promise.race([Storage.getItem(KEY), new Promise(r => setTimeout(() => r(null), 3000))]);
    if (j && !played(snap()) && !sessionStorage.getItem('pa2_rs')) { const o = JSON.parse(j); if (played(o)) { sessionStorage.setItem('pa2_rs', '1'); for (const k in o) if (mine(k)) localStorage.setItem(k, o[k]); if (!A.started) { location.reload(); return true; } } }
  } catch (e) {} ready = true; return false;
})();
setInterval(save, 15000); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); }); w.addEventListener('pagehide', save); A.saveNow = save;
