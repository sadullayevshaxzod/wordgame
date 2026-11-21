import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import {mkdtemp,writeFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createGateway} from '../scripts/serve.mjs';
const secret='private-test-gateway-secret-'+'x'.repeat(60);
const listen=server=>new Promise(ok=>server.listen(0,'127.0.0.1',()=>ok(server.address().port)));
const close=server=>new Promise(ok=>{server.closeAllConnections();server.close(ok)});
const fetch=(url,options={})=>new Promise((yes,no)=>{
 const body=options.body||'';const h={...options.headers};if(body)h['Content-Length']=Buffer.byteLength(body);
 const req=http.request(url,{method:options.method||'GET',headers:h},res=>{const chunks=[];res.on('data',b=>chunks.push(b));res.on('end',()=>{const rh=new Headers();for(let i=0;i<res.rawHeaders.length;i+=2)rh.append(res.rawHeaders[i],res.rawHeaders[i+1]);yes(new Response(Buffer.concat(chunks),{status:res.statusCode,headers:rh}))})});req.on('error',no);req.end(body);
});
const headers={'Host':'learn.example.test','X-Real-IP':'203.0.113.4','X-Forwarded-Proto':'https'};
test('static, proxy secrets, cookies, spoof protection, size limits and generic failures',async()=>{
 const dir=await mkdtemp(join(tmpdir(),'wg-gateway-'));await writeFile(join(dir,'index.html'),'<h1>WordGame</h1>');await writeFile(join(dir,'.env'),'SECRET');
 let seen;
 const upstream=http.createServer((req,res)=>{let body='';req.on('data',v=>body+=v);req.on('end',()=>{seen={headers:req.headers,path:req.url,body};res.writeHead(200,{'Content-Type':'application/json','Set-Cookie':['csrftoken=one; Path=/; Secure','wg_guest=two; Path=/; HttpOnly; Secure']});res.end('{"ready":true}')})});
 const bp=await listen(upstream),server=createGateway({RAILWAY_GATEWAY:'True',PUBLIC_ORIGIN:'https://learn.example.test',GATEWAY_SECRET:secret,BACKEND_URL:`http://127.0.0.1:${bp}`,ADMIN_PATH:'private-panel/'},dir),port=await listen(server),base=`http://127.0.0.1:${port}`;
 try{
  let r=await fetch(base+'/healthz');assert.equal(r.status,200);
  r=await fetch(base+'/',{headers});assert.equal(r.status,200);assert.match(await r.text(),/WordGame/);assert.ok(r.headers.get('content-security-policy'));
  r=await fetch(base+'/.env',{headers});assert.equal(r.status,404);assert.doesNotMatch(await r.text(),/SECRET/);
  r=await fetch(base+'/',{headers:{...headers,Host:'evil.test'}});assert.equal(r.status,400);
  r=await fetch(base+'/',{headers:{Host:headers.Host}});assert.equal(r.status,403);
  r=await fetch(base+'/api/csrf/',{headers:{...headers,'X-Wordgame-Gateway':'caller-controlled','X-Forwarded-For':'8.8.8.8','X-CSRFToken':'csrf'}});assert.equal(r.status,200);assert.equal(seen.headers['x-wordgame-gateway'],secret);assert.equal(seen.headers['x-real-ip'],'203.0.113.4');assert.equal(seen.headers['x-forwarded-for'],undefined);assert.equal(seen.headers['x-csrftoken'],'csrf');assert.equal(r.headers.getSetCookie().length,2);
  r=await fetch(base+'/api/game/sessions/',{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:'{"count":1}'});assert.equal(r.status,200);assert.equal(seen.body,'{"count":1}');assert.equal(seen.headers.host,'learn.example.test');
  r=await fetch(base+'/api/game/sessions/',{method:'POST',headers,body:'x'.repeat(65537)});assert.equal(r.status,413);
  r=await fetch(base+'/private-panel/login/',{headers});assert.equal(r.status,200);assert.equal(seen.path,'/private-panel/login/');assert.match(r.headers.get('content-security-policy'),/script-src 'self' 'unsafe-inline'/);
  await close(upstream);
  r=await fetch(base+'/api/test/',{headers});assert.equal(r.status,502);const msg=await r.text();assert.doesNotMatch(msg,new RegExp(secret));assert.doesNotMatch(msg,/127\.0\.0\.1|groq/i);
 }finally{await close(server);if(upstream.listening)await close(upstream);await rm(dir,{recursive:true,force:true})}
});
