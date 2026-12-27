import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {createHandler} from './backend/api.mjs';
const html=await readFile(new URL('./frontend/index.html',import.meta.url),'utf8');
const handler=createHandler(html);
const port=Number(process.env.PORT||3000),host=process.env.HOST||'127.0.0.1';
createServer(async(req,res)=>{
  try{
    const chunks=[];let size=0;
    for await(const chunk of req){size+=chunk.length;if(size>4096){res.writeHead(413);res.end();return}chunks.push(chunk)}
    const h=new Headers();for(const [k,v] of Object.entries(req.headers)){if(v!==undefined)h.set(k,Array.isArray(v)?v.join(', '):v)}
    // Bind loopback by default. For hosted HTTPS, deploy the Worker or a trusted TLS proxy.
    const origin=(process.env.PUBLIC_ORIGIN||'http://'+(req.headers.host||'localhost:'+port)).replace(/\/$/,'');
    const url=new URL(origin+(req.url||'/'));
    const method=req.method||'GET';
    const result=await handler(new Request(url,{method,headers:h,...(['GET','HEAD'].includes(method)?{}:{body:Buffer.concat(chunks)})}),process.env);
    res.writeHead(result.status,Object.fromEntries(result.headers));res.end(Buffer.from(await result.arrayBuffer()));
  }catch{res.writeHead(500,{'Content-Type':'text/plain; charset=utf-8'});res.end('서버 오류')}
}).listen(port,host,()=>console.log('DNF Guide: http://'+host+':'+port));
