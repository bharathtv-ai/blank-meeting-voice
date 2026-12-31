# python3 again.py ... public/again/VOICE.mp3: what a colleague says when Priya could not be understood
import os,sys,re,difflib,subprocess,runpy
import scipy.signal as sg,pyopenjtalk
from gen import *
from faster_whisper import WhisperModel
V=dict(T=9,S=8,Y=7,K=3,H=2,M=5,Z=0,R=6);O='../public/again';os.makedirs(O,exist_ok=True)
SAY=dict(T='すみません、もう一度、お願いします。',R='Sorry, could you say that again?')
M=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=2)
kana=lambda x:re.sub(r'[^ァ-ヺ]','',pyopenjtalk.g2p(x,kana=True)).replace('ヅ','ズ');low=lambda x:re.sub('[^a-z ]','',x.lower())
for w,sid in V.items():
  e=w=='R';txt=SAY.get(w,SAY['T']);f=low if e else kana;b=None
  for _ in range(6):
    if e:g=s.GenerationConfig();g.sid=sid;g.speed=.95;g.num_steps=10;g.extra={'lang':'en'};a=np.array(t.generate(txt,g).samples,dtype=np.float32)
    else:a=say(txt,sid,.95)
    h=''.join(x.text for x in M.transcribe(sg.resample_poly(a,160,441).astype('float32'),language='en' if e else 'ja',beam_size=3)[0]);r=difflib.SequenceMatcher(None,f(txt),f(h)).ratio()
    if not b or r>b[0]:b=(r,a,h)
    if r>.96:break
  a=b[1];i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-900):i[-1]+2500];a=a*(.09/np.sqrt((a[np.abs(a)>.02]**2).mean()));y=np.tanh(np.concatenate([np.zeros(3000),a,np.zeros(6000)])*1.5)/1.5;y*=.8/np.abs(y).max()
  subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','1','-i','-','-b:a','64k',f'{O}/{w}.mp3'],input=y.astype('float32').tobytes(),check=True);print(w,round(b[0],2),b[2])
