/* AD_POLICY_V1 (2026-12-31) — 원스토어·토스 공통 광고 규칙. 플랫폼 파일은 광고를 부르는 방법(provider)만 다르다.
   규칙(대표 12/31): 이어하기 한 판 3번 / 전면은 첫 5판 없음, 3판마다, 직전 광고에서 3분 / 광고가 없으면 보상 없이 안내만
   광고 ID가 없으면(noAds) 광고 없이 이어하기 1번, 광고 문구·AD 표시 숨김
   provider = { hasRewarded(), hasInterstitial(), interstitialReady() -> Promise<bool>,
                rewarded(say) -> Promise<'ok'|'closed'|'nofill'|'unverified'>, interstitial() -> Promise<bool 보였는지> } */
(function (w) {
  var R = { CONT_MAX: 3, FIRST_FREE: 5, EVERY: 3, GAP_MS: 180000, STOP_AFTER_MS: 12000 };
  var KEY = 'pk_ad_plays', lastAd = 0, busy = false, mem = 0;
  function plays() { try { return Math.max(mem, parseInt(w.localStorage.getItem(KEY) || '0', 10) || 0); } catch (e) { return mem; } }
  function toast(t) { try { w.JE.ui.toast(t, 2600); } catch (e) {} }
  function audio(on) { try { on ? w.JE.audio.resume() : w.JE.audio.suspend(); } catch (e) {} }
  /* 광고가 늦거나 응답이 없어도 화면이 멈추지 않게: 12초 뒤 그만두기 단추 */
  function cover(msg) {
    var d = document.createElement('div'), done, stop = new Promise(function (r) { done = r; }), b, t;
    d.id = 'pk-adwait';
    d.style.cssText = 'position:fixed;inset:0;z-index:99990;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:rgba(10,11,14,.72);color:#fff;font:700 17px sans-serif;text-align:center;padding:24px';
    var p = document.createElement('div'); p.textContent = msg; d.appendChild(p);
    ['pointerdown', 'touchstart', 'mousedown', 'click'].forEach(function (n) { d.addEventListener(n, function (e) { e.stopPropagation(); }); });
    document.body.appendChild(d);
    t = setTimeout(function () {
      b = document.createElement('button'); b.type = 'button'; b.textContent = '그만 기다리기';
      b.style.cssText = 'min-height:48px;padding:12px 22px;border:0;border-radius:14px;background:#ffd23f;color:#2a1a00;font:700 16px sans-serif';
      b.onclick = function () { done('stopped'); }; d.appendChild(b);
    }, R.STOP_AFTER_MS);
    return { stop: stop, say: function (m) { p.textContent = m; }, off: function () { clearTimeout(t); d.remove(); } };
  }
  w.__AD_POLICY__ = function (A, P) {
    function has(f) { try { return !!P[f](); } catch (e) { return false; } }
    Object.defineProperty(A, 'noAds', { configurable: true, enumerable: true, get: function () { return !has('hasRewarded'); } });
    A.contMax = R.CONT_MAX; A.adRule = R;
    A.adPlayed = function () { mem = plays() + 1; try { w.localStorage.setItem(KEY, String(mem)); } catch (e) {} };
    A.interDue = function () { var n = plays(); return has('hasInterstitial') && n > R.FIRST_FREE && n % R.EVERY === 0 && Date.now() - lastAd >= R.GAP_MS; };
    A.showRewardedAd = async function () {
      if (A.noAds) return true;                       /* 광고 ID가 없을 때: 횟수는 게임이 1번으로 막음 */
      if (busy) return false; busy = true;
      var c = cover('광고를 불러오고 있어요'), r;
      try { r = await Promise.race([P.rewarded(c.say), c.stop]); } catch (e) { r = 'nofill'; }
      c.off(); busy = false;
      if (r === 'ok' || r === 'closed' || r === 'unverified') lastAd = Date.now();
      if (r === 'nofill') toast('지금은 볼 수 있는 광고가 없어요');
      else if (r === 'unverified') toast('광고를 끝까지 봤는지 확인하지 못했어요');
      else if (r === 'closed') toast('광고를 끝까지 보면 받을 수 있어요');
      return r === 'ok';
    };
    A.showInterstitialAd = async function () {
      if (busy || !has('hasInterstitial')) return; busy = true;
      var c = null;
      try {
        var ready = await Promise.race([P.interstitialReady(), new Promise(function (r) { setTimeout(function () { r(false); }, 1500); })]);
        if (ready) {                                  /* 준비된 광고가 없으면 기다리게 하지 않고 바로 다음 판 */
          c = cover('광고가 끝나면 바로 시작해요'); audio(false);
          if (await Promise.race([P.interstitial(), c.stop])) lastAd = Date.now();
        }
      } catch (e) {} finally { if (c) { c.off(); audio(true); } busy = false; }
    };
    /* 광고가 없는 동안 '광고 보고' 문구와 AD 표시를 뺀다 */
    A.adText = function (s) {
      if (!A.noAds || typeof s !== 'string') return s;
      return s.replace(/광고를 보고 /g, '').replace(/광고 보고 /g, '').replace(/광고를 보면 /g, '');
    };
    var st = document.createElement('style'); st.textContent = 'html.pk-noads .je-btn.ad::before{content:none!important;display:none!important}';
    (document.head || document.documentElement).appendChild(st);
    A.adSync = function () { document.documentElement.classList.toggle('pk-noads', A.noAds); }; A.adSync();
    return A;
  };
})(window);
