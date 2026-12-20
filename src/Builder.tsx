import {useState,useEffect,useRef} from 'react'
import {Download,ArrowRight,Copy} from 'lucide-react'
import {api,ErrorBox,Heading,useApp} from './common'
export const templates=['Minimal','Professional','Modern','Executive','Fresher','ATS single column']
const colors=['#26332e','#244969','#00664f','#703c29','#504483','#151515']
const notes=['Quiet, clean typography','Bold editorial header','Emerald side accent','Centered serif heading','Education and projects first','Plain, linear reading order']
const fields=['Professional summary','Experience','Education','Skills','Projects','Certifications','Achievements']
export type Draft={title:string,template:string,name:string,role:string,contact:string,fields:Record<string,string>,id?:number,revision:number}
function blank(template='Minimal'):Draft{return {title:'Untitled resume',name:'',role:'',contact:'',template,revision:0,fields:Object.fromEntries(fields.map(f=>[f,'']))}}
type Draw={x:number,y:number,color:string,text?:string,size:number,font:string,width:number,w:number,h:number}
export function Studio(){
 const {go}=useApp()
 return <><Heading title="Template studio" subtitle="Six starting points. Switch styles inside the builder without losing your writing."/><div className="studio">{templates.map((name,i)=><section className="panel" key={name}>
 <div className={'sample sample'+i} style={{color:colors[i]}}><div className="sheet"><div className="sheethead" style={{background:i===1?colors[i]:'transparent'}}><b>Your Name</b><div>Professional title</div></div>
 {(i===4?['Education','Projects','Skills']:['Profile','Experience','Education']).map(s=><div key={s}><strong>{s}</strong><i/><i/><i/></div>)}</div></div>
 <h3>{name}</h3><small>{notes[i]}</small><button className="wide alt" onClick={()=>go('Builder',undefined,name)}>Use template <ArrowRight/></button></section>)}</div></>
}
export function Builder(){
 const {target,block,go,refresh}=useApp()
 const [d,set]=useState<Draft>(()=>blank(target.template)),[pages,draw]=useState<Draw[][]>([]),[status,say]=useState('New draft'),[err,error]=useState(''),[pending,wait]=useState(!!target.id),[pdfErr,feedback]=useState(''),[dirty,mark]=useState(0),[saving,save]=useState(false),[fresh,rerun]=useState(0)
 const version=useRef(0),saved=useRef(0),active=useRef(false)
 useEffect(()=>{if(target.id)api('records/'+target.id).then(r=>{set({...blank(),name:r.name,role:r.role,contact:r.contact,template:r.template,fields:r.fields,id:r.id,title:r.title,revision:r.revision});say('Saved locally');wait(false)}).catch(e=>error(e.message))},[target.id])
 useEffect(()=>{const warn=(e:BeforeUnloadEvent)=>{if(block.current){e.preventDefault();e.returnValue=true}};window.addEventListener('beforeunload',warn);return()=>{window.removeEventListener('beforeunload',warn);block.current=false}},[])
 function edit(change:Partial<Draft>){block.current=true;set(old=>({...old,...change}));mark(++version.current);say('Unsaved changes');error('')}
 async function persist(){
  if(active.current||pending||saved.current===version.current)return
  active.current=true;save(true);say('Saving…');error('')
  const seq=version.current
  try{const r=await api('drafts',d);set(old=>({...old,id:r.id,revision:r.revision}));saved.current=seq
   if(seq===version.current){say('Saved locally');block.current=false;refresh()}else{rerun(n=>n+1)}
  }catch(e){error((e as Error).message);say('Not saved')}finally{active.current=false;save(false)}
 }
 useEffect(()=>{if(!dirty)return;const timer=setTimeout(()=>void persist(),850);return()=>clearTimeout(timer)},[dirty,fresh])
 useEffect(()=>{if(pending)return;let live=true;const timer=setTimeout(()=>api('preview',d).then(p=>{if(live){draw(p);feedback('')}}).catch(e=>{if(live){draw([]);feedback(e.message)}}),260);return()=>{live=false;clearTimeout(timer)}},[d,pending])
 async function download(){try{const blob=await api('pdf',d);const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='FORMA-resume.pdf';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),20000);feedback('')}catch(e){feedback((e as Error).message)}}
 return <><Heading title="Resume builder" subtitle="Write in your own words. Your changes save automatically to this device."/>
 <ErrorBox error={err}/>{pending&&!err&&<p role="status">Opening draft…</p>}{!pending&&<><div className="actions toolbar"><span role="status">{status}</span><button onClick={persist} className="alt" disabled={!block.current||saving}>Save now</button><button className="plain" onClick={()=>go('History',undefined,'draft')}>My drafts</button>{block.current&&!saving&&err&&<button className="plain" onClick={()=>{if(confirm('Discard unsaved edits?')){block.current=false;go('History',undefined,'draft')}}}>Discard edits</button>}
 {d.id&&<button className="plain" disabled={saving||block.current&&!err} onClick={()=>edit({id:undefined,revision:0,title:d.title.slice(0,88)+' copy'})}><Copy/>Duplicate</button>}
 <span className="spacer"/><button onClick={download} disabled={!!pdfErr&&!pages.length}><Download/>Download PDF</button></div>
 <div className="editor"><section className="panel">
 <label>Draft title<input value={d.title} maxLength={96} onChange={e=>edit({title:e.target.value})}/></label>
 <label>Template<select value={d.template} onChange={e=>edit({template:e.target.value})}>{templates.map(t=><option key={t}>{t}</option>)}</select></label>
 <h3>Personal details</h3>
 {(['name','role','contact'] as const).map((f,i)=><label key={f}>{['Full name','Professional title','Contact line'][i]}<input maxLength={[90,100,320][i]} placeholder={i===2?'Email · Phone · City · Portfolio':''} value={d[f]} onChange={e=>edit({[f]:e.target.value})}/></label>)}
 {fields.map(k=><label key={k}>{k}<textarea maxLength={4000} placeholder={k==='Experience'?'Role, organization and dates. Add each bullet on a new line.':'Optional · Leave blank to omit'} value={d.fields[k]} onChange={e=>edit({fields:{...d.fields,[k]:e.target.value}})}/></label>)}
 </section><section className="proof"><div className="row"><h3>Live preview</h3><small>A4 · {pages.length} {pages.length===1?'page':'pages'}</small></div><ErrorBox error={pdfErr}/>
 {pages.map((p,i)=><svg className="paper" key={i} role="img" aria-label={'Resume page '+(i+1)} viewBox="0 0 595 842">{p.map((r,j)=>r.text?<text x={r.x} y={r.y} key={j} fontFamily={r.font==='Serif'?'Georgia':'Arial'} fontWeight={r.font==='Body'?400:700} textLength={r.width} lengthAdjust="spacingAndGlyphs" fontSize={r.size} fill={r.color}>{r.text}</text>:<rect key={j} x={r.x} y={r.y} width={r.w} height={r.h} fill={r.color}/>)}</svg>)}
 {!d.name&&!Object.values(d.fields).some(Boolean)&&<p className="hint">Add your details to preview the first page.</p>}</section></div></>}</>
}
