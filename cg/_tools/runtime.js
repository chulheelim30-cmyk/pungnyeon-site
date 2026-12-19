/*I18N_V1 언어 선택 + 번역 함수. 사전(window.__I18N.en)에 없는 문구는 원문 그대로.
 * 언어: ?lang=en|ko → 저장(pa_lang) → 기기 언어(ko로 시작하면 한국어, 아니면 영어) */
(function () {
  var q = location.search.match(/[?&]lang=(ko|en)\b/), l = q ? q[1] : null;
  try { if (l) localStorage.setItem('pa_lang', l); else l = localStorage.getItem('pa_lang'); } catch (e) {}
  if (l !== 'ko' && l !== 'en') l = /^ko/i.test(navigator.language || 'ko') ? 'ko' : 'en';
  window.__LANG = l;
  var D = (l !== 'ko' && window.__I18N && window.__I18N[l]) || {};
  window.__t = function (s) { var v = D[s]; return v == null ? s : v; };
  window.__T = function (q) {
    var a = arguments, k = '';
    for (var i = 0; i < q.length; i++) { k += q[i]; if (i < a.length - 1) k += '{' + i + '}'; }
    var v = D[k];
    if (v == null) { var o = q[0]; for (var j = 1; j < a.length; j++) o += a[j] + q[j]; return o; }
    return v.replace(/\{(\d+)\}/g, function (m, n) { n = +n + 1; return n < a.length ? a[n] : m; });
  };
  window.__setLang = function (x) { try { localStorage.setItem('pa_lang', x); } catch (e) {} location.reload(); };
  if (l === 'ko') return;
  document.documentElement.lang = l;
  // 정적 HTML: 글자 노드·placeholder/aria-label/title/alt 를 사전으로 바꿈(앞뒤 공백 유지)
  function tr(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, list = [];
    while ((n = w.nextNode())) if (/[가-힣]/.test(n.nodeValue) && !(n.parentNode && /^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName))) list.push(n);
    list.forEach(function (n) { var m = n.nodeValue.match(/^(\s*)([\s\S]*?)(\s*)$/), v = D[m[2]]; if (v != null) n.nodeValue = m[1] + v + m[3]; });
    var els = root.querySelectorAll ? root.querySelectorAll('[placeholder],[aria-label],[title],[alt]') : [];
    Array.prototype.forEach.call(els, function (e) { ['placeholder', 'aria-label', 'title', 'alt'].forEach(function (at) { var x = e.getAttribute(at); if (x && D[x] != null) e.setAttribute(at, D[x]); }); });
  }
  if (D[document.title] != null) document.title = D[document.title];
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { tr(document.body); });
  else tr(document.body);
})();
