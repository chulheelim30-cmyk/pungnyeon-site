import sys,os,shutil,json
src,app=sys.argv[1:3];out='dist'
shutil.rmtree(out,ignore_errors=True);os.makedirs(out)
h=open(src+'/index.html',encoding='utf-8').read();b=open('bridge.min.js',encoding='utf-8').read().replace('</script','<\\/script')
assert h.count('<head>')==1
h=h.replace('<head>','<head><script>window.TOSS_CFG=%s;</script><script>%s</script>'%(json.dumps({'appName':app}),b),1)
open(out+'/index.html','w',encoding='utf-8').write(h)
for r in os.listdir(src):
    if r=='index.html':continue
    p=os.path.join(src,r);(shutil.copytree if os.path.isdir(p) else shutil.copy)(p,os.path.join(out,r))
open('apps-in-toss.config.ts','w').write("import { defineConfig } from '@apps-in-toss/web-framework/config';\nexport default defineConfig({ appName: '%s', permissions: [], navigationBar: { withBackButton: true, withHomeButton: false }, webView: { bounces: false, pullToRefreshEnabled: false, overScrollMode: 'never', mediaPlaybackRequiresUserAction: false, allowsBackForwardNavigationGestures: false }, webBundleDir: 'dist' });\n"%app)
