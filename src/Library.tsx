import {useState,useEffect} from 'react'
import {FileText,ScanText,Target,ArrowRight,Trash2,PenLine,ChevronRight,ArrowUpRight,ShieldCheck,Clock3,Plus,Activity} from 'lucide-react'
import {api,useApp,when,type Item,ErrorBox,Loading,Theme,Heading} from './common'
const groups={analysis:'Analyses',draft:'Drafts',match:'Job matches'}
function Icon({kind}:{kind:string}){return <span className={'tile '+kind}>{kind==='analysis'?<ScanText/>:kind==='draft'?<FileText/>:<Target/>}</span>}
function Entry({item,remove}:{item:Item,remove?:()=>void}){
 const {go}=useApp()
 return <div className="entryrow"><button className="record" onClick={()=>go(item.kind==='draft'?'Builder':item.kind==='match'?'Job Matcher':'Analyzer',item.id)}>
 <Icon kind={item.kind}/><span className="recname"><strong>{item.title}</strong><small>{groups[item.kind as keyof typeof groups]} · {when(item.updated)}</small></span>
 {item.score!==null&&<b className="pill">{item.score}/100</b>}<ChevronRight/></button>
 {remove&&<button className="icon" aria-label={'Delete '+item.title} onClick={remove}><Trash2/></button>}</div>
}
type Summary={counts:Record<string,number>,recent:Item[],scores:Item[]}
function Trend({scores}:{scores:Item[]}){
 const [focus,point]=useState<number|null>(null)
 const current=focus??scores.length-1
 const selected=scores[current]
 const latest=scores.at(-1)
 const delta=latest&&scores.length>1?latest.score!-scores[0].score!:null
 const xy=(i:number)=>[42+i*343/Math.max(scores.length-1,1),155-scores[i].score!*1.35]
 const path=scores.map((_,i)=>xy(i).join(',')).join(' ')
 return <section className="panel trend"><div className="row"><h2>Readiness trend</h2><Activity/></div><p>Latest 10 analyses · rubric v1</p>
 {selected?<><div className="actions"><strong className="big">{selected.score}<small> /100</small></strong>{delta!==null&&<span className="pill">{delta>0?'+':''}{delta} pts overall</span>}</div>
 <svg viewBox="0 0 408 178" aria-label="ATS readiness scores from oldest to newest" className="chart">
 <defs><linearGradient id="fade" x1="0" x2="0" y1="0" y2="1"><stop stopColor="#19a270" stopOpacity=".31"/><stop offset="1" stopColor="#19a270" stopOpacity=".01"/></linearGradient></defs>
 {[0,25,50,75,100].map(y=><g key={y}><text x="0" y={159-y*1.35} fontSize="13" fill="var(--muted)">{y}</text><path d={'M38 '+(155-y*1.35)+'h359'} stroke="var(--edge)" strokeDasharray="4 4"/></g>)}
 {scores.length>1&&<><polygon points={'42,155 '+path+' 385,155'} fill="url(#fade)"/><polyline fill="none" points={path} stroke="var(--green)" strokeWidth="3.5" strokeLinejoin="round"/></>}
 {scores.map((s,i)=><circle key={s.id} cx={xy(i)[0]} cy={xy(i)[1]} r={current===i?7:5} fill="var(--green)" stroke="var(--card)" strokeWidth="2" tabIndex={0} role="button" aria-label={s.title+' score '+s.score} onMouseEnter={()=>point(i)} onFocus={()=>point(i)} onClick={()=>point(i)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' ')point(i)}}/>)}</svg>
 <small aria-live="polite">{selected.title} · {when(selected.updated)} · {selected.score}/100</small><p className="fine">{scores.length===1?'Analyze another version to compare scores.':'Select a point to inspect it. Different resumes can affect the trend.'} Readiness is not a hiring probability.</p></>:<div className="quiet"><Activity/><h3>No scores yet</h3><p>Each analysis adds a point to your trend.</p></div>}</section>
}
export function Overview(){
 const {user,go,epoch}=useApp()
 const [data,set]=useState<Summary>(),[err,error]=useState(''),[tries,retry]=useState(0)
 useEffect(()=>{let live=true;error('');api('overview').then(x=>{if(live)set(x)}).catch(e=>error(e.message));return()=>{live=false}},[epoch,tries])
 if(err)return <><ErrorBox error={err}/><button onClick={()=>retry(tries+1)}>Retry</button></>
 if(!data)return <Loading/>
 const last=data.scores.at(-1)
 return <div className="stack">
 <section className="hero"><div><div className="kicker">Shape Your Future.</div><h1>Welcome, <em>{user.name.split(' ')[0]}.</em></h1>
 <p>{last?'Your latest resume scored '+last.score+'/100 for readiness. Review your next steps.':'Start with a resume check or build a new one from scratch.'}</p>
 <div className="actions"><button onClick={()=>go('Analyzer')}><ScanText/>Analyze resume</button><button onClick={()=>go('Builder')}><Plus/>New resume</button></div></div><img src="/folio.svg" alt=""/></section>
 <section className="stats">{Object.entries(groups).map(([k,label])=><button key={k} className="panel stat" onClick={()=>go('History',undefined,k)}><Icon kind={k}/><span><small>{label}</small><strong>{data.counts[k]||0}</strong></span><ArrowUpRight/></button>)}</section>
 <div className="duo"><Trend scores={data.scores}/><section className="panel recent"><div className="row"><h2>Recent activity</h2><button className="plain" onClick={()=>go('History')}>View all <ArrowRight/></button></div><p>Recently saved work</p>
 {data.recent.length?data.recent.map(item=><Entry key={item.id} item={item}/>):<div className="quiet"><Clock3/><h3>Your workspace is ready</h3><p>Saved resumes and job comparisons will appear here.</p><button className="plain" onClick={()=>go('Templates')}>Explore templates <ArrowRight/></button></div>}</section></div>
 {last&&<section className="panel row actions"><div><small>Latest analysis</small><h3>{last.title}</h3></div><button className="alt" onClick={()=>go('Analyzer',last.id)}>Review breakdown <ArrowRight/></button></section>}</div>
}
export function Library(){
 const {epoch,refresh,target,go}=useApp()
 const [kind,change]=useState(target.template||'analysis'),[rows,set]=useState<Item[]>([]),[offset,page]=useState(0),[more,next]=useState(false),[err,error]=useState(''),[busy,wait]=useState(true),[msg,say]=useState('')
 useEffect(()=>{let live=true;wait(true);error('');set([]);next(false);api('records?kind='+kind+'&offset='+offset).then(r=>{if(live){set(r.items);next(r.more)}}).catch(e=>error(e.message)).finally(()=>{if(live)wait(false)});return()=>{live=false}},[kind,offset,epoch])
 async function remove(i:Item){if(!confirm('Permanently remove this item? Deleting an analysis also removes its linked job comparisons.'))return
 try{await api('records/'+i.id,undefined,'DELETE');say('Removed from local history.');page(0);refresh()}catch(e){error((e as Error).message)}}
 return <><Heading title="History" subtitle="Revisit your work or remove it from this account."/><section className="panel"><div className="actions">{Object.entries(groups).map(([k,v])=><button className={kind===k?'':'alt'} key={k} onClick={()=>{if(kind!==k){wait(true);change(k);page(0)}say('')}}>{v}</button>)}</div><ErrorBox error={err}/><span role="status">{msg}</span>
 {busy?<Loading/>:err&&!rows.length?<button onClick={refresh}>Retry</button>:rows.length?rows.map(item=><Entry key={item.id} item={item} remove={()=>remove(item)}/>):<div className="quiet"><p>No saved {groups[kind as keyof typeof groups].toLowerCase()}.</p><button onClick={()=>go(kind==='draft'?'Builder':kind==='match'?'Job Matcher':'Analyzer')}>Get started <ArrowRight/></button></div>}
 {(!!offset||more)&&<div className="row"><button disabled={!offset} onClick={()=>page(offset-20)}>Previous</button><button disabled={!more} onClick={()=>page(offset+20)}>Next</button></div>}</section></>
}
export function Settings(){
 const {user,update}=useApp()
 const [name,set]=useState(user.name),[err,error]=useState(''),[msg,say]=useState(''),[pass,secret]=useState('')
 return <><Heading title="Settings" subtitle="Manage your local profile, appearance and stored data."/><div className="grid"><section className="panel"><h2>Profile</h2><p>{user.email}</p>
 <form onSubmit={async e=>{e.preventDefault();try{update(await api('profile',{name}));error('');say('Profile saved.')}catch(e){error((e as Error).message)}}}>
 <label>Display name<input required maxLength={60} value={name} onChange={e=>{set(e.target.value);say('')}}/></label><button><PenLine/>Save profile</button></form><div role="status">{msg}</div>
 <p>Use the sun or moon in the header to change your theme.</p></section>
 <section className="panel"><h2><ShieldCheck/> Data privacy</h2><p>Processing stays on this computer. Extracted text, scores, job descriptions and drafts are stored in a local SQLite file. Anyone with access to your Windows files may be able to read it. Sign out on shared computers.</p><p>Remove individual records in History. Exported files remain in your downloads.</p>
 <details className="factor"><summary>Delete account and local records</summary><form onSubmit={async e=>{e.preventDefault();if(!confirm('Delete this account, its sessions and all of its saved work permanently?'))return
 try{await api('account',{password:pass},'DELETE');window.dispatchEvent(new Event('signed-out'))}catch(e){error((e as Error).message)}finally{secret('')}}}>
 <label>Confirm your password<input type="password" autoComplete="current-password" minLength={12} required maxLength={128} value={pass} onChange={e=>secret(e.target.value)}/></label><button className="danger">Delete my account</button></form></details></section></div><ErrorBox error={err}/></>
}
