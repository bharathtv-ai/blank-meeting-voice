# python3 furigana.py ../public/days/*.json ... adds furigana ("f": {漢字|かんじ}) and hard words ("g") to each day
import json,re,sys,pyopenjtalk
K=re.compile(r'[一-龯々]');hira=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
# readings the dictionary gets wrong or splits badly
FIX={'何か':'なに|か','御社':'おんしゃ','今日':'きょう','昨日':'きのう','十分':'じゅっぷん','二時':'にじ','三回':'さんかい','木曜日':'もくようび','木曜':'もくよう','金曜':'きんよう','金曜日':'きんようび','件':'けん','何件':'なんけん','修正済み':None,'今週中':'こんしゅうちゅう','手順書':'てじゅんしょ','2秒':None,'開きます':'ひら','その日':None,'回帰':'かいき','来週':'らいしゅう','朝会':'あさかい','方':'ほう','私':'わたし','一日':'いちにち','一回':'いっかい','一度':'いちど','一つ':'ひと','何曜':'なんよう','夜間':'やかん','部署名':'ぶしょめい','機種変':'きしゅへん','二段階認証':'にだんかいにんしょう','早い':'はや','山本':'やまもと','鈴木':'すずき','夕方':'ゆうがた','弾':'はじ','入れました':'はい','入れない':'はい','入れなくて':'はい','外す':'はず','何日':'なんにち','何ですか':'なん','何を':'なに','当たり前':None,'本番反映':'ほんばんはんえい','検証環境':'けんしょうかんきょう','検索条件':'けんさくじょうけん','仕様変更':'しようへんこう','在庫':'ざいこ','連携':'れんけい','後で':'あと','お先に':None,'今年':'ことし','定例':'ていれい','3日':None,'月曜日':'げつようび','毎日':'まいにち','切り分け':None,'情シス':None,'明日':'あした','納期':'のうき','1台':None,'入りません':None,'間に合':None,'代替機':'だいたいき','年明け':None,'その間に':None,'皆さん':None,'お年':None,'来年':'らいねん','初耳':'はつみみ','認証エラー':None,'機種':'きしゅ','いただけますか':None,'端末':'たんまつ'}
SPECIAL={'30分':'{30分|さんじゅっぷん}','80パーセント':'{80|はちじゅっ}パーセント','2回':'{2回|にかい}','3回':'{3回|さんかい}','5回':'{5回|ごかい}','5分':'{5分|ごふん}','1日':'{1日|いちにち}','2日':'{2日|ふつか}','4日':'{4日|よっか}','5日':'{5日|いつか}','12日':'{12日|じゅうににち}','13日':'{13日|じゅうさんにち}','15日':'{15日|じゅうごにち}','20日':'{20日|はつか}','22日':'{22日|にじゅうににち}','1週間後':'{1週間後|いっしゅうかんご}','1万件':'{1万件|いちまんけん}','300件':'{300件|さんびゃっけん}','2時':'{2時|にじ}','9時':'{9時|くじ}','10時':'{10時|じゅうじ}','1枚':'{1枚|いちまい}','今日中':'{今日中|きょうじゅう}','した方は':'した{方|かた}は','開いてあります':'{開|ひら}いてあります','3日':'{3日|みっか}','切り分け':'{切|き}り{分|わ}け','情シス':'{情|じょう}シス','1台':'{1台|いちだい}','入りません':'{入|はい}りません','間に合':'{間|ま}に{合|あ}','年明け':'{年明|としあ}け','その間に':'その{間|あいだ}に','皆さん':'{皆|みな}さん','お年':'お{年|とし}','認証エラー':'{認証|にんしょう}エラー','いただけますか':'いただけますか','少し':'{少|すこ}し','修正済み':'{修正済|しゅうせいず}み','2秒':'2{秒|びょう}','開きます':'{開|ひら}きます','その日':'その{日|ひ}','200人':'200{人|にん}','当たり前':'{当|あ}たり{前|まえ}','お先に':'お{先|さき}に','一つ':'{一|ひと}つ','早い':'{早|はや}い','入れました':'{入|はい}れました','入れない':'{入|はい}れない','入れなくて':'{入|はい}れなくて','外す':'{外|はず}す','何ですか':'{何|なん}ですか','何を':'{何|なに}を','何か':'{何|なに}か','後で':'{後|あと}で','パスワードを入れて':'パスワードを{入|い}れて','パスワードを入れると':'パスワードを{入|い}れると'}
keys=sorted(set(FIX)|set(SPECIAL),key=len,reverse=True)
def split(w,r):
  # keep okurigana outside the ruby
  m=re.match(r'^([^一-龯々]*)(.*?)([^一-龯々]*)$',w,re.S);a,b,c=m[1],m[2],m[3];r=hira(r)
  if a and r.startswith(hira(a)):r=r[len(a):]
  if c and r.endswith(hira(c)):r=r[:-len(c)]
  mid=re.match(r'^([一-龯々]+)([ぁ-ん]+)([一-龯々]+)$',b)
  if mid:
    x=re.match('^(.+?)'+mid[2]+'(.+)$',r)
    if x:return a+'{%s|%s}%s{%s|%s}'%(mid[1],x[1],mid[2],mid[3],x[2])+c
  return a+'{%s|%s}'%(b,r)+c
