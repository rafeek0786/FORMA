import {useState,useEffect} from 'react'
import {api,Heading,ErrorBox,useApp,Loading,Empty,type Item} from './common'
import {Ring} from './Analyzer'
type Result={version?:string,score:number|null,title:string,resume:string,job:string,covered:number,total:number,items:{skill:string,priority:string,evidence:string,present:boolean}[]}
export default function Match(){
 const {target,go,refresh}=useApp()
 const [data,set]=useState<Result>(),[list,items]=useState<Item[]>([]),[err,error]=useState(''),[busy,wait]=useState(true),[more,next]=useState(false)
 const [offset,setOffset]=useState(0),[paging,setPaging]=useState(false)
 const [id,choose]=useState(target.id||0),[job,change]=useState('')
 async function load(){
  if(paging)return
  setPaging(true);error('')
  try{
   const page=await api('records?kind=analysis&offset='+offset)
   const combined:Item[]=[...list,...page.items]
   if(target.id&&!offset){
    const r=await api('records/'+target.id)
    const sourceId=r.kind==='match'?r.analysis_id:r.id
    if(!combined.some(item=>item.id===sourceId)){
      const source=r.kind==='analysis'?r:await api('records/'+sourceId)
      combined.unshift(source)
    }
    if(r.kind==='match'){set(r);change(r.job)}
    choose(sourceId)
   }else if(!offset)choose(page.items[0]?.id||0)
   items([...new Map(combined.map(item=>[item.id,item])).values()])
   setOffset(offset+page.items.length);next(page.more)
  }catch(e){error((e as Error).message)}finally{setPaging(false);wait(false)}
 }
 useEffect(()=>{void load()},[])
 return <><Heading title="Job matcher" subtitle="Compare the skills named in a posting with evidence in your resume."/><ErrorBox error={err}/>
 {busy&&!list.length?<Loading/>:!list.length&&!data?err?<button onClick={()=>void load()}>Retry</button>:<Empty/>:<div className="grid">
 <form className="panel" onSubmit={async e=>{e.preventDefault();if(busy)return
   if(job.trim().length<20){error('Enter at least 20 characters of job information.');return}
   error('');wait(true);try{set(await api('match',{analysis_id:id,job}));refresh()}catch(x){error((x as Error).message)}finally{wait(false)}}}>
 <h2>Target role</h2><label>Saved resume<select required disabled={busy} value={id} onChange={e=>{choose(+e.target.value);set(undefined)}}>{!list.some(i=>i.id===id)&&<option value={id} disabled>Load or choose a saved analysis</option>}{list.map(i=><option key={i.id} value={i.id}>{i.title} · #{i.id}</option>)}</select></label>
 {more&&<button type="button" className="plain" disabled={paging||busy} onClick={load}>Load older analyses</button>}
 <label>Job description<textarea disabled={busy} rows={11} required minLength={20} maxLength={15000} placeholder="Paste the requirements and preferred qualifications…" value={job} onChange={e=>{change(e.target.value);set(undefined)}}/></label>
 <small>The job text and comparison are saved to local history.</small>
 <button disabled={busy||!list.some(i=>i.id===id)} className="wide">{busy?'Comparing…':'Compare skills'}</button>
 <button className="plain" type="button" onClick={()=>go('Analyzer')}>Analyze another resume</button></form>
 <section className="panel"><h2>Skill coverage</h2>{data?<><p>{data.resume}</p>{data.version==='coverage-1'&&<small>Saved with the earlier matching rules. Compare again to use the updated rules.</small>}{data.score===null?<p>No recognized skill phrases in the posting. Coverage is unavailable.</p>:<><Ring value={data.score}/><p>{data.covered} of {data.total} weighted points · Required 3, mentioned 2, preferred 1. This measures phrases, not job suitability.</p>
 {['Required','Preferred','Mentioned'].map(k=>{const group=data.items.filter(i=>i.priority===k);return group.length>0&&<div key={k} className="factor"><h3>{k}</h3>{group.map(i=><div key={i.skill} className="factor"><div className="row"><b>{i.skill}</b><span className={i.present?'pill':''}>{i.present?'Matched':'Missing'}</span></div><small>“{i.evidence}”</small>{!i.present&&<p>If you have used {i.skill}, describe one concrete task in your resume. Otherwise, leave it out.</p>}</div>)}</div>})}</>}</>:<p>Paste a posting to see recognized phrases, their priority and gaps. Local rules infer priorities from headings and wording. Review mixed or ambiguous requirements yourself.</p>}</section></div>}</>
}
