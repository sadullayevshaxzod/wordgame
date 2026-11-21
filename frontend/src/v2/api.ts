export class ApiError extends Error {
  constructor(message:string, public status=0, public retryAfter=0){super(message)}
}
const base='/api';
export const errorText=(error:unknown)=>error instanceof Error?error.message:'Kutilmagan xatolik. Qayta urinib ko‘ring.';
function flatten(value:unknown):string[]{
  if(typeof value==='string')return [value];
  if(Array.isArray(value))return value.flatMap(flatten);
  if(value && typeof value==='object')return Object.values(value).flatMap(flatten);
  return [];
}
function csrfToken(){return document.cookie.split('; ').find(x=>x.startsWith('csrftoken='))?.slice(10)||'';}
let gettingCSRF:Promise<void>|null=null;
async function csrf(){
  if(csrfToken())return;
  if(!gettingCSRF)gettingCSRF=fetch(base+'/csrf/',{credentials:'same-origin'}).then(r=>{if(!r.ok)throw new ApiError('Xavfsiz ulanishni tayyorlab bo‘lmadi. Sahifani yangilang.',r.status);}).finally(()=>{gettingCSRF=null});
  await gettingCSRF;
}
export async function request<T>(path:string,method='GET',data?:unknown):Promise<T>{
  const control=new AbortController();const timer=setTimeout(()=>control.abort(),45000);
  try{
    if(!['GET','HEAD','OPTIONS'].includes(method))await csrf();
    const response=await fetch(base+path,{method,credentials:'same-origin',signal:control.signal,headers:{Accept:'application/json',...(data!==undefined?{'Content-Type':'application/json'}:{}),...(!['GET','HEAD','OPTIONS'].includes(method)?{'X-CSRFToken':decodeURIComponent(csrfToken())}:{})},...(data!==undefined?{body:JSON.stringify(data)}:{})});
    if(response.status===204)return undefined as T;
    const body=await response.json().catch(()=>null);
    if(!response.ok){
      const wait=Number(body?.retry_after||response.headers.get('Retry-After')||0);
      const text=flatten(body?.errors).join(' ')||body?.message||'So‘rovni bajarib bo‘lmadi. Keyinroq urinib ko‘ring.';
      throw new ApiError(text+(wait?' '+wait+' soniyadan keyin urinib ko‘ring.':''),response.status,wait);
    }
    if(!body)throw new ApiError('Javobni o‘qib bo‘lmadi. Qayta urinib ko‘ring.');
    return body;
  }catch(error){if(error instanceof ApiError)throw error;throw new ApiError('Ulanish uzildi yoki javob kechikdi. Qayta urinib ko‘ring.');}
  finally{clearTimeout(timer)}
}
export function media(url:string|null|undefined){
  if(!url)return undefined;
  try{const u=new URL(url,window.location.origin);return u.origin===window.location.origin && ['/media/','/learning/','/illustrations/'].some(prefix=>u.pathname.startsWith(prefix))?u.href:undefined;}catch{return undefined}
}
export function youtube(url:string){
  try{const u=new URL(url);if(u.protocol!=='https:')return null;const id=u.hostname==='youtu.be'?u.pathname.slice(1):['youtube.com','www.youtube.com'].includes(u.hostname)?u.searchParams.get('v')||(/^\/(shorts|embed)\//.test(u.pathname)?u.pathname.split('/')[2]:null):u.hostname==='www.youtube-nocookie.com'?u.pathname.split('/embed/')[1]:null;return id&&/^[A-Za-z0-9_-]{11}$/.test(id)?'https://www.youtube-nocookie.com/embed/'+id:null;}catch{return null}
}
