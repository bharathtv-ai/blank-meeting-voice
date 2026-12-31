# Used by setup.sh: puts the voice model together in m/ out of the npm packages in $ST
import re,base64,json,glob,os
ST=os.environ.get('ST','/tmp/st')
src=open(glob.glob(ST+'/3sln-donki-lle-voice-multi-0*/package/voice.js')[0]).read()
d=json.loads(src[src.index('{'):src.rindex('}')+1]); os.makedirs('m',exist_ok=True)
for n,f in d['files'].items():
  b=b''
  for p in f['parts']:
    m=re.match(r'@3sln/(donki-lle-voice-multi(?:-\d)?)@[\d.]+/(.*)',p)
    t=open(f'{ST}/3sln-{m[1]}-0.1.1/package/{m[2]}').read()
    b+=base64.b64decode(t[t.index('"')+1:t.rindex('"')])
  assert len(b)==f['size'],n
  open('m/'+n,'wb').write(b)
