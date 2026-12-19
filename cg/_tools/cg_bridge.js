/* CRAZYGAMES_BRIDGE_V1 — Basic Launch: no SDK, no ads. Hides links/ranking/invite/other-games. */
(function(w){
  w.__pkEvtShown = 1;
  w.__AIT__ = Object.assign(w.__AIT__ || {}, {
    isCrazyGames: true,
    showRewardedAd: async function(){ return true; },   // no ads in Basic Launch: grant reward
    showInterstitialAd: async function(){}
  });
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute('href'); if (h && h.charAt(0) !== '#') { e.preventDefault(); e.stopPropagation(); }
  }, true);
  w.open = function(){ return null };
  /* no network calls to our servers (ranking/stats/gate): offline behaviour */
  var of = w.fetch;
  w.fetch = function(u){ var url = String(u && u.url || u); if (/^https?:/i.test(url) && url.indexOf(location.origin) !== 0) return Promise.reject(new TypeError('offline')); return of.apply(w, arguments); };
  var xo = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(m,u){ if (/^https?:/i.test(String(u)) && String(u).indexOf(location.origin) !== 0) { this.send = function(){ var x=this; setTimeout(function(){ x.onerror && x.onerror(new Event('error')); },0); }; } return xo.apply(this, arguments); };
  var st = document.createElement('style');
  st.textContent = '.je-btn.ad::before{display:none!important}#pk-evt,#pr-nudge,#pk-evt-go,[data-pk="games"],[data-pk="inv"],[data-pk="share"],.pk-brag,#pr-invite,#pr-web,.lb-fb,a[href]{display:none!important}'
   + 'html,body{background:#2b1f33}';
  (document.head || document.documentElement).appendChild(st);
  /* hide the ranking button (web ranking needs a server + nicknames) */
  new MutationObserver(function(){
    document.querySelectorAll('button').forEach(function(b){ if (/^\s*(Ranking|랭킹 보기)\s*$/.test(b.textContent) || /친구 초대|친구랑|닉네임/.test(b.textContent)) b.style.display = 'none'; });
  }).observe(document.documentElement, {childList:true, subtree:true});
})(window);
