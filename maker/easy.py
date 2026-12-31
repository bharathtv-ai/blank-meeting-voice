"""Short way to write a meeting. The reading aloud, the romaji and the word list are filled in by themselves.

from easy import *
CASE=case('id','Title','Job','You are Priya, developer','What happens, in English.',[('K','Kobayashi','Client'),('T','Tanaka','Your manager')],['納期','端末'],[
L('K','納期は、大丈夫ですか。','Is the deadline all right?'),
T('What Priya has to do, in English.',
 ('best reply','English','why'),('nice reply','English','why'),('bad reply','English','why'),('bad reply','English','why')),
])
The words must be in WORDS below. A reading that comes out wrong is corrected in furigana.py.
"""
import json,re,pyopenjtalk
from pathlib import Path
from furigana import ruby,SPECIAL,FIX,keys
# every office word that has been in a meeting: word -> reading and meaning
WORDS={}
for f in sorted((Path(__file__).resolve().parent.parent/'public/days').glob('*.json')):
  for w,r,m in json.loads(f.read_text())['words']:WORDS.setdefault(w,(r,m))
SAY={'VPN':'ブイピーエヌ','API':'エーピーアイ'}
def kana(s):
  s=re.sub(r'\{(.*?)\|(.*?)\}',r'\2',ruby(s))
  for a,b in SAY.items():s=s.replace(a,b)
  assert not re.search('[0-9一-龯]',s),s # a number or a kanji without a reading: add it to SPECIAL in furigana.py
  return s
ROW=dict(zip('アイウエオカキクケコガギグゲゴサシスセソザジズゼゾタチツテトダヂヅデドナニヌネノハヒフヘホバビブベボパピプペポマミムメモヤユヨラリルレロワヲンヴ','a i u e o ka ki ku ke ko ga gi gu ge go sa shi su se so za ji zu ze zo ta chi tsu te to da ji zu de do na ni nu ne no ha hi fu he ho ba bi bu be bo pa pi pu pe po ma mi mu me mo ya yu yo ra ri ru re ro wa wo n vu'.split()))
SMALL={'ャ':'ya','ュ':'yu','ョ':'yo','ァ':'a','ィ':'i','ゥ':'u','ェ':'e','ォ':'o'}
def hepburn(k):
  k=''.join(chr(ord(c)+96) if 'ぁ'<=c<='ゖ' else c for c in k);o='';i=0
  while i<len(k):
    c=k[i]
    if c=='ッ':o+='*'
    elif c=='ー':o+=o[-1:]
    elif c in SMALL:
      v=SMALL[c];b=o[:-1] if o else ''
      if c in 'ャュョ':o=(b if b.endswith(('sh','ch','j')) else b+'y')+(v[1:] if b.endswith(('sh','ch','j')) else v[1:])
      else:o=(b if o[-1:] in 'aiueo' else o)+v
    elif c in ROW:o+=("’" if o.endswith('n') and k[i-1]=='ン' and ROW[c][0] in 'aiueoy' else '')+ROW[c]
    else:o+=c
    i+=1
  return o # * is a small っ, and doubles the next letter
SPLIT={'ninshoueraa':'ninshou eraa','kenshoukankyou':'kenshou kankyou','honbanhanei':'honban han’ei','nidankaininshou':'nidankai ninshou','shiyouhenkou':'shiyou henkou','buipiienu':'bui-pii-enu','eepiiai':'API','itadakemasuka':'itadakemasu ka','yoroshikuonegaishimasu':'yoroshiku onegai shimasu','haji kare':'hajikare','mania i':'maniai','mania wa':'maniawa','soredake':'sore dake','sanga':'san ga','ganai':'ga nai','sakini':'saki ni','seija':'sei ja',' san ':'-san ','naniwo':'nani wo','tesutochuude':'tesuto-chuu de','shitakataha':'shita kata wa','ettaini':'ettai ni','ontouni':'ontou ni','isoga naide':'isoganaide',' san,':'-san,','yoteidoori':'yotei doori','deshimasu':'de shimasu','houde':'hou de','enara':'e nara','shuuseinara':'shuusei nara','arutoki':'aru toki','hiraitearimasu':'hiraite arimasu','suzuki':'Suzuki','tanaka':'Tanaka','satou':'Satou','kobayashi':'Kobayashi','yamamoto':'Yamamoto','takahashi':'Takahashi','mori-san':'Mori-san','puriya':'Puriya','De wa,':'Dewa,','de wa,':'dewa,'}
def tokens(s):
  i=0;buf=''
  def words(t):
    for w in pyopenjtalk.run_frontend(t) if t else []:yield w['string'],(w['pron'] if len(w['string'])>1 and w['string'][-1]=='は' else w['read']).replace('’',''),w['pos'],w['pos_group1']
  while i<len(s):
    k=next((k for k in keys if s.startswith(k,i)),None)
    if k:
      yield from words(buf);buf='';r=re.sub(r'\{(.*?)\|(.*?)\}',r'\2',SPECIAL.get(k) or FIX[k]);yield k,r,'名詞' if not re.search('[ぁ-ん]$',k) else '語',''
      i+=len(k)
    else:buf+=s[i];i+=1
  yield from words(buf)
def romaji(s):
  out=[];pre=''
  for w,r,p,g in tokens(s):
    if p=='記号' or re.fullmatch('[、。？！]',w):
      out.append({'、':',','。':'.','，':',','．':'.','？':'?','！':'!','?':'?','!':'!'}.get(w,''));continue
    h=hepburn(r)
    if p=='助詞':h={'は':'wa','へ':'e','を':'wo'}.get(w,h)
    if p=='接頭詞':pre+=h;continue
    h=pre+h;pre=''
    glue=(p=='助動詞' and w not in('です','でし','でしょ','だ','だっ','な','ん')) or (p=='動詞' and g=='接尾') or (p=='助詞' and g=='接続助詞' and w in('て','で','ば','ちゃ')) or (p=='名詞' and g=='接尾')
    if w=='ん' and out and out[-1].endswith('mase'):glue=True
    if out and glue and out[-1] and out[-1][-1] not in ',.?!':out[-1]+=('-' if w=='さん' else '')+h
    else:out.append(h)
  t='';
  for x in out:t+=x if x in ',.?!' else ' '+x
  t=re.sub(r'\*(\s?)(.)',lambda m:m[1]+('t' if m[2]=='c' else m[2])+m[2],t).replace('*','')
  for a,b in SPLIT.items():t=t.replace(a,b)
  t=re.sub(r'(^|[.?!])\s*(\w)',lambda m:m[1]+(' ' if m[1] else '')+m[2].upper(),t.strip())
  return re.sub(r'\.$','',t)
L=lambda w,ja,en,speed=.93:(w,ja,kana(ja),speed,en)
T=lambda ask,*o:dict(ask=ask,opts=[(ja,romaji(ja),en,v,why,kana(ja) if v else None) for (ja,en,why),v in zip(o,(2,1,0,0),strict=True)])
def case(id,title,job,role,brief,people,words,items):
  miss=[w for w in words if w not in WORDS];assert not miss,miss
  return dict(id=id,title=title,job=job,role=role,brief=brief,people=people,items=items,pops=[],words=[(w,*WORDS[w]) for w in words])
