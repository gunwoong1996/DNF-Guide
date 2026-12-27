// Shared Fetch API handler: usable in Node.js and Cloudflare Workers.
const API_ROOT='https://api.neople.co.kr/df';
const COOKIE='dnf_session';
const encoder=new TextEncoder();
const SESSION_SECONDS=8*60*60;
const allowedServers=new Set(['all','cain','diregie','siroco','prey','casillas','hilder','anton','bakal']);
const headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"};
const json=(body,status=200,extra={})=>new Response(JSON.stringify(body),{status,headers:{...headers,'Content-Type':'application/json; charset=utf-8',...extra}});
const fail=(message,status)=>json({error:message},status);
async function hash(value){return new Uint8Array(await crypto.subtle.digest('SHA-256',encoder.encode(value)))}
function equal(a,b){if(a.length!==b.length)return false;let diff=0;for(let i=0;i<a.length;i++)diff|=a[i]^b[i];return diff===0}
async function sign(secret,payload){const key=await crypto.subtle.importKey('raw',encoder.encode(secret),{name:'HMAC',hash:'SHA-256'},false,['sign']);return [...new Uint8Array(await crypto.subtle.sign('HMAC',key,encoder.encode(payload)))].map(x=>x.toString(16).padStart(2,'0')).join('')}
function cookie(value,secure,maxAge){return COOKIE+'='+value+'; Path=/; HttpOnly; SameSite=Strict; Max-Age='+maxAge+(secure?'; Secure':'')}
async function auth(request,secret){if(!secret)return false;const value=request.headers.get('cookie')?.split(/;\s*/).find(s=>s.startsWith(COOKIE+'='))?.slice(COOKIE.length+1);if(!value||!/^\d+\.[a-f0-9]{36}\.[a-f0-9]{64}$/.test(value))return false;const [expiry,nonce,sig]=value.split('.');if(Number(expiry)<Date.now()/1000||Number(expiry)>Date.now()/1000+SESSION_SECONDS+5)return false;return equal(encoder.encode(sig),encoder.encode(await sign(secret,expiry+'.'+nonce)))}
function configured(env){return typeof env.SITE_PASSWORD==='string'&&env.SITE_PASSWORD.length>=12&&env.SITE_PASSWORD.length<=256&&!env.SITE_PASSWORD.includes('replace-me')}
function safeRows(rows,fields){return rows.filter(row=>row&&typeof row==='object').map(row=>Object.fromEntries(fields.filter(k=>['string','number','boolean'].includes(typeof row[k])).map(k=>[k,row[k]])))}
export function createHandler(html,fetchImpl=(...args)=>fetch(...args)){
 const cache=new Map(),pending=new Map(),limits=new Map();
 function throttle(key,count,ms){const now=Date.now();if(limits.size>2048)for(const [k,v] of limits){if(v.until<now)limits.delete(k)}if(limits.size>4096)limits.clear();let v=limits.get(key);if(!v||v.until<=now){v={until:now+ms,count:0};limits.set(key,v)}return ++v.count<=count}
 async function upstream(path,params,apiKey,ttl){
   const url=new URL(API_ROOT+path);for(const [k,v] of Object.entries(params))url.searchParams.set(k,v);
   const cacheKey=url.toString();const hit=cache.get(cacheKey);if(hit&&hit.until>Date.now())return hit.rows;
   if(pending.has(cacheKey))return pending.get(cacheKey);
   const work=(async()=>{if(!throttle('upstream',60,60000))throw Object.assign(new Error('요청이 너무 많습니다. 잠시 후 다시 시도하세요.'),{status:429});
   url.searchParams.set('apikey',apiKey);
   let response;try{response=await fetchImpl(url.toString(),{signal:AbortSignal.timeout(12000),redirect:'error',headers:{Accept:'application/json'}})}catch{throw Object.assign(new Error('네오플 API 연결이 지연됩니다. 잠시 후 시도하세요.'),{status:502})}
   if(!response.ok){const status=response.status===429?429:502;throw Object.assign(new Error(response.status===401||response.status===403?'네오플 API 키 또는 권한을 확인해 주세요.':response.status===429?'네오플 API 호출 제한에 도달했습니다. 잠시 후 시도하세요.':'네오플 API가 오류를 반환했습니다. (HTTP '+response.status+')'),{status})}
   let data;try{data=await response.json()}catch{throw Object.assign(new Error('네오플 API 응답 형식이 올바르지 않습니다.'),{status:502})}if(!Array.isArray(data.rows))throw Object.assign(new Error('네오플 API 응답에 결과 목록이 없습니다.'),{status:502});
   const fields=path==='/servers'?['serverId','serverName']:['serverId','characterId','characterName','level','jobId','jobGrowId','jobName','jobGrowName','fame'];
   const rows=safeRows(data.rows,fields);
   if(cache.size>=500)cache.delete(cache.keys().next().value);cache.set(cacheKey,{rows,until:Date.now()+ttl});return rows})();pending.set(cacheKey,work);try{return await work}finally{pending.delete(cacheKey)}
 }
 return async function handle(req,env={}){
   const u=new URL(req.url),path=u.pathname,method=req.method;
   try{
   if((path==='/'||path==='/index.html')&&method==='GET')return new Response(html,{headers:{...headers,'Content-Type':'text/html; charset=utf-8'}});
   if(!path.startsWith('/api/'))return fail('페이지를 찾을 수 없습니다.',404);
   const passwordReady=configured(env),apiReady=typeof env.NEOPLE_API_KEY==='string'&&env.NEOPLE_API_KEY.trim().length>0;
   const secret=passwordReady?env.SITE_PASSWORD:'';
   const secure=u.protocol==='https:';
   if(method==='POST'){const origin=req.headers.get('origin');if(origin&&origin!==u.origin)return fail('허용되지 않은 요청입니다.',403);if(req.headers.get('sec-fetch-site')==='cross-site')return fail('허용되지 않은 요청입니다.',403)}
   if(path==='/api/session'&&method==='GET')return json({passwordReady,apiReady,authenticated:await auth(req,secret)});
   if(path==='/api/login'&&method==='POST'){
      if(!passwordReady)return fail('관리자가 공통 비밀번호를 설정해야 합니다.',503);
      const ip=req.headers.get('cf-connecting-ip')||'local';
      if(!throttle('login:'+ip,8,60000)||!throttle('login:global',30,60000))return fail('로그인 시도가 너무 많습니다. 1분 후 시도하세요.',429);
      if(!req.headers.get('content-type')?.startsWith('application/json'))return fail('잘못된 요청입니다.',400);
      let input;try{const raw=await req.text();if(raw.length>2048)return fail('잘못된 요청입니다.',400);input=JSON.parse(raw)}catch{return fail('잘못된 요청입니다.',400)}
      if(typeof input?.password!=='string'||input.password.length>256||!equal(await hash(input.password),await hash(secret)))return fail('비밀번호가 일치하지 않습니다.',401);
      const expires=Math.floor(Date.now()/1000)+SESSION_SECONDS;const nonce=[...crypto.getRandomValues(new Uint8Array(18))].map(x=>x.toString(16).padStart(2,'0')).join('');const payload=expires+'.'+nonce;
      return json({authenticated:true,apiReady},200,{'Set-Cookie':cookie(payload+'.'+await sign(secret,payload),secure,SESSION_SECONDS)});
   }
   if(path==='/api/logout'&&method==='POST')return json({ok:true},200,{'Set-Cookie':cookie('',secure,0)});
   if(!await auth(req,secret))return fail('로그인이 필요합니다.',401);
   if(method!=='GET')return fail('허용되지 않은 요청 방식입니다.',405);
   if(!apiReady)return fail('네오플 API 키가 설정되지 않았습니다.',503);
   const key=env.NEOPLE_API_KEY.trim();
   if(path==='/api/servers')return json({rows:await upstream('/servers',{},key,3600000)});
   if(path==='/api/characters'){
      const server=u.searchParams.get('serverId')||'all',name=(u.searchParams.get('characterName')||'').trim(),word=u.searchParams.get('wordType')||'match',limit=Number(u.searchParams.get('limit')||10);
      if(!allowedServers.has(server)||!['match','full'].includes(word)||![10,20,50].includes(limit)||[...name].length<1||[...name].length>12||(word==='full'&&[...name].length<2))return fail('검색 조건을 확인해 주세요.',400);
      return json({rows:await upstream('/servers/'+server+'/characters',{characterName:name,wordType:word,limit:String(limit)},key,60000)});
   }
   return fail('API를 찾을 수 없습니다.',404);
   }catch(err){return fail(err.status?err.message:'서버 내부 오류가 발생했습니다.',err.status||500)}
 }
}
