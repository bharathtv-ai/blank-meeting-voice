"""Lists every word of a meeting that has no English for the long press yet.

python3 cover.py cases/NAME.py        only the lines where something is missing
python3 cover.py cases/NAME.py -a     every line, with the meaning of each word
"""
import re,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent;D={}
for w in runpy.run_path(str(H/'words.py'))['W']:D[w[1]]=D[w[3]]=w[4]
for l in (H/'gloss.txt').read_text().splitlines():
  k,v=l.split('|');D[k]=v
K=sorted(D,key=len,reverse=True)
def cut(t):
  o=[];b='';i=0
  while i<len(t):
    k=next((k for k in K if t.startswith(k,i)),None)
    if k:
      if b:o.append((b,None));b=''
      o.append((k,D[k]));i+=len(k)
    else:b+=t[i];i+=1
  return o+([(b,None)] if b else [])
T=[]
for it in runpy.run_path(sys.argv[1])['CASE']['items']:T+=[it[1]] if isinstance(it,tuple) else [o[0] for o in it['opts']]
n=0
for t in T:
  s=cut(t);miss=[x for x,v in s if v is None and re.sub('プリヤさん|ですかね?|でした|です|ました|ます|それ|[え、あ。？！はがをにでもとのよねかへ 0-9A-Za-z]','',x)];n+=bool(miss)
  if miss or '-a' in sys.argv:print('MISSING' if miss else 'ok     ',' '.join(f'{x}={v}' if v else f'[{x}]' for x,v in s))
print(len(T),'lines read,',n,'with something missing')
