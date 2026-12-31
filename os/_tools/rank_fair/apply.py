"""RANKFAIR_1231 랭킹 공정하게(대표 12/31 "응 준비해"): 랭킹은 전체 하나, 랭킹 점수는 이어하기 3번까지, 점수마다 플랫폼·이어하기 횟수 기록.
- 4번째 이어하기를 누른 순간의 점수에서 랭킹 점수가 멈춤. 게임 안 최고 점수·광고·이어하기는 그대로
- 서버(server.sql)를 먼저 바꾼 뒤 내보낼 것. 서버가 옛것이면 옛 방식으로 다시 보냄(404 때)
사용: python3 apply.py <폴더> [apps|os]   apps = pung-apps 최상위(5종), os = pungnyeon-site/os (원스토어 4종). 두 번 돌려도 안전"""
import json, os, re, sys
ROOT, KIND = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'apps')
GAMES = ['blockpung', 'dessertpung', 'hapchyeoten', 'stonetower'] + (['pungadventure'] if KIND == 'apps' else [])
EN = {'(랭킹 점수는 이어하기 3번까지예요. 더 이어서 놀 수는 있어요)': '(Rankings count up to 3 continues. You can still keep playing)',
      '랭킹에는 이어하기 3번까지의 점수로 올라가요: ': 'Ranking score (up to 3 continues): '}
def rep(s, a, b, n=1):
    assert s.count(a) == n, (g, s.count(a), a[:90]); return s.replace(a, b)
