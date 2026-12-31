"""원스토어판 4종에 광고 ID(ads.json)·연결부(os_bridge.js)·공통 규칙(ad_policy.js)을 넣는다. 여러 번 돌려도 결과가 같다.
사용: python3 apply_ads.py [--check] [--ids 다른.json] [--out 폴더]   (--out 이 없으면 os/<게임>/index.html 을 바로 고침)"""
import json, os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); OS = os.path.dirname(T)
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
rd = lambda p: open(p, encoding='utf-8').read()
ids = json.loads(rd(arg('--ids', T + '/ads.json')))
A = "(window.__AIT__ || {})"
def engine(h, g):
    if 'ADRULE_V1' in h: return h
    def sub(pat, rep, n, flags=0):
        nonlocal h
        h, k = re.subn(pat, rep, h, flags=flags); assert k == n, (g, pat[:60], k, n)
    # 이어하기 횟수: 광고 없음 1번, 있음 3번. 광고 준비 상태가 나중에 정해지므로 그때그때 읽는다
    sub(r"K\.CONT_MAX = \(window\.__AIT__ \|\| \{\}\)\.noAds \? 1 : Infinity; /\*NOADLIM_V1[^*]*\*/",
        lambda m: "Object.defineProperty(K, 'CONT_MAX', { get() { const A = window.__AIT__ || {}; return A.noAds ? 1 : (A.contMax || Infinity); } }); /*ADRULE_V1 광고 없음 1번, 원스토어·토스 광고 3번(ad_policy.js)*/", 1)
    # 판 수 세기 + 전면 차례는 공통 규칙이 정한다
    n = len(re.findall(r"(?:K\.ad|JE\.kit\.ad|adState)\.games\+\+;", h)); assert n >= 1
    sub(r"((?:K\.ad|JE\.kit\.ad|adState)\.games\+\+;)", r"\1 if (window.__AIT__ && __AIT__.adPlayed) __AIT__.adPlayed();", n)
    sub(r"K\.interDue = \(\) => ", "K.interDue = () => window.__AIT__ && __AIT__.interDue ? __AIT__.interDue() : ", 1)
    if g == 'blockpung': sub(r"const interstitialDue = \(\) => ", "const interstitialDue = () => window.__AIT__ && __AIT__.interDue ? __AIT__.interDue() : ", 1)
    if g == 'stonetower': sub(r"(function interstitialDue\(\) \{\n)", r"\1  if (window.__AIT__ && __AIT__.interDue) return __AIT__.interDue();\n", 1)
    if g in ('blockpung', 'dessertpung'):
        sub(r"const due = (MS\.clears % )", r"const due = window.__AIT__ && __AIT__.interDue ? __AIT__.interDue() : \1", 1)
        sub(r"\(window\.__AIT__ \|\| \{\}\)\.noAds && MS\.freeUsed", "(MS.freeUsed | 0) >= JE.kit.CONT_MAX", 1)
        sub(r"MS\.freeUsed = true;", "MS.freeUsed = (MS.freeUsed | 0) + 1;", 2 if g == 'dessertpung' else 1)
    # 광고가 없는 동안 창·단추의 '광고 보고' 문구를 뺀다
    sub(r"(\n    modal\(html, buttons = \[\], opts = \{\}\) \{\n)", lambda m: m.group(1) + "      if (window.__AIT__ && __AIT__.adText) { html = __AIT__.adText(html); buttons = buttons.map(b => b && typeof b.label === 'string' ? Object.assign({}, b, { label: __AIT__.adText(b.label) }) : b); }\n", 1)
    sub(r">AD 바꾸기</button>", ">${" + A + ".noAds ? '' : 'AD '}바꾸기</button>", 1)
    sub(r"하루 1번 광고 보고 바꿀", "하루 1번 ${" + A + ".noAds ? '' : '광고 보고 '}바꿀", 1)
    if g == 'dessertpung': sub(r": '광고 보고 포크'\)", ": (" + A + ".noAds ? '포크 받기' : '광고 보고 포크'))", 1)
    if g == 'stonetower': sub(r"c\.fillText\('광고로 받기',", "c.fillText(" + A + ".noAds ? '한 번 받기' : '광고로 받기',", 1)
    return h
def bridge(h, g):
    c = ids[g]; cfg = "<script>window.OS_CFG=%s;</script>" % json.dumps({k: c[k] for k in ('rewarded', 'interstitial')})
    js = rd(T + '/ad_policy.js') + rd(T + '/os_bridge.js'); assert '</script' not in js
    h, n = re.subn(r"<script>window\.OS_CFG=\{.*?\};</script><script>/\* (?:ONESTORE_BRIDGE|AD_POLICY).*?</script>", lambda m: cfg + '<script>' + js + '</script>', h, flags=re.S)
    assert n == 1, (g, n); return h
bad = 0
for g in ids:
    p = '%s/%s/index.html' % (OS, g); old = rd(p); new = bridge(engine(old, g), g)
    if '--check' in sys.argv: print(g, '같음' if old == new else '다름'); bad += old != new; continue
    q = '%s/%s/index.html' % (arg('--out'), g) if '--out' in sys.argv else p
    os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w', encoding='utf-8').write(new); print(g, len(old), '->', len(new), '광고 ID', {k: bool(v) for k, v in ids[g].items()})
sys.exit(bad)
