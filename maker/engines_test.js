// node engines_test.js ... pretends to be Gemini, Groq and OpenAI, lets each reach its limit, and checks who answers. Nothing leaves this machine
const http=require('http');let say={},seen=[];
http.createServer(async(q,s)=>{const c=[];for await(const d of q)c.push(d);const b=Buffer.concat(c),u=q.url,p=u.startsWith('/g/')?'gemini':u.startsWith('/q/')?'groq':'gpt',f=b.toString('latin1'),m=p==='gemini'?u.match(/models\/([^:]+)/)[1]:(f.match(/whisper-large-v3-turbo|whisper-large-v3|gpt-transcribe|gpt-oss-120b|gpt-6.1-terra/)||[])[0],ear=/transcriptions/.test(u)||f.includes('inlineData');
  seen.push((ear?'ear ':'mind ')+m);if(say.slow?.test(m))await new Promise(k=>setTimeout(k,15000));if(s.destroyed)return;const st=say[m]??say[p]??200;s.writeHead(st===200?200:st,{'content-type':'application/json',...(st===429&&{'retry-after':'50'})});if(st!==200)return s.end('{}');
  if(p==='gemini'){const j=JSON.parse(b);if(!m.includes('lite')&&j.generationConfig.thinkingConfig.thinkingLevel!=='LOW'||!q.headers['x-goog-api-key'])throw 1;const mt=j.contents[0].parts[1]?.inlineData?.mimeType;if(mt==='audio/mp4')throw 2}
  const T=say.text??'はい、わかりました。',J=JSON.stringify(ear?{text:T}:{grade:say.grade??'best',note:'n',better:'',en:'e'});
  s.end(JSON.stringify(p==='gemini'?{candidates:[{content:{parts:[{text:'x',thought:true},{text:J}]}}],usageMetadata:{promptTokenCount:900,candidatesTokenCount:60,thoughtsTokenCount:90}}:ear?{text:T}:p==='groq'?{choices:[{message:{content:J}}]}:{output:[{type:'reasoning'},{content:[{type:'output_text',text:J}]}],usage:{input_tokens:900,output_tokens:150}}))}).listen(8126,run);
Object.assign(process.env,{GEMINI_BASE:'http://localhost:8126/g/',GROQ_BASE:'http://localhost:8126/q/',OPENAI_BASE:'http://localhost:8126/o/',GEMINI_API_KEY:'x',GROQ_API_KEY:'x',OPENAI_API_KEY:'x',SPEAK_PASSCODE:'test',PATIENCE_EAR:'600',PATIENCE_MIND:'600'});
process.chdir(require('path').join(__dirname,'..'));const api=require('../api/speak.js'),eng=require('../api/_engines.js');let bad=0;console.error=()=>{};const print=console.log;console.log=(...a)=>String(a[0]).startsWith('speak ')||print(...a);
const go=async(method,body)=>new Promise(k=>{const s={setHeader(){},status(c){s.c=c;return s},json(j){k({c:s.c,...j})}};api({method,body},s)}),one=(more={})=>{seen=[];return go('POST',{code:'test',day:'2026-12-31',turn:0,audio:'AAAA',type:'audio/mp4',seconds:3,...more})};
const ok=(c,t,x)=>{console.log(c?'ok  ':'FAIL',t,c?'':JSON.stringify(x));if(!c)bad++};
async function run(){
  let r=await go('GET');ok(r.ready&&r.engines.join()==='Groq,Gemini,GPT','all three are there',r);
r=await one();ok(r.grade==='best'&&r.by.ear==='Groq'&&r.by.mind==='Groq'&&seen.length===2,'Groq first, and nobody else is asked',[r,seen]);
  say={'whisper-large-v3':429};r=await one();ok(r.by.ear==='Groq'&&seen.join().includes('turbo'),'big Whisper at its limit: small Whisper',seen);
  r=await one();ok(!seen.includes('ear whisper-large-v3'),'and the big one is not asked again at once',seen);eng.forget();
  say={groq:429};r=await one();ok(r.by.ear==='Gemini'&&r.by.mind==='Gemini','Groq at its limit: Gemini',[r,seen]);eng.forget();
  say={'gpt-oss-120b':429,gemini:402};r=await one();ok(r.by.ear==='Groq'&&r.by.mind==='GPT','only the judge of Groq at its limit, Gemini out: GPT judges, Groq still listens',r);eng.forget();
  say={gemini:429,groq:429};r=await one();ok(r.by.ear==='GPT'&&r.by.mind==='GPT'&&r.grade==='best','both at their limit: GPT',[r,seen]);eng.forget();
  say={groq:503};r=await one();ok(r.by.ear==='Gemini','Groq is down: Gemini',r);eng.forget();
  say={groq:403};r=await one();ok(r.by.ear==='Gemini'&&!seen.some(x=>x.includes('turbo')),'a wrong Groq key: Gemini, after one question',[r,seen]);eng.forget();
  say={slow:/whisper|oss/};let t=Date.now();r=await one();t=Date.now()-t;ok(r.by.mind==='Gemini'&&t<2500,'Groq hangs: somebody else answers, after '+t+' ms',r);t=Date.now();r=await one();t=Date.now()-t;ok(t<300,'and next time nobody waits for it: '+t+' ms',r);eng.forget();
  say={slow:/./};t=Date.now();r=await one();t=Date.now()-t;ok(r.c===502&&t<11500,'all of them hang: gives up after '+t+' ms',r);eng.forget();
  say={gemini:429,groq:429,gpt:429};r=await one();ok(r.c===429&&r.error==='money','all three at their limit: says so',r);say={};r=await one();ok(r.c===200,'and works again as soon as one does',r);eng.forget();
  say={text:'ご視聴ありがとうございました。'.repeat(8)};r=await one();ok(r.grade==='unclear'&&!seen.some(x=>x.startsWith('mind')),'made-up words are thrown away',r);
  say={text:'ご視聴ありがとうございました。'};r=await one();ok(r.grade==='unclear','what Whisper writes over silence is thrown away',r);
  say={text:'もう一度お願いします'};r=await one({ask:true});ok(r.ask==='repeat'&&seen.length===1,'once more: only the listener',seen);
  say={};r=await one({code:'no'});ok(r.c===401&&!seen.length,'no passcode, no call',r);
  process.env.ENGINES='gpt, groq';r=await one();ok(r.by.ear==='GPT','ENGINES changes the order',r);delete process.env.ENGINES;
  delete process.env.GEMINI_API_KEY;delete process.env.OPENAI_API_KEY;r=await one();ok(r.by.ear==='Groq','a service without a key is left out',r);delete process.env.GROQ_API_KEY;r=await go('GET');ok(r.ready===false,'no key at all: tapping',r);
  console.log('failures',bad);process.exit(bad?1:0)}
