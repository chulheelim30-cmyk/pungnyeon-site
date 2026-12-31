/* ONESTORE_BRIDGE_V2 (2026-12-31) — 원스토어 원플레이용. window.__AIT__ 자리에 원스토어 H5 SDK(v1.2.0)를 연결. 광고 규칙은 ad_policy.js.
   보상은 원스토어 서버가 시청을 확인한 뒤에만 준다(getRewardStatusAsync, 2초 간격 최대 30초). 광고가 없으면 보상 없음.
   이 파일을 고치면 apply_ads.py 로 os/<게임>/index.html 에 다시 넣을 것. */
(function(w){
  w.__pkEvtShown = 1;   /* 친구 겨루기 팝업 안 띄움 */
  var OS_CFG = w.OS_CFG || { rewarded: '', interstitial: '' };
  var sdk = null, info = null, can = { rewarded: false, interstitial: false };
  var A = w.__AIT__ = w.__AIT__ || {};
  function sup(k){ try{ return sdk.ads.isSupported(k) !== false }catch(e){ return false } }
  function load(k){ try{ var p = sdk.ads[k === 'rewarded' ? 'loadRewarded' : 'loadInterstitial']({ placementId: OS_CFG[k] }); p && p.catch && p.catch(function(){}) }catch(e){} }
  var ready = (async function(){
    try{
      var m = await import('https://h5sdk.onestore.net/lib/v1.2.0/onestore-h5-sdk.min.js');
      sdk = m.createSDK();
      sdk.on && sdk.on('exit', function(){ try{ w.dispatchEvent(new Event('pagehide')) }catch(e){} });
      sdk.onBackPressed && sdk.onBackPressed(function(){ return false });
      info = await sdk.initializeAsync();
      if (info && info.err) { sdk = null; return false; }   // 원스토어 앱 밖(일반 브라우저)
      can.rewarded = !!OS_CFG.rewarded && sup('rewarded') && sup('getRewardStatus');
      can.interstitial = !!OS_CFG.interstitial && sup('interstitial');
      if (can.rewarded) load('rewarded'); if (can.interstitial) load('interstitial');
      A.adSync && A.adSync();
      return true;
    }catch(e){ sdk = null; return false; }
  })();
  w.__OS_READY__ = ready;
  w.addEventListener('load', function(){
    ready.then(function(ok){ if(!ok) return; try{ sdk.setLoadingProgress(100) }catch(e){} sdk.startGameAsync().catch(function(){}) });
  });
  function rid(){ return 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2,10) }
  function wait(ms){ return new Promise(function(r){ setTimeout(r, ms) }) }
  A.isOneStore = true;
  A.safeArea = function(){ var s = info && info.safeArea; return (s && typeof s.top === 'number') ? s : null };
  w.__AD_POLICY__(A, {
    hasRewarded: function(){ return can.rewarded },
    hasInterstitial: function(){ return can.interstitial },
    interstitialReady: async function(){ var ok = await sdk.ads.isReadyAsync('interstitial', OS_CFG.interstitial); if (!ok) load('interstitial'); return ok },
    interstitial: async function(){ var r = await sdk.ads.showInterstitialAsync({ placementId: OS_CFG.interstitial }); load('interstitial'); return !!r && r.status === 'completed' },
    rewarded: async function(say){
      var id = rid(), r = await sdk.ads.showRewardedAsync({ placementId: OS_CFG.rewarded, requestId: id });
      load('rewarded');
      if (!r || r.status === 'failed') return 'nofill';
      if (r.status !== 'rewarded') return 'closed';
      say('보상을 확인하고 있어요');
      for (var end = Date.now() + 30000; Date.now() < end; await wait(2000)) {
        var s = await sdk.ads.getRewardStatusAsync(id);
        if (s && s.status === 'received') return 'ok';
      }
      return 'unverified';
    }
  });
  /* 외부 이동 막기: 개인정보처리방침만 허용 (스토어 밖 설치·사이트 유도 방지) */
  function allowed(h){ return !h || h.charAt(0)==='#' || /pungnyeon\.kr\/privacy/.test(h) || h.indexOf('javascript:')===0 }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    if (!allowed(a.getAttribute('href'))) { e.preventDefault(); e.stopPropagation(); }
  }, true);
  var wo = w.open; w.open = function(u){ return allowed(String(u||'')) ? wo.apply(w, arguments) : null };
  var st = document.createElement('style');
  st.textContent = '#pk-evt,#pr-nudge,a[href*="play.google"],a[href*="youtube"],a[href*="youtu.be"],a[href="https://pungnyeon.kr"],a[href*="pungnyeon.kr/i/"],#pk-evt-go,[data-pk="games"],[data-pk="inv"],#pr-invite,#pr-web{display:none!important}';
  (document.head || document.documentElement).appendChild(st);
})(window);
