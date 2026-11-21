import {request} from './api';
import type {Topic,WordSet,Word,Dialogue,GameType,Page,Config,GameState,AnswerResult,Meaning,Examples} from './types';
const query=(data:Record<string,string|number|undefined>)=>new URLSearchParams(Object.entries(data).filter(([,v])=>v!==undefined&&v!=='').map(([k,v])=>[k,String(v)])).toString();
async function all<T>(path:string){const first=await request<Page<T>>(path+'?page_size=100');const items=[...first.results];let next=first.next;for(let i=2;next&&i<=20;i++){const page=await request<Page<T>>(path+'?page_size=100&page='+i);items.push(...page.results);next=page.next;}return items;}
export const client={
 topics:()=>all<Topic>('/vocabulary/topics/'),sets:()=>all<WordSet>('/vocabulary/sets/'),
 words:(p:{page:number;search?:string;level?:string;topic?:string;set?:string})=>request<Page<Word>>('/vocabulary/words/?'+query({...p,page_size:12})),
 word:(id:number)=>request<Word>('/vocabulary/words/'+id+'/'),
 dialogues:async(level='',topic='')=>(await request<Page<Dialogue>>('/dialogues/?'+query({level,topic,page_size:100}))).results,
 dialogue:(id:number)=>request<Dialogue>('/dialogues/'+id+'/'),
 types:()=>request<GameType[]>('/game/types/'),start:(c:Config)=>request<GameState>('/game/sessions/','POST',c),
 resume:(id:string)=>request<GameState>('/game/sessions/'+id+'/'),
 answer:(id:string,qid:string,answer:string|Record<string,string>)=>request<AnswerResult>('/game/sessions/'+id+'/answer/','POST',{question_id:qid,answer}),
 finish:(id:string)=>request('/game/sessions/'+id+'/finish/','POST',{}),
 examples:(m:Meaning,level:string,count:number)=>request<Examples>('/ai/meanings/'+m.id+'/examples/','POST',{level,count}),
};
