// A production static server and same-origin gateway. No browser secrets or CORS.
import http from 'node:http';
import https from 'node:https';
import {createReadStream} from 'node:fs';
import {stat,realpath} from 'node:fs/promises';
import {resolve,extname,sep} from 'node:path';
import {isIP} from 'node:net';
import {fileURLToPath} from 'node:url';

const ROOT=resolve(fileURLToPath(new URL('../dist/',import.meta.url)));
const TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp','.ico':'image/x-icon','.woff':'font/woff','.woff2':'font/woff2','.md':'text/plain; charset=utf-8','.txt':'text/plain; charset=utf-8','.json':'application/json'};
const HOP=new Set(['connection','keep-alive','proxy-authenticate','proxy-authorization','te','trailer','transfer-encoding','upgrade','forwarded','x-forwarded-for','x-forwarded-host','x-forwarded-proto','x-real-ip','x-wordgame-gateway','host','expect']);
function cleanHeaders(headers){
  const banned=new Set([...HOP,...String(headers.connection||'').split(',').map(x=>x.trim().toLowerCase())]);
  return Object.fromEntries(Object.entries(headers).filter(([k])=>!banned.has(k.toLowerCase())));
}
function security(res,admin=false){
  res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('X-Frame-Options','DENY');
  res.setHeader('Referrer-Policy','same-origin');res.setHeader('Strict-Transport-Security','max-age=31536000');
  res.setHeader('Permissions-Policy','camera=(), microphone=(), geolocation=()');
  res.setHeader('Content-Security-Policy',`default-src 'self'; script-src 'self'${admin?" 'unsafe-inline'":''}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; media-src 'self'; connect-src 'self'; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'`);
}
function error(res,status,message){
  if(res.headersSent){res.destroy();return;}
  res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});
  res.end(JSON.stringify({success:false,message}));
}
function readBody(req,max){
  return new Promise((yes,no)=>{
    let size=0,done=false;const parts=[];
    req.on('data',chunk=>{if(done)return;size+=chunk.length;if(size>max){done=true;parts.length=0;no(Object.assign(new Error('large'),{status:413}));return;}parts.push(chunk)});
    req.once('end',()=>{if(!done){done=true;yes(Buffer.concat(parts,size))}});
    req.once('aborted',()=>{if(!done){done=true;no(new Error('aborted'))}});
    req.once('error',no);
  });
}
export function createGateway(env=process.env,root=ROOT){
  const upstream=new URL(env.BACKEND_URL||'http://127.0.0.1:8000');
  const production=env.RAILWAY_GATEWAY==='True'||env.RAILWAY_GATEWAY==='true';
  if(!['http:','https:'].includes(upstream.protocol)||upstream.username||upstream.password||upstream.pathname!=='/'||upstream.search||upstream.hash)throw new Error('BACKEND_URL noto‘g‘ri.');
  const secret=env.GATEWAY_SECRET||'';
  const origin=new URL(env.PUBLIC_ORIGIN||'http://127.0.0.1:3000');
  if(production&&(secret.length<50||origin.protocol!=='https:'||origin.pathname!=='/'||origin.search||origin.hash||origin.username||origin.password))throw new Error('Serverning maxfiy ulanishi va domenini sozlang.');
  const admin=env.ADMIN_PATH||'admin/';
  if(!/^[A-Za-z0-9_-]+(?:\/[A-Za-z0-9_-]+)*\/$/.test(admin)||/^(api|media|static)\//.test(admin))throw new Error('ADMIN_PATH noto‘g‘ri.');
  const transport=upstream.protocol==='https:'?https:http;
  const agent=upstream.protocol==='https:'?new https.Agent({keepAlive:true,maxSockets:64}):new http.Agent({keepAlive:true,maxSockets:64});
  const recent=new Map();
  function allowed(ip){
    const now=Date.now(),entry=recent.get(ip);
    if(!entry||entry.until<=now){
      if(recent.size>=10000){for(const [k,v] of recent){if(v.until<=now)recent.delete(k)}if(recent.size>=10000)return false;}
      recent.set(ip,{until:now+60000,count:1});return true;
    }
    return ++entry.count<=600;
  }
  const server=http.createServer({maxHeaderSize:16384},async(req,res)=>{
    security(res);
    try{
      if(!req.url||req.url.length>8192)return error(res,414,'Manzil juda uzun.');
      const url=new URL(req.url,'http://gateway.invalid');
      if(url.pathname==='/healthz'&&['GET','HEAD'].includes(req.method)){res.writeHead(200,{'Content-Type':'application/json'});return res.end('{"status":"ok"}');}
      if(production&&req.headers.host?.toLowerCase()!==origin.host.toLowerCase())return error(res,400,'Domen noto‘g‘ri.');
      // Only Railway public HTTP ingress is allowed to reach this public service.
      // Railway supplies X-Real-IP; we never accept a caller-controlled XFF chain.
      const edgeIP=req.headers['x-real-ip'];
      if(production&&(typeof edgeIP!=='string'||!isIP(edgeIP)||req.headers['x-forwarded-proto']!=='https'))return error(res,403,'Xavfsiz ulanish talab qilinadi.');
      const ip=production?edgeIP:(req.socket.remoteAddress||'127.0.0.1');
      if(!allowed(ip)){res.setHeader('Retry-After','60');return error(res,429,'So‘rovlar soni cheklangan. 60 soniyadan keyin urinib ko‘ring.');}
      const isAdmin=url.pathname==='/'+admin.slice(0,-1)||url.pathname.startsWith('/'+admin);
      const proxied=isAdmin||['/api/','/media/','/static/'].some(p=>url.pathname.startsWith(p));
      if(proxied){
        security(res,isAdmin);
        const max=isAdmin?12*1024*1024:65536;
        const length=req.headers['content-length'];
        if(length&&(!/^\d+$/.test(length)||Number(length)>max))return error(res,413,'Yuborilgan ma’lumot hajmi juda katta.');
        if(['GET','HEAD'].includes(req.method)&&(Number(length)>0||req.headers['transfer-encoding']))return error(res,400,'So‘rov formati noto‘g‘ri.');
        const body=await readBody(req,max);
        const headers={...cleanHeaders(req.headers),host:origin.host,'x-real-ip':ip,'x-forwarded-proto':production?'https':origin.protocol.slice(0,-1),'x-wordgame-gateway':secret};
        if(body.length||!['GET','HEAD'].includes(req.method))headers['content-length']=String(body.length);
        const outgoing=transport.request({hostname:upstream.hostname.replace(/^\[|\]$/g,''),port:upstream.port||undefined,method:req.method,path:url.pathname+url.search,headers,agent},incoming=>{
          const out=cleanHeaders(incoming.headers);delete out.server;delete out['x-powered-by'];
          res.writeHead(incoming.statusCode||502,out);incoming.on('error',()=>res.destroy());incoming.pipe(res);
        });
        outgoing.setTimeout(45000,()=>outgoing.destroy());
        outgoing.on('error',e=>{console.error('Gateway upstream error:',e.code||'network');error(res,502,'Xizmatga ulanib bo‘lmadi. Keyinroq urinib ko‘ring.')});
        res.on('close',()=>{if(!res.writableEnded)outgoing.destroy()});
        outgoing.end(body);return;
      }
      if(!['GET','HEAD'].includes(req.method)){res.setHeader('Allow','GET, HEAD');return error(res,405,'Bu so‘rov usuli ruxsat etilmagan.');}
      const decoded=decodeURIComponent(url.pathname);
      if(decoded.includes('\\')||decoded.includes('\0')||decoded.split('/').some(p=>p.startsWith('.')))return error(res,404,'Fayl topilmadi.');
      let file=resolve(root,'.'+decoded);
      if(file!==root&&!file.startsWith(root+sep))return error(res,404,'Fayl topilmadi.');
      let info=await stat(file).catch(()=>null);
      if(!info?.isFile()){
        if(extname(decoded))return error(res,404,'Fayl topilmadi.');
        file=resolve(root,'index.html');info=await stat(file);
      }
      const real=await realpath(file);
      if(!real.startsWith(resolve(root)+sep))return error(res,404,'Fayl topilmadi.');
      res.setHeader('Content-Type',TYPES[extname(file)]||'application/octet-stream');
      res.setHeader('Content-Length',info.size);
      res.setHeader('Cache-Control',decoded.startsWith('/assets/')?'public, max-age=31536000, immutable':'no-cache');
      if(req.method==='HEAD')return res.end();
      const stream=createReadStream(file);stream.on('error',()=>res.destroy());stream.pipe(res);
    }catch(e){error(res,e.status||400,e.status===413?'Yuborilgan ma’lumot hajmi juda katta.':'So‘rovni bajarib bo‘lmadi. Qayta urinib ko‘ring.');}
  });
  server.requestTimeout=30000;server.headersTimeout=15000;server.keepAliveTimeout=5000;
  server.on('close',()=>agent.destroy());
  server.on('clientError',(_err,socket)=>socket.end('HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n'));
  return server;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const port=Number(process.env.PORT||3000);if(!Number.isInteger(port)||port<1||port>65535)throw new Error('PORT noto‘g‘ri.');
  const server=createGateway();server.listen(port,'::',()=>console.log('WordGame frontend ishga tushdi.'));
  const stop=()=>{server.close(()=>process.exit(0));setTimeout(()=>process.exit(1),10000).unref()};
  process.on('SIGTERM',stop);process.on('SIGINT',stop);
}