for g in GAMES:
    f = os.path.join(ROOT, g, 'www', 'index.html') if KIND == 'apps' else os.path.join(ROOT, g, 'index.html')
    s = open(f, encoding='utf8', newline='').read()
    if 'RANKFAIR_1231' in s: print(g, '이미 적용됨'); continue
    T = (lambda k: "__t('%s')" % k) if KIND == 'apps' else (lambda k: "'%s'" % k)
    # 1) 점수 보내기: 플랫폼과 이어하기 횟수를 함께
    s = rep(s, "function pendSet(game, s, dur, run) { const p = LS.get('pend', {}); if (!p[game] || s > p[game].s) { p[game] = { s, dur, run }; LS.set('pend', p); } }",
      "function pendSet(game, s, dur, run, c) { const p = LS.get('pend', {}); if (!p[game] || s > p[game].s) { p[game] = { s, dur, run, c }; LS.set('pend', p); } }\n"
      "  /* RANKFAIR_1231: 랭킹 점수는 이어하기 3번까지. 4번째를 누른 순간의 점수에서 멈춤 */\n"
      "  const RANK_CONT = 3; let capS = null, conts = 0, capTold = false;\n"
      "  const SRC = () => { const A = global.__AIT__ || {}, C = global.Capacitor; return A.isToss ? 'toss' : A.isOneStore ? 'os' : C && C.isNativePlatform && C.isNativePlatform() ? (C.getPlatform() === 'ios' ? 'ios' : 'gp') : 'web'; };")
    s = rep(s, "async function send(game, s, dur, run) {", "async function send(game, s, dur, run, c) {")
    s = rep(s, "const r = await rpc('pung_submit2', { p_id: m.id, p_secret: m.secret, p_game: game, p_score: Math.floor(s), p_run: run || null });",
      "const q = { p_id: m.id, p_secret: m.secret, p_game: game, p_score: Math.floor(s), p_run: run || null };\n"
      "      const r = await rpc('pung_submit2', Object.assign({ p_src: SRC(), p_cont: c | 0 }, q)).catch(e => { if (e && e.status === 404) return rpc('pung_submit2', q); throw e; });")
    n = s.count("pendSet(game, s, dur, run);"); assert n == 3, (g, n); s = s.replace("pendSet(game, s, dur, run);", "pendSet(game, s, dur, run, c);")
    s = rep(s, "await send(g, p[g].s, p[g].dur, p[g].run);", "await send(g, p[g].s, p[g].dur, p[g].run, p[g].c);")
    # 2) 판이 끝나면 멈춘 점수로 올림
    s = rep(s, "      score = Math.floor(Number(score) || 0);\n      const now = Date.now(), dur",
      "      score = Math.floor(Number(score) || 0); const c = conts;\n"
      "      if (capS != null && score > capS) { score = capS; if (!capTold && me() && score > 0) { capTold = true; setTimeout(() => toast(" + T('랭킹에는 이어하기 3번까지의 점수로 올라가요: ') + " + capS0(score), 3800), 2600); } }\n"
      "      const now = Date.now(), dur")
    s = rep(s, "if (!me()) { pendSet(game, score, dur, run); return Promise.resolve({ queued: true }); }\n      return send(game, score, dur, run);",
      "if (!me()) { pendSet(game, score, dur, run, c); return Promise.resolve({ queued: true }); }\n      return send(game, score, dur, run, c);")
    s = rep(s, "    start() { markT = Date.now(); newRun(); },",
      "    start() { markT = Date.now(); newRun(); capS = null; conts = 0; capTold = false; },\n"
      "    /** 이어하기를 쓸 때마다: n = 이번 판 몇 번째, score = 그때 점수 */\n"
      "    cont(n, score) { conts = n | 0; if (conts > RANK_CONT && capS == null) capS = Math.max(0, Math.floor(Number(score) || 0)); },\n"
      "    capGet() { return capS; },\n"
      "    capSet(n, score, cap) { conts = n | 0; capS = cap != null ? cap : conts > RANK_CONT ? Math.max(0, Math.floor(Number(score) || 0)) : null; },")
    s = rep(s, "  const RANK_CONT = 3;", "  const capS0 = v => Number(v).toLocaleString();\n  const RANK_CONT = 3;")
    # 3) 게임마다 이어하기를 세는 자리
    if g == 'pungadventure':
        s = rep(s, "G.revived = (G.revived | 0) + 1;", "G.revived = (G.revived | 0) + 1; try { PungRank.cont(G.revived, score()); } catch (e) {}")
    else:
        s, a = re.subn(r"G\.continued = \(G\.continued \| 0\) \+ 1;", r"\g<0> try { PungRank.cont(G.continued, G.score); } catch (e) {}", s)
        s, b = re.subn(r"F\.continued = \(F\.continued \| 0\) \+ 1;", r"\g<0> try { PungRank.cont(F.continued, o.score()); } catch (e) {}", s)
        assert (a, b) == {'apps': {'blockpung': (1, 1), 'dessertpung': (0, 2), 'stonetower': (1, 1), 'hapchyeoten': (2, 2)}, 'os': {'blockpung': (1, 1), 'dessertpung': (0, 2), 'stonetower': (1, 1), 'hapchyeoten': (2, 2)}}[KIND][g], (g, a, b)
        if KIND == 'apps': # 무제한인 구글판만: 3번을 다 쓰면 창에 알려 줌
            i = s.index("K.contLeft = used => "); s = s[:i] + "K.contLeft = used => K.CONT_MAX === Infinity && (used | 0) >= 3 ? " + T('(랭킹 점수는 이어하기 3번까지예요. 더 이어서 놀 수는 있어요)') + " : " + s[i + len("K.contLeft = used => "):]
    if g == 'blockpung': # 앱을 껐다 켜서 '이어서 하기' 해도 유지
        s = rep(s, "k: G.continued, st:", "k: G.continued, rc: (() => { try { return PungRank.capGet(); } catch (e) { return null; } })(), st:")
        s = rep(s, "G.continued = sv.k; [G.lines", "G.continued = sv.k; try { PungRank.capSet(sv.k, sv.s, sv.rc); } catch (e) {} [G.lines")
    if KIND == 'apps':
        i = s.index('<script id="i18n-v1">'); j = s.index('</script>', i)
        s = s[:j] + '\n;try { const e = window.__I18N.en, a = ' + json.dumps(EN, ensure_ascii=False).replace('</', '<\\/') + '; for (const k in a) if (e[k] == null) e[k] = a[k]; } catch (e) {} /*RANKFAIR_1231*/' + s[j:]
    open(f, 'w', encoding='utf8', newline='').write(s); print(g, 'ok')
