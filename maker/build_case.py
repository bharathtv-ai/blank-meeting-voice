# python3 build_case.py cases/NAME.py OUTDIR ... writes OUTDIR/NAME.mp3 and OUTDIR/NAME.json
from gen import *;import runpy,sys,difflib,pyopenjtalk,re,subprocess,scipy.signal as sg
from faster_whisper import WhisperModel
s_,t_=s,t # gen's names, reused below
W=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=2);SR=44100;rng=np.random.default_rng(3)
kana=lambda x:re.sub(r'[^ァ-ヺ]','',pyopenjtalk.g2p(x,kana=True)).replace('ヅ','ズ')
V=dict(T=9,S=8,Y=7,K=3,H=2,M=5,U=4,G=1,Z=0,R=6)
EN='R' # these people speak English
low=lambda x:re.sub('[^a-z ]','',x.lower().replace('-',' '))
def sayen(txt,sid,sp):
  g=s_.GenerationConfig();g.sid=sid;g.speed=sp;g.num_steps=10;g.extra={'lang':'en'};return np.array(t_.generate(txt,g).samples,dtype=np.float32)
S=[runpy.run_path(sys.argv[1])['CASE']];OUT=sys.argv[2];subprocess.run(['mkdir','-p',OUT],check=True)
cache={}
def rec(w,d,k,sp):
  if (w,d) in cache:return cache[w,d]
  b=None
  for t in range(10):
    e=w in EN;f=low if e else kana;a=(sayen if e else say)(k or d,V[w],sp);h=''.join(x.text for x in W.transcribe(sg.resample_poly(a,160,441).astype('float32'),language='en' if e else 'ja',beam_size=3)[0])
    r=difflib.SequenceMatcher(None,f(d),f(h)).ratio()
    if ('こけてまして' in d and not re.search('こけ|コケ',h)) or ('木曜' in d and '木曜' not in h):r-=.5
    if not b or r>b[0]:b=(r,a,h)
    if r>.96 or (t>2 and b[0]>.9):break
  if b[0]<.97:print(w,round(b[0],2),d,'=>',b[2],flush=True)
  a=b[1];ix=np.where(np.abs(a)>.012)[0];a=a[max(0,ix[0]-900):ix[-1]+2500];a=a*(.09/np.sqrt((a[np.abs(a)>.02]**2).mean()))
  if w=='G':a=sg.resample_poly(a,100,114)
  cache[w,d]=a;return a
out=[]
for s in S:
  buf=np.zeros(SR*500);cur=.5
  def put(a):
    global cur
    p=int(cur*SR);buf[p:p+len(a)]+=a;r=(round(cur,2),round(cur+len(a)/SR,2));cur=r[1];return r
  steps=[];lines=[];bu=put(rec('G','ブッブー！','ぶっ、ぶー！',.9));cur+=.9
  for it in s['items']:
    if isinstance(it,tuple):
      w,d,k,sp,en=it;a,e=put(rec(w,d,k,sp));lines.append(dict(w=w,ja=d,en=en,s=a,e=e));cur+=.45
    else:
      cur+=.9;o=[]
      for ja,ro,en,v,n,k in it['opts']:
        x=dict(ja=ja,ro=ro,en=en,v=v,note=n)
        if v:x['s'],x['e']=put(rec('U',ja,k,.93));cur+=.9
        o.append(x)
      bja,bk=next((z[0],z[5] or z[0]) for z in it['opts'] if z[3]==2)
      tip=put(rec('G','こういう時は、'+bja[:-1]+'、と言いましょう。','こういうときは、'+bk[:-1]+'、と、いいましょう。',1.0));cur+=.9
      steps.append(dict(lines=lines,ask=it['ask'],opts=o,tip=tip));lines=[]
  assert not lines
  pops=[]
  for wd,ws,w,an,ak,en in s['pops']:
    q=f'すみません、「{wd}」って何ですか？'
    qa=put(rec('U',q,f'すみません、{ws}って、なんですか。',.95));cur+=.9;aa=put(rec(w,an,ak,.95));cur+=.9
    pops.append(dict(w=w,key='こけて' if wd=='こける' else wd,word=wd,q=q,a=an,en=en,qs=qa,as_=aa))
  x=buf[:int((cur+.5)*SR)];t=np.arange(int(.18*SR))/SR;ir=rng.normal(size=len(t))*np.exp(-t*34);ir/=np.sqrt((ir**2).sum())
  y=x+.1*sg.fftconvolve(x,ir)[:len(x)];y=np.tanh(y*1.5)/1.5;y*=.8/np.abs(y).max()
  subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','1','-i','-','-b:a','80k',f"{OUT}/{s['id']}.mp3"],input=y.astype('float32').tobytes(),check=True)
  out.append(dict(id=s['id'],title=s['title'],job=s['job'],role=s['role'],brief=s['brief'],buzz=bu,people=[dict(w=a,name=b,job=c) for a,b,c in s['people']],steps=steps,pops=pops,words=s['words']))
  print(s['id'],round(len(x)/SR),'s',len(steps),'turns')
json.dump(out[0],open(f"{OUT}/{out[0]['id']}.json",'w'),ensure_ascii=False,indent=1)
