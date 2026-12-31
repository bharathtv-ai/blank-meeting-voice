// Puts one certificate on the visitor's own LinkedIn. They allow it on LinkedIn's page first.
// What LinkedIn gives us is used for this one post, and is never stored or logged.
// Needs LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET in the Vercel project settings. Without them GET answers {} and the page opens LinkedIn's own post window instead.
const API='https://api.linkedin.com/v2/';
module.exports=async(req,res)=>{
  const{LINKEDIN_CLIENT_ID:id,LINKEDIN_CLIENT_SECRET:secret}=process.env,out=(status,body)=>{res.setHeader('cache-control','no-store');res.status(status).json(body)};
  if(req.method==='GET')return out(200,id&&secret?{id}:{});
  if(req.method!=='POST')return out(405,{error:'method'});
  if(!id||!secret)return out(503,{error:'off'});
  const site=(req.headers['x-forwarded-proto']||'https')+'://'+req.headers.host;
  if(req.headers.origin!==site)return out(403,{error:'origin'});
  const{code,text,image}=req.body||{};
  if(typeof code!=='string'||typeof text!=='string'||typeof image!=='string'||!text.trim()||text.length>2900)return out(400,{error:'input'});
  const png=Buffer.from(image,'base64');
  if(png.length>3e6||png.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')return out(400,{error:'picture'});
  let step='login';
  const ask=async(url,o)=>{const r=await fetch(url,{...o,signal:AbortSignal.timeout(15000)});if(!r.ok)throw Object.assign(new Error('status '+r.status),{status:r.status});return r};
  try{
    const{access_token:key}=await(await ask('https://www.linkedin.com/oauth/v2/accessToken',{method:'POST',body:new URLSearchParams({grant_type:'authorization_code',code,client_id:id,client_secret:secret,redirect_uri:site+'/linkedin.html'})})).json();
    const auth={authorization:'Bearer '+key,'x-restli-protocol-version':'2.0.0'},json={...auth,'content-type':'application/json'};
    const person='urn:li:person:'+(await(await ask(API+'userinfo',{headers:auth})).json()).sub;
    step='picture';
    const{value:up}=await(await ask(API+'assets?action=registerUpload',{method:'POST',headers:json,body:JSON.stringify({registerUploadRequest:{recipes:['urn:li:digitalmediaRecipe:feedshare-image'],owner:person,serviceRelationships:[{relationshipType:'OWNER',identifier:'urn:li:userGeneratedContent'}]}})})).json();
    await ask(up.uploadMechanism['com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest'].uploadUrl,{method:'PUT',headers:{authorization:auth.authorization,'content-type':'image/png'},body:png});
    step='post';
    const r=await ask(API+'ugcPosts',{method:'POST',headers:json,body:JSON.stringify({author:person,lifecycleState:'PUBLISHED',visibility:{'com.linkedin.ugc.MemberNetworkVisibility':'PUBLIC'},
      specificContent:{'com.linkedin.ugc.ShareContent':{shareCommentary:{text:text.trim()},shareMediaCategory:'IMAGE',media:[{status:'READY',media:up.asset,title:{text:'Blank Meeting certificate'},description:{text:'Certificate of completion from Blank Meeting'}}]}}})});
    const post=r.headers.get('x-restli-id')||(await r.json()).id;
    return out(200,{url:'https://www.linkedin.com/feed/update/'+encodeURIComponent(post)+'/'});
  }catch(e){console.error('linkedin',step,e.status||e.name);return out(502,{error:step})}
};
