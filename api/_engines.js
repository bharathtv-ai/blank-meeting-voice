// Who listens and who judges. When one has reached its limit, the next takes over by itself, and the first is tried again later.
// Nobody may keep her waiting: when one has not answered after a moment (PATIENCE), the next is asked as well, and the faster answer wins.
// A service without a key in the Vercel settings is left out. ENGINES changes the order. Groq is first because it is by far the fastest: on 31 December 2026 Gemini 3.8 Flash did not answer within 8 seconds.
const E=process.env,G=E.GEMINI_BASE||'https://generativelanguage.googleapis.com/v1beta/',Q=E.GROQ_BASE||'https://api.groq.com/openai/v1/',O=E.OPENAI_BASE||'https://api.openai.com/v1/';
const KEYS={groq:()=>E.GROQ_API_KEY,gemini:()=>E.GEMINI_API_KEY,gpt:()=>E.OPENAI_API_KEY},NAMES={gemini:'Gemini',groq:'Groq',gpt:'GPT'};
const EXT={'audio/webm':'webm','audio/mp4':'mp4','audio/ogg':'ogg','audio/wav':'wav'};
class Bad extends Error{constructor(status,wait){super('status '+status);this.status=status;this.wait=wait}}
const call=async(url,o,ms)=>{const r=await fetch(url,{...o,method:'POST',signal:ms});if(!r.ok)throw new Bad(r.status,Number(r.headers.get('retry-after'))||0);return r.json()};
const json=(url,headers,body,ms)=>call(url,{headers:{'content-type':'application/json',...headers},body:JSON.stringify(body)},ms),bearer=k=>({authorization:'Bearer '+k});
// in: { audio (base64), kind, sec, words, english }. The word hints are work words, never the replies: hints that give the answer would make a wrong reply look right
const HEAR='Write down exactly what the speaker says, in Japanese script. The speaker is a learner of Japanese in a meeting at an IT office. Keep mistakes, do not correct, complete or translate anything. If there is no speech, answer with an empty text.';
const gemini=async(model,parts,schema,ms,price)=>{
  const r=await json(G+'models/'+model+':generateContent',{'x-goog-api-key':KEYS.gemini()},{contents:[{role:'user',parts}],generationConfig:{responseMimeType:'application/json',responseJsonSchema:schema,maxOutputTokens:2000,...(!model.includes('lite')&&{thinkingConfig:{thinkingLevel:'LOW'}})}},ms),
    t=(r.candidates?.[0]?.content?.parts||[]).filter(p=>!p.thought).map(p=>p.text||'').join(''),u=r.usageMetadata||{};
  return{data:JSON.parse(t),cost:((u.promptTokenCount||0)*price[0]+((u.candidatesTokenCount||0)+(u.thoughtsTokenCount||0))*price[1])/1e6}};
const TEXT={type:'object',required:['text'],properties:{text:{type:'string'}}};
const geminiEar=(model,price)=>async(a,ms)=>{const r=await gemini(model,[{text:HEAR+' Words that may come up: '+a.words.join('、')},{inlineData:{mimeType:a.kind==='audio/mp4'?'audio/m4a':a.kind,data:a.audio}}],TEXT,ms,price);return{text:r.data.text,cost:r.cost}};
const whisper=(base,key,model,minute,more)=>async(a,ms)=>{
  const f=new FormData();f.append('file',new Blob([Buffer.from(a.audio,'base64')],{type:a.kind}),'reply.'+EXT[a.kind]);f.append('model',model);more(f,a);
  return{text:(await call(base+'audio/transcriptions',{headers:bearer(key()),body:f},ms)).text,cost:a.sec/60*minute}};
const groqEar=model=>whisper(Q,KEYS.groq,model,0,(f,a)=>{f.append('language',a.english?'en':'ja');f.append('temperature','0');f.append('prompt',a.words.slice(0,30).join('、'))});
const gptEar=whisper(O,KEYS.gpt,'gpt-transcribe',.0045,(f,a)=>{f.append('languages[]','ja');if(a.english)f.append('languages[]','en');for(const w of a.words)f.append('keywords[]',w);f.append('prompt','A learner of Japanese speaks in a meeting at an IT office.')});
const geminiMind=(model,price)=>(q,ms)=>gemini(model,[{text:q.rules+'\n\n'+q.input}],q.schema,ms,price);
const groqMind=async(q,ms)=>{const r=await json(Q+'chat/completions',bearer(KEYS.groq()),{model:'openai/gpt-oss-120b',reasoning_effort:'low',max_completion_tokens:1500,messages:[{role:'system',content:q.rules},{role:'user',content:q.input}],response_format:{type:'json_schema',json_schema:{name:q.name,strict:true,schema:q.schema}}},ms);return{data:JSON.parse(r.choices[0].message.content),cost:0}};
const gptMind=async(q,ms)=>{const r=await json(O+'responses',bearer(KEYS.gpt()),{model:'gpt-6.1-terra',store:false,reasoning:{effort:'low'},max_output_tokens:1500,instructions:q.rules,input:q.input,text:{format:{type:'json_schema',name:q.name,strict:true,schema:q.schema}}},ms);
  return{data:JSON.parse((r.output||[]).flatMap(o=>o.content||[]).find(c=>c.type==='output_text').text),cost:((r.usage?.input_tokens||0)+(r.usage?.output_tokens||0)*5)/1e6}};
