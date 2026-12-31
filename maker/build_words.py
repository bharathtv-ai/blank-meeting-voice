# python3 build_words.py OUTDIR ... one small mp3 per word: Priya asks in Japanese, Mori answers in English. Existing files are kept
import sys,os,json,re,difflib,subprocess,pyopenjtalk,scipy.signal as sg
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gen import *;from words import W
from faster_whisper import WhisperModel
O=sys.argv[1];os.makedirs(O+'/words',exist_ok=True);J=O+'/words.json';old={x['id']:x for x in json.load(open(J))} if os.path.exists(J) else {}
M=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=2);SR=44100
kana=lambda x:re.sub(r'[^ァ-ヺ]','',pyopenjtalk.g2p(x,kana=True)).replace('ヅ','ズ');low=lambda x:re.sub('[^a-z ]','',x.lower())
def en(txt):
  g=s.GenerationConfig();g.sid=5;g.speed=.95;g.num_steps=10;g.extra={'lang':'en'};return np.array(t.generate(txt,g).samples,dtype=np.float32)
def good(mk,want,lang,f):
  b=None
  for _ in range(3):
    a=mk();h=''.join(x.text for x in M.transcribe(sg.resample_poly(a,160,441).astype('float32'),language=lang,beam_size=2)[0]);r=difflib.SequenceMatcher(None,f(want),f(h)).ratio()
    if not b or r>b[0]:b=(r,a,h)
    if r>.95:break
  if b[0]<.93:print(round(b[0],2),want,'=>',b[2],flush=True)
  a=b[1];i=np.where(np.abs(a)>.012)[0];a=a[max(0,i[0]-900):i[-1]+2500];return a*(.09/np.sqrt((a[np.abs(a)>.02]**2).mean()))
out=[]
for id,w,k,key,e,more in W:
  say_en=e[0].upper()+e[1:]+(' ' if e[-1] in '?!' else '. ')+more;q='すみません、「%s」って何ですか？'%w
  if id in old and old[id]['say']==say_en and os.path.exists(f'{O}/words/{id}.mp3'):out.append(old[id]);continue
  a=good(lambda:say('すみません、%sって、なんですか。'%k,4,.95),q,'ja',kana);b=good(lambda:en(say_en),say_en,'en',low)
  x=np.concatenate([np.zeros(3000),a,np.zeros(int(.45*SR)),b,np.zeros(int(.35*SR))]);y=np.tanh(x*1.5)/1.5;y*=.8/np.abs(y).max()
  subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','1','-i','-','-b:a','64k',f'{O}/words/{id}.mp3'],input=y.astype('float32').tobytes(),check=True)
  out.append(dict(id=id,w=w,key=key,en=e,say=say_en,mid=round((3000+len(a))/SR+.3,2)))
from furigana import ruby
for x in out:x['f']=ruby(x['w'])
open(J,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in out)+'\n]\n');print(len(out),'words')
print(' '.join(x['f'] for x in out))
