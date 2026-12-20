import {useEffect,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {PanelsTopLeft,ScanText,Target as Bullseye,PenLine,LayoutTemplate,History as Clock,Settings as Gear,PanelLeft,ArrowRight,LogOut,ShieldCheck,LockKeyhole,Eye,EyeOff,X} from 'lucide-react'
import {api,State,Theme,Logo,ErrorBox,Loading,type Page,type Target,type User} from './common'
import './style.css'
import './work.css'
import {Builder,Studio} from './Builder'
import Match from './Match'
import Analyzer from './Analyzer'
import {useApp} from './common'
try{document.documentElement.dataset.theme=localStorage.getItem('forma.theme')==='dark'?'dark':'light'}catch{document.documentElement.dataset.theme='light'}
const nav={Overview:PanelsTopLeft,Analyzer:ScanText,'Job Matcher':Bullseye,Builder:PenLine,Templates:LayoutTemplate,History:Clock,Settings:Gear}
function Auth({update}:{update:(u:User)=>void}){
 const [join,set]=useState(false),[busy,wait]=useState(false),[err,error]=useState(''),[show,reveal]=useState(false)
 return <main className="auth"><section className="brand"><Logo/><div><div className="kicker">Resume analyzer & builder</div><h1>Shape Your <em>Future.</em></h1><p>Get clear feedback, match a role and build a resume that feels like you.</p></div><img className="art" alt="" src="/folio.svg"/><small><ShieldCheck/> Your documents stay on this device.</small></section>
 <section className="entry"><header><Logo/><Theme/></header><form key={String(join)} onSubmit={async e=>{e.preventDefault(); if(busy)return;wait(true);error('');try{update(await api('auth/'+(join?'register':'login'),Object.fromEntries(new FormData(e.currentTarget))))}catch(x){error(String((x as Error).message))}finally{wait(false)}}}>
 <div className="kicker"><span className="dot"/> Private workspace</div><h1>{join?'Create your account':'Welcome back'}</h1><p>{join?'Save drafts and track your resume progress locally.':'Sign in to continue shaping your resume.'}</p>
 {join&&<label>Your name<input required name="name" autoComplete="name" maxLength={60}/></label>}
 <label>Email address<input required type="email" name="email" autoComplete="email" placeholder="you@example.com" maxLength={180}/></label>
 <label>Password<span className="password"><input required type={show?'text':'password'} name="password" minLength={12} maxLength={128} autoComplete={join?'new-password':'current-password'} placeholder={join?'At least 12 characters':'Enter your password'}/><button type="button" className="icon" aria-label={show?'Hide password':'Show password'} onClick={()=>reveal(!show)}>{show?<EyeOff/>:<Eye/>}</button></span></label>
 <ErrorBox error={err}/><button className="wide" disabled={busy}>{busy?'Please wait…':join?'Create account':'Sign in'} <ArrowRight/></button>
 <div className="switch">{join?'Already registered?':'New to FORMA?'} <button type="button" className="plain" onClick={()=>{set(!join);reveal(false);error('')}}>{join?'Sign in':'Create account'}</button></div>
 </form><small><LockKeyhole/> Local account · No cloud sync</small></section></main>
}
import {Overview,Library,Settings} from './Library'
import './library.css'
function Content(){const {target}=useApp();if(target.page==='Analyzer')return <Analyzer/>;if(target.page==='Job Matcher')return <Match/>;if(target.page==='Builder')return <Builder/>;if(target.page==='Templates')return <Studio/>;if(target.page==='History')return <Library/>;if(target.page==='Settings')return <Settings/>;return <Overview/>}
function App(){
 const [user,update]=useState<User|null|undefined>(),[target,set]=useState<Target>({page:'Overview'}),[open,toggle]=useState(false),[epoch,bump]=useState(0),[err,error]=useState('')
 const block=useRef(false),opener=useRef<HTMLButtonElement>(null),closer=useRef<HTMLButtonElement>(null)
 function dismiss(){toggle(false);requestAnimationFrame(()=>opener.current?.focus())}
 useEffect(()=>{
  if(!open)return
  closer.current?.focus()
  const width=matchMedia('(max-width:850px)')
  const resize=()=>{if(!width.matches)toggle(false)}
  width.addEventListener('change',resize)
  return()=>width.removeEventListener('change',resize)
 },[open])
 useEffect(()=>{const clear=()=>{update(null);set({page:'Overview'});toggle(false);block.current=false;error('')};window.addEventListener('signed-out',clear);api('me').then(update).catch(()=>update(null));return()=>window.removeEventListener('signed-out',clear)},[])
 if(user===undefined)return <Loading/>
 if(!user)return <Auth update={update}/>
 function go(page:Page,id?:number,template?:string){if(block.current){toggle(false);error('Save your draft before leaving this page.');return}error('');toggle(false);set({page,id,template});window.scrollTo(0,0);requestAnimationFrame(()=>document.getElementById('main')?.focus({preventScroll:true}))}
 return <State.Provider value={{user,update,go,target,epoch,refresh:()=>bump(n=>n+1),block}}>
 <div className="shell" onKeyDown={e=>{if(open&&e.key==='Escape')dismiss()}}>
 <a inert={open} className="skip" href="#main">Skip to content</a>
 {open&&<button className="scrim" aria-label="Close menu" tabIndex={-1} onClick={dismiss}/>}
 <aside className={open?'open':''}><div className="row"><Logo/><button className="icon mobile" ref={closer} aria-label="Close navigation" onClick={dismiss}><X/></button></div>
 <nav>{(Object.keys(nav) as Page[]).map((n,i)=>{const Icon=nav[n];return <div key={n}>{(i===0||i===3||i===5)&&<div className="navtitle">{i===0?'Workspace':i===3?'Create':'Library'}</div>}<button aria-current={target.page===n?'page':undefined} onClick={()=>go(n)}><Icon/>{n}</button></div>})}</nav>
 <div className="account"><b>{user.name.slice(0,1).toUpperCase()}</b><span>{user.name}<small>Local account</small></span><button className="icon" title="Sign out" aria-label="Sign out" onClick={async()=>{if(block.current){error('Save your draft before signing out.');return}try{await api('logout',{});window.dispatchEvent(new Event('signed-out'))}catch{error('Could not sign out. Retry.')}}}><LogOut/></button></div></aside>
 <div className="body" inert={open}><header><button ref={opener} className="icon mobile" aria-label="Open navigation" aria-expanded={open} onClick={()=>toggle(true)}><PanelLeft/></button><strong>{target.page}</strong><span className="spacer"/><small className="offline"><ShieldCheck/> Stored locally</small><Theme/></header>
 <main id="main" tabIndex={-1}><ErrorBox error={err}/><Content key={JSON.stringify(target)}/></main></div></div></State.Provider>
}
createRoot(document.getElementById('root')!).render(<App/>)
