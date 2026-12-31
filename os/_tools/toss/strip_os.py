"""원스토어판(os/<게임>)에서 원스토어 연결부를 떼어 공통 원본으로: python3 strip_os.py <os/게임> <출력폴더>"""
import re,sys,os,shutil
s,o=sys.argv[1:3]; shutil.rmtree(o,ignore_errors=True); shutil.copytree(s,o)
p=o+'/index.html'; h=open(p,encoding='utf-8').read()
h,n=re.subn(r'<meta name="robots" content="noindex">(<script>/\*FITPOP_V1.*?</script>\s*)?<script>window\.OS_CFG=.*?</script><script>/\* (?:ONESTORE_BRIDGE|AD_POLICY).*?</script>',lambda m:m.group(1) or '',h,count=1,flags=re.S)
assert n==1 and 'onestore' not in h.lower(), (n,[m.start() for m in re.finditer('onestore',h.lower())][:5])
open(p,'w',encoding='utf-8').write(h); print('ok',len(h))
