import re,json,subprocess,os,sys
sys.path.insert(0,'.')
from en_dict import EN
src='/home/user/chulheelim30-cmyk/chulheelim30-cmyk.github.io/play/stonetower/index.html'
out=sys.argv[1]
s=open(src,encoding='utf8').read()
# CG: no ads -> no AD badge on item cards
_old="""      c.fillStyle = '#2b2b2b'; JE.roundRect(c, tx, iy + 3, 20, 13, 4); c.fill();
      c.fillStyle = '#fff'; c.font = `800 9px ${JE.FONT}`; c.fillText('AD', tx + 3.5, iy + 10);
      c.fillStyle = SUB; c.font = `700 11px ${JE.FONT}`; c.fillText(__t('광고로 받기'), tx + 25, iy + 10);"""
_old2=_old.replace("__t('광고로 받기')","'광고로 받기'")
_new="      c.fillStyle = SUB; c.font = `700 11px ${JE.FONT}`; c.fillText('눌러서 쓰기', tx, iy + 10);"
n=0
for o in (_old,_old2):
    if o in s: s=s.replace(o,_new); n+=1
assert n==1,n
# wrap korean scripts
def rep(m):
    b=m.group(2)
    if not re.search('[가-힣]',b) or 'src=' in m.group(1): return m.group(0)
    open('w/in.js','w',encoding='utf8').write(b)
    subprocess.run(['node','wrap.js','w/in.js','w/o.js','skip.json'],check=True,capture_output=True)
    return '<script%s>%s</script>'%(m.group(1),open('w/o.js',encoding='utf8').read())
s=re.sub(r'<script([^>]*)>(.*?)</script>',rep,s,flags=re.S)
rt=open('runtime.js',encoding='utf8').read()
d=json.dumps({'en':EN},ensure_ascii=False).replace('</','<\\/')
bridge=open('cg_bridge.js',encoding='utf8').read()
head=('<meta name="robots" content="noindex"><script id="i18n-v1">window.__I18N=%s;\nwindow.__LANG_FORCE="en";%s</script><script>%s</script>')%(d,rt.replace("l = /^ko/i.test(navigator.language || 'ko') ? 'ko' : 'en';","l = 'en';"),bridge)
assert s.count('<head>')==1
s=s.replace('<head>','<head>'+head,1)
os.makedirs(out,exist_ok=True)
open(out+'/game.html','w',encoding='utf8').write(s)
import shutil;shutil.copy(os.path.dirname(src)+'/icon.png',out+'/icon.png')
open(out+'/index.html','w',encoding='utf8').write(open('shell.html',encoding='utf8').read())
print(len(s))
