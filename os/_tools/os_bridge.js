/* ONESTORE_BRIDGE_V1 (2026-12-18) — 원스토어 원플레이용. 게임 엔진의 window.__AIT__ 자리에 원스토어 H5 SDK(v1.2.0)를 연결.
   광고 지면 ID는 원콘솔에서 받은 뒤 아래 OS_CFG에 넣고 다시 빌드. 비어 있으면 광고 없이 보상 지급(토스판과 같은 규칙). */
(function(w){
  w.__pkEvtShown = 1;   /* 친구 겨루기 팝업 안 띄움 */
  var OS_CFG = w.OS_CFG || { rewarded: '', interstitial: '' };
  var sdk = null, info = null;
  var ready = (async function(){
    try{
      var m = await import('https://h5sdk.onestore.net/lib/v1.2.0/onestore-h5-sdk.min.js');
      sdk = m.createSDK();
      sdk.on && sdk.on('exit', function(){ try{ w.dispatchEvent(new Event('pagehide')) }catch(e){} });
      sdk.onBackPressed && sdk.onBackPressed(function(){ return false });
      info = await sdk.initializeAsync();
      if (info && info.err) { sdk = null; return false; }   // 원스토어 앱 밖(일반 브라우저)
      return true;
    }catch(e){ sdk = null; return false; }
  })();
  w.__OS_READY__ = ready;
  w.addEventListener('load', function(){
    ready.then(function(ok){ if(!ok) return; try{ sdk.setLoadingProgress(100) }catch(e){} sdk.startGameAsync().catch(function(){}) });
  });
  function rid(){ return 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2,10) }
  w.__AIT__ = Object.assign(w.__AIT__ || {}, {
    isOneStore: true,
    safeArea: function(){ var s = info && info.safeArea; return (s && typeof s.top === 'number') ? s : null },
    showRewardedAd: async function(){
      var ok = await ready;
      if (!ok || !OS_CFG.rewarded) return true;              // 지면 ID 전: 광고 없이 보상
      var r = await sdk.ads.showRewardedAsync({ placementId: OS_CFG.rewarded, requestId: rid() });
      if (r && r.status === 'rewarded') { try{ sdk.ads.loadRewarded({ placementId: OS_CFG.rewarded }) }catch(e){} return true }
      if (r && r.status === 'failed') return true;            // 광고 못 불러오면 게임 막지 않음
      return false;                                           // 중간에 닫음
    },
    showInterstitialAd: async function(){
      var ok = await ready;
      if (!ok || !OS_CFG.interstitial) return;
      try{ await sdk.ads.showInterstitialAsync({ placementId: OS_CFG.interstitial }) }catch(e){}
      try{ sdk.ads.loadInterstitial({ placementId: OS_CFG.interstitial }) }catch(e){}
    }
  });
  ready.then(function(ok){ if(!ok) return;
    try{ OS_CFG.rewarded && sdk.ads.loadRewarded({ placementId: OS_CFG.rewarded }) }catch(e){}
    try{ OS_CFG.interstitial && sdk.ads.loadInterstitial({ placementId: OS_CFG.interstitial }) }catch(e){} });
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
