// The site with its server part on this machine, and a stand-in for OpenAI, so nothing is paid and nothing leaves the machine.
// node speak_local.js, then http://localhost:8124. The passcode is "test". POST /next sets what it hears and how it judges, for example {"text":"はい、わかりました。","grade":"nice"}
const http=require('http'),fs=require('fs'),path=require('path');process.chdir(path.join(__dirname,'..'));
let next={text:'はい、わかりました。',grade:'best'},log=[];
const read=q=>new Promise(ok=>{const c=[];q.on('data',d=>c.push(d));q.on('end',()=>ok(Buffer.concat(c)))}),T={html:'text/html',js:'text/javascript',json:'application/json',mp3:'audio/mpeg',svg:'image/svg+xml',png:'image/png'};
http.createServer(async(q,s)=>{const b=await read(q),j=(o,c=200)=>{s.writeHead(c,{'content-type':'application/json'});s.end(JSON.stringify(o))};
  if(next.status)return j({error:{}},next.status);
  if(q.url.endsWith('transcriptions')){log.push({kind:'listen',bytes:b.length,form:b.toString('latin1').match(/name="[^"]+"/g)});return j({text:next.text,languages:[{code:'ja'}]})}
  const B=JSON.parse(b),Q=B.text.format.name==='question';log.push({kind:Q?'question':'judge',body:B});j({output:[{type:'reasoning'},{type:'message',content:[{type:'output_text',text:JSON.stringify(Q?next.q:{grade:next.grade,note:'A short reason.',better:next.better||'',en:'Yes, I understand.'})}]}],usage:{input_tokens:900,output_tokens:150}})}).listen(8125);
Object.assign(process.env,{OPENAI_BASE:'http://localhost:8125/',OPENAI_API_KEY:process.env.NOKEY?'':'x',SPEAK_PASSCODE:'test'});
const api=require('../api/speak.js');
http.createServer(async(q,s)=>{const u=decodeURIComponent(q.url.split('?')[0]),b=await read(q);
  if(u==='/next'){next=JSON.parse(b);return s.end('ok')}if(u==='/log'){s.end(JSON.stringify(log));log=[];return}
  if(u==='/api/speak'){q.body=b.length?JSON.parse(b):{};s.status=c=>(s.statusCode=c,s);s.json=o=>{s.setHeader('content-type','application/json');s.end(JSON.stringify(o))};return api(q,s)}
  const f=path.join('public',u==='/'?'index.html':path.normalize(u));if(!f.startsWith('public')||!fs.existsSync(f)||fs.statSync(f).isDirectory()){s.statusCode=404;return s.end()}
  s.setHeader('content-type',T[f.split('.').pop()]||'application/octet-stream');s.end(fs.readFileSync(f))}).listen(8124,()=>console.log('http://localhost:8124'));
