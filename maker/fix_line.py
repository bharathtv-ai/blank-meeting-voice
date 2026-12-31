"""Records one line of a finished meeting again, without touching the rest. Run it in this folder:

python3 fix_line.py NAME "the line, as it is in the script" "the line in kana" "what must be heard, for example こけ|コケ"

It changes out/NAME.mp3 and out/NAME.json. Then: python3 add_day.py NAME DATE --recorded
"""
import json,re,subprocess,sys
import scipy.signal as sg
from faster_whisper import WhisperModel
from gen import np,say
name,ja,kana,must=sys.argv[1:5];SR=44100;W=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=2)
V=dict(T=9,S=8,Y=7,K=3,H=2,M=5,U=4,G=1,Z=0) # the voices of build_case.py
j=json.load(open(f'out/{name}.json'));x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f'out/{name}.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,dtype='float32').copy()
L=[l for s in j['steps'] for l in s['lines'] if l['ja']==ja];assert len(L)==1,'this line is there %d times'%len(L);l=L[0];room=l['e']-l['s']+.35
hear=lambda a:''.join(q.text for q in W.transcribe(sg.resample_poly(a,160,441).astype('float32'),language='ja',beam_size=3)[0]);rms=lambda a:np.sqrt((a[np.abs(a)>.02]**2).mean())
for i in range(30):
  a=say(kana,V[l['w']],.93);k=np.where(np.abs(a)>.012)[0];a=a[max(0,k[0]-900):k[-1]+2500];h=hear(a);good=bool(re.search(must,h)) and len(a)/SR<=room;print('ok ' if good else '-  ',round(len(a)/SR,2),'of',round(room,2),h,flush=True)
  if good:break
else:sys.exit('no good take in 30 tries')
a=a*(.09/rms(a));t=np.arange(int(.18*SR))/SR;ir=np.random.default_rng(3).normal(size=len(t))*np.exp(-t*34);ir/=np.sqrt((ir**2).sum());a=a+.1*sg.fftconvolve(a,ir)[:len(a)];a=np.tanh(a*1.5)/1.5
p,q=int(l['s']*SR),int((l['e']+.05)*SR);a=(a*(rms(x[p:q])/rms(a))).astype('float32');x[p-200:q]=0;x[p:p+len(a)]=a;l['e']=round(l['s']+len(a)/SR,2)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k',f'out/{name}.mp3'],input=x.tobytes(),check=True);json.dump(j,open(f'out/{name}.json','w'),ensure_ascii=False,indent=1);print('in the meeting now:',l)
