import {useEffect,useState,useCallback} from 'react';
import {LayoutDashboard,BookOpen,Layers3,Gamepad2,MessageCircle,Menu,Search,ArrowUpRight,Target} from 'lucide-react';
import type {Config,GameState} from './types';
import {client} from './client';
import {Button,ErrorBox,Loading,useAsync} from './ui';
import {Home} from './Home';import {Words,WordDetail} from './Words';import {Games,GameSetup,Game} from './Games';import {Dialogues,DialogueDetail} from './Dialogues';import {Sets} from './Library';import './v2.css';
const nav=[{id:'home',label:'Bosh sahifa',Icon:LayoutDashboard},{id:'words',label:'So‘zlar',Icon:BookOpen},{id:'sets',label:'To‘plamlar',Icon:Layers3},{id:'games',label:'So‘z o‘yinlari',Icon:Gamepad2},{id:'dialogues',label:'Dialoglar',Icon:MessageCircle}];
const route=()=>window.location.hash.slice(1)||'home';
export default function App(){
 const [path,setPath]=useState(route),[sidebar,setSidebar]=useState(false),[search,setSearch]=useState(''),[setup,setSetup]=useState<Partial<Config>|null>(null),[game,setGame]=useState<GameState|null>(null);
 const navigate=useCallback((p:string)=>{window.location.hash=p;setPath(p);setSidebar(false);window.scrollTo({top:0});},[]);
 useEffect(()=>{const change=()=>{setPath(route());setSidebar(false)};window.addEventListener('hashchange',change);return()=>window.removeEventListener('hashchange',change)},[]);
 const publicData=useAsync(async()=>({topics:await client.topics(),sets:await client.sets()}),[]);
 const topics=publicData.data?.topics||[],sets=publicData.data?.sets||[];
 const [name,...segments]=path.split('?')[0].split('/');const selected=name==='word'?'words':name==='dialogue'?'dialogues':name;
 const start=(c:Partial<Config>)=>setSetup(c);
 const closeGame=()=>{if(game?.session.status==='active')void client.finish(game.session.id).catch(()=>{});setGame(null)};
 return <div className="app-layout"><a href="#main-content" className="skip-link" onClick={e=>{e.preventDefault();document.getElementById('main-content')?.focus()}}>Asosiy mazmunga o‘tish</a>
 {sidebar&&<button className="sidebar-overlay" aria-label="Menyuni yopish" onClick={()=>setSidebar(false)}/>}
 <aside className={'sidebar '+(sidebar?'open':'')}><a className="brand" href="#home"><span className="brand-mark">w<span>·</span></span>WordGame</a><div className="workspace-label">BIRGA O‘RGANAMIZ <span>✦</span></div><nav aria-label="Asosiy menyu">{nav.map(({id,label,Icon})=><button key={id} className={'nav-item '+(selected===id?'active':'')} onClick={()=>navigate(id)}><Icon size={20}/><span>{label}</span>{selected===id&&<span className="nav-dot"/>}</button>)}</nav><div className="sidebar-bottom"><div className="sidebar-goal"><div><span className="mini-target"><Target size={18}/></span><b>Har kuni bir qadam</b></div><p>Bir necha daqiqalik amaliyotdan boshlang.</p><button onClick={()=>start({})}>Mashq qilish <ArrowUpRight size={15}/></button></div><p className="muted-small">O‘zingizga qulay vaqtda o‘rganing.</p></div></aside>
 <div className="main-shell"><header className="topbar"><div className="topbar-left"><button className="icon-button mobile-menu" aria-label="Menyuni ochish" onClick={()=>setSidebar(true)}><Menu/></button><span className="breadcrumb">O‘quv maydoni <span>/</span><b>{nav.find(n=>n.id===selected)?.label||'Sahifa'}</b></span></div><form className="global-search" onSubmit={e=>{e.preventDefault();navigate('words?search='+encodeURIComponent(search.trim()))}}><Search size={17}/><input aria-label="Lug‘atdan qidirish" placeholder="Yangi so‘z qidirish…" maxLength={100} value={search} onChange={e=>setSearch(e.target.value)}/><kbd>↵</kbd></form></header>
 <main className="content" id="main-content" tabIndex={-1}><ErrorBox error={publicData.error}/>{!!publicData.error&&<Button onClick={publicData.reload}>Qayta urinish</Button>}{publicData.loading?<Loading/>:<>
 {name==='home'&&<Home sets={sets} navigate={navigate} onSetup={start}/>}
 {name==='words'&&<Words key={path} topics={topics} sets={sets} navigate={navigate} setId={segments[0]==='set'?segments[1]:''} initialSearch={new URLSearchParams(path.split('?')[1]||'').get('search')||''}/>}
 {name==='word'&&<WordDetail key={path} id={Number(segments[0])} meaningId={Number(segments[1])} navigate={navigate} protectedAction={fn=>fn()}/>}
 {name==='sets'&&<Sets sets={sets} navigate={navigate} onSetup={start}/>}
 {name==='games'&&<Games onSetup={start}/>}
 {name==='dialogues'&&<Dialogues topics={topics} navigate={navigate}/>}
 {name==='dialogue'&&<DialogueDetail key={path} id={Number(segments[0])} navigate={navigate} protectedAction={fn=>fn()}/>}
 {!['home','words','word','sets','games','dialogues','dialogue'].includes(name)&&<div className="v2-signin-card"><h2>Sahifa topilmadi</h2><Button onClick={()=>navigate('home')}>Bosh sahifaga</Button></div>}
 </>}<footer className="v2-footer"><span>Har bir so‘z — yangi imkoniyat. ✦</span><a href="/MEDIA_LICENSE.md" target="_blank" rel="noreferrer">Materiallar va litsenziyalar</a></footer></main></div>
 {setup&&<GameSetup preset={setup} topics={topics} sets={sets} onClose={()=>setSetup(null)} onStart={s=>{setSetup(null);setGame(s)}}/>}
 {game&&<Game key={game.session.id} initial={game} onClose={closeGame} onUpdate={()=>{}} onAgain={start}/>}
 </div>
}
