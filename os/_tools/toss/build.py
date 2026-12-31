import sys,os,shutil,json
src,app=sys.argv[1:3];out='dist'
# 광고: --ads <보상형ID> <전면ID>. 'ait-ad-test-' 로 시작하는 시험 ID는 --test 를 함께 줘야 함(시험 ID로 출시하지 않게)
ads=sys.argv[sys.argv.index('--ads')+1:][:2] if '--ads' in sys.argv else ['','']; assert len(ads)==2
assert '--test' in sys.argv or not any(x.startswith('ait-ad-test') for x in ads),'시험 광고 ID'
shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
h=open(src+'/index.html',encoding='utf-8').read();b=open('bridge.min.js',encoding='utf-8').read().replace('</script','<\\/script')
if '--ads' not in sys.argv: # 광고 그룹 ID가 없을 때(500명 전)는 '광고' 문구를 빼서 실제와 맞춤
    for a,c in ((' <small style="opacity:.7">(광고 후 시작)</small>',''),('광고 보고 ',''),('광고를 보면 ',''),('광고를 보고 ',''),('더 돌리려면 광고를 봐요','더 돌리려면 블록을 눌러요')): h=h.replace(a,c)
n0=h.count('PungRank.friendContBtns'); h=h.replace('PungRank.friendContBtns','PungRank.offInToss') # 친구 초대로 이어하기: 홈페이지 주소를 보내므로 토스판에서 뺌
n1=h.count('M.shareUrl = function () {'); h=h.replace('M.shareUrl = function () {',"M.shareUrl = function () { if ((window.__AIT__ || {}).isToss) return '';") # 스토어·홈페이지 주소 안 나가게
n2=h.count('링크를 누르면 친구 랭킹에 바로 들어와요.'); h=h.replace('링크를 누르면 친구 랭킹에 바로 들어와요.','토스에서 설치 없이 바로 할 수 있어요.') # 토스 링크에는 초대 코드가 없음
print('초대 이어하기 막음',n0,'공유 주소 막음',n1,'랭킹 문구 고침',n2)
br=sys.argv[3] if len(sys.argv)>3 and sys.argv[3].endswith('.js') else 'bridge.min.js'
b=open(br,encoding='utf-8').read().replace('</script','<\\/script')
assert h.count('<head>')==1
h=h.replace('<head>','<head><script>window.TOSS_CFG=%s;</script><script>%s</script>'%(json.dumps({'appName':app,'rewarded':ads[0],'interstitial':ads[1]}),b),1)
open(out+'/index.html','w',encoding='utf-8').write(h)
for r in os.listdir(src):
    if r=='index.html':continue
    p=os.path.join(src,r);(shutil.copytree if os.path.isdir(p) else shutil.copy)(p,os.path.join(out,r))
open('apps-in-toss.config.ts','w').write("import { defineConfig } from '@apps-in-toss/web-framework/config';\nexport default defineConfig({ appName: '%s', permissions: [], navigationBar: { withBackButton: true, withHomeButton: false }, webView: { bounces: false, pullToRefreshEnabled: false, overScrollMode: 'never', mediaPlaybackRequiresUserAction: false, allowsBackForwardNavigationGestures: false }, webBundleDir: 'dist' });\n"%app)
