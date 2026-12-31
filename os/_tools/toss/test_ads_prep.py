import subprocess,os,shutil,re,sys
sys.path.insert(0,'.'); src=open('prep.py').read(); a=src.index('X=')+2; X=eval(src[a:src.index('\nfor tag')])
os.chdir('/home/claude/tossb'); r=lambda *a:subprocess.check_call(a)
r('npx','esbuild','bridge.js','--bundle','--minify','--format=iife','--target=es2019','--alias:@apps-in-toss/web-framework=./fake_sdk.js','--outfile=bridge.fake.js','--log-level=error')
for g,app in (('blockpung','blockpung'),('dessertpung','dessertpung'),('stonetower','pungstonetower'),('hapchyeoten','tenpung')):
    r('python3','strip_os.py','../pungnyeon-site/os/'+g,'src_'+g)
    if g=='dessertpung': r('python3','patch_dessert.py','src_'+g)
    for tag,ex in (('tno',[]),('tid',['--ads','ait-ad-test-rewarded-id','ait-ad-test-interstitial-id','--test'])):
        r('python3','build.py','src_'+g,app,'bridge.fake.js',*ex); o=f'/home/claude/adtest/w/{tag}/{g}'; shutil.rmtree(o,ignore_errors=True); shutil.copytree('dist',o)
        p=o+'/index.html';h=open(p,encoding='utf-8').read();k,js=X[g];assert h.count(k)>=1;i=h.rindex(k);open(p,'w',encoding='utf-8').write(h[:i]+js+h[i:])
