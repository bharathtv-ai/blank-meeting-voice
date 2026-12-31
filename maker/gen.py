# The voice: say(text, voice number, speed) gives the sound. All makers of sound import it. Run alone, it speaks one sentence in every voice
import sherpa_onnx as s,numpy as np,json,sys
c=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(*['m/'+x for x in('duration_predictor.onnx','text_encoder.onnx','vector_estimator.onnx','vocoder.onnx','tts.json','unicode_indexer.bin','voice.bin')]),num_threads=2))
t=s.OfflineTts(c);print(t.sample_rate,t.num_speakers)
def say(txt,sid,speed):
  g=s.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=10;g.extra={'lang':'ja'}
  a=t.generate(txt,g);return np.array(a.samples,dtype=np.float32)
if __name__=='__main__':
  for i in range(t.num_speakers):
    a=say('昨日のリリースの件、ログを見てみないと、なんとも言えないですね。',i,1.0)
    f=np.abs(np.fft.rfft(a*1.0));w=int(.04*t.sample_rate);p=[]
    for k in range(0,len(a)-w,w):
      x=a[k:k+w]
      if np.abs(x).max()<.08:continue
      r=np.correlate(x,x,'full')[w-1:];lo,hi=t.sample_rate//350,t.sample_rate//70
      p.append(t.sample_rate/(lo+r[lo:hi].argmax()))
    print(i,round(len(a)/t.sample_rate,2),'f0',round(np.median(p)),'peak',a.max())
