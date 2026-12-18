"""원스토어판 빌드: python3 build_os.py <게임폴더 경로> <출력폴더> [보상형ID] [전면ID]"""
import sys, os, shutil, re
src, out = sys.argv[1], sys.argv[2]
rew = sys.argv[3] if len(sys.argv) > 3 else ''
ins = sys.argv[4] if len(sys.argv) > 4 else ''
html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
bridge = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'os_bridge.js'), encoding='utf-8').read()
head = ('<meta name="robots" content="noindex"><script>window.OS_CFG={rewarded:%r,interstitial:%r};</script>'
        '<script>%s</script>') % (rew, ins, bridge)
assert html.count('<head>') == 1
html = html.replace('<head>', '<head>' + head, 1)
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
for f in os.listdir(src):
    if f != 'index.html' and os.path.isfile(os.path.join(src, f)):
        shutil.copy(os.path.join(src, f), out)
print('built', out, len(html))