def ruby(s):
  out='';buf=''
  def flush(t):
    if not K.search(t):return t
    if re.search(r'\d',t):return ''.join(x if x.isdigit() else flush(x) for x in re.split(r'(\d+)',t))
    o=''
    for w in pyopenjtalk.run_frontend(t):
      o+=split(w['string'],w['read'].replace('’','')) if K.search(w['string']) else w['string']
    return o
  i=0
  while i<len(s):
    k=next((k for k in keys if s.startswith(k,i)),None)
    if k:out+=flush(buf)+(SPECIAL.get(k) or '{%s|%s}'%(k,FIX[k]));buf='';i+=len(k)
    else:buf+=s[i];i+=1
  out=out+flush(buf)
  plain=re.sub(r'\{(.*?)\|.*?\}',r'\1',out)
  norm=lambda x:x.translate(str.maketrans({chr(c+0xfee0):chr(c) for c in range(33,127)}))
  assert norm(plain)==norm(s),(s,plain)
  return out if plain==s else norm(out) if norm(out) and re.sub(r'\{(.*?)\|.*?\}',r'\1',norm(out))==norm(s) else out
GL={'検証環境':'test environment','権限':'access rights','申請':'official request','進捗':'progress','実装':'building it in code','報告':'report','予定':'plan','確認':'check','連絡':'contact','承知':'understood (polite)','迷惑':'trouble','申し訳':'excuse, apology','解除':'removing a lock','仕様':'the spec, the design','残念':'pity','追加':'adding','部署名':'department name','プルダウン':'dropdown','検索':'search','忙しい':'busy','忙しかった':'was busy','困って':'in trouble, stuck','助かり':'it helps me','結構です':'no thank you','失礼':'excuse me, goodbye','頑張り':'do my best','無理':'impossible','決めて':'decide','苦労':'hard work (boss to staff)','当たり前':'of course, obvious','間違って':'wrong','遅く':'late','気をつけて':'be careful','全然':'not at all','お待たせ':'kept you waiting','どうされましたか':'what happened? (polite)','大変':'hard, tough','エラー':'error','お待ち':'wait (polite)','と申します':'my name is (polite)','考えて':'think about','たぶん':'maybe','とにかく':'anyway, just','お先に':'before you'}
if __name__=='__main__':
  pairs={}
  for p in sys.argv[1:]:
    d=json.load(open(p))
    for st in d['steps']:
      for x in st['lines']+st['opts']:x['f']=ruby(x['ja'])
      for o in st['opts']:
        o['g']=[[k,v] for k,v in GL.items() if k in o['ja']]
    for q in d.get('pops',[]):q['qf']=ruby(q['q']);q['af']=ruby(q['a'])
    json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
    for t in re.findall(r'"(?:f|qf|af)": "(.*?)"',json.dumps(d,ensure_ascii=False)):
      for a,b in re.findall(r'\{(.*?)\|(.*?)\}',t):pairs.setdefault((a,b),t)
  for (a,b),t in sorted(pairs.items()):print(a,b,end='  ')