// two models for Gemini and for Whisper, because each model has a limit of its own. Prices in dollars per million tokens, from 1 January 2027
const FLASH=[1.5,7.5],LITE=[.3,2.5];
const EARS={gemini:[['gemini-3.5-flash-lite',geminiEar('gemini-3.5-flash-lite',LITE)],['gemini-3.8-flash',geminiEar('gemini-3.8-flash',FLASH)]],groq:[['whisper-large-v3',groqEar('whisper-large-v3')],['whisper-large-v3-turbo',groqEar('whisper-large-v3-turbo')]],gpt:[['gpt-transcribe',gptEar]]};
const MINDS={gemini:[['gemini-3.5-flash-lite',geminiMind('gemini-3.5-flash-lite',LITE)],['gemini-3.8-flash',geminiMind('gemini-3.8-flash',FLASH)]],groq:[['gpt-oss-120b',groqMind]],gpt:[['gpt-6.1-terra',gptMind]]};
const order=()=>{const all=Object.keys(KEYS),want=(E.ENGINES||'').toLowerCase().split(/[\s,]+/).filter(x=>all.includes(x));return[...new Set([...want,...all])].filter(x=>KEYS[x]())};
// who is resting, and until when. It lives as long as this copy of the server does; a fresh copy just finds out again
const rest=new Map(),resting=k=>(rest.get(k)||0)>Date.now(),lie=(k,s)=>rest.set(k,Date.now()+s*1000);
const PATIENCE={ear:Number(E.PATIENCE_EAR)||1500,mind:Number(E.PATIENCE_MIND)||2200}; // milliseconds
// check(data) says whether an answer can be used. until: when the visitor's page gives up
async function first(what,input,until,check){
  const list=order().flatMap(p=>(what==='ear'?EARS:MINDS)[p].map(([m,f])=>({p,m,f}))),fresh=list.filter(x=>!resting(x.p)&&!resting(what+x.m));
  // when everybody is resting, ask them all again: better a second no than to give up without asking
  const todo=fresh.length?fresh:list,why=[],gone=new Set,stops=[],t0=Date.now();
  return new Promise((ok,no)=>{
    let over=false,open=0,timer=0;
    const done=(f,v)=>{if(over)return;over=true;clearTimeout(timer);clearTimeout(end);for(const s of stops)s.abort();f(v)};
    const end=setTimeout(()=>{for(const s of stops)if(s.x)lie(what+s.x.m,300);done(no,Object.assign(new Error('nobody'),{limit:false}))},Math.max(500,until-t0));
    const next=()=>{clearTimeout(timer);if(over)return;let x;do x=todo.shift();while(x&&gone.has(x.p));
      if(!x){if(!open)done(no,Object.assign(new Error('nobody'),{limit:why.length>0&&why.every(s=>s===429||s===402)}));return}
      const s=new AbortController,t1=Date.now();s.x=x;stops.push(s);open++;timer=setTimeout(()=>{lie(what+x.m,120);next()},PATIENCE[what]);
      x.f(input,s.signal).then(r=>{if(!check(r))throw new Error('answer');open--;s.x=null;done(ok,{...r,by:NAMES[x.p],model:x.m,ms:Date.now()-t0})}).catch(e=>{
        if(over)return;open--;s.x=null;const c=e.status||0;why.push(c||e.name);console.error('speak',what,x.m,c||e.name,Date.now()-t1+'ms');
        if(c===429)lie(what+x.m,Math.min(600,Math.max(20,e.wait||60)));else if([401,402,403].includes(c)){lie(x.p,600);gone.add(x.p)}else lie(what+x.m,60);next()})};
    next()})}
module.exports={first,order:()=>order().map(p=>NAMES[p]),EXT,forget:()=>rest.clear()};
