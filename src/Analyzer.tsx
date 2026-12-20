import {useEffect,useState} from 'react'
import {UploadCloud,Check,ArrowUpRight} from 'lucide-react'
import {api,ErrorBox,Heading,Loading,useApp} from './common'
export type Analysis={id:number,title:string,score:number,text:string,words:number,sections:string[],skills:string[],factors:{label:string,points:number,max:number,evidence:string,tip:string}[]}
export function Tags({values}:{values:string[]}){return <div className="tags">{values.length?values.map(v=><span key={v}>{v}</span>):<small>None detected</small>}</div>}
export function Ring({value}:{value:number}){return <div className="ring" style={{background:'conic-gradient(var(--green) '+value+'%,var(--edge) 0)'}}><div><b>{value}</b><small>out of 100</small></div></div>}
export function Report({data}:{data:Analysis}){
 const {go}=useApp()
 return <div className="grid"><div className="stack">
 <section className="panel"><div className="kicker">ATS readiness · v1</div><Ring value={data.score}/><h2>{data.title}</h2><p>{data.words} words · {data.sections.length} sections</p><p>Rule-based guidance only. This is neither an employer ATS result nor a hiring probability.</p><button className="wide" onClick={()=>go('Job Matcher',data.id)}>Match a job <ArrowUpRight/></button></section>
 <section className="panel"><h3>Sections</h3><Tags values={data.sections}/><h3>Skill phrases</h3><Tags values={data.skills}/><small>Local dictionary matches. Review the extracted text before using these results.</small></section></div>
 <div className="stack"><section className="panel"><h2>Score breakdown</h2>{data.factors.map(f=><div key={f.label} className="factor"><div className="row"><strong>{f.label}</strong><b>{f.points}/{f.max}</b></div><progress value={f.points} max={f.max}/><small>{f.evidence}</small>{f.tip?<p>{f.tip}</p>:<span className="ok"><Check/> Full points</span>}</div>)}</section>
 <details className="panel"><summary>Extracted text preview</summary><pre>{data.text}</pre></details></div></div>
}
export default function Analyzer(){
 const {target,refresh}=useApp()
 const [data,set]=useState<Analysis>(),[err,error]=useState(''),[busy,wait]=useState(!!target.id)
 useEffect(()=>{if(target.id)api('records/'+target.id).then(set).catch(e=>error(e.message)).finally(()=>wait(false))},[target.id])
 async function analyze(file?:File){
  if(!file||busy)return
  set(undefined)
  const kind=file.name.split('.').pop()?.toLowerCase()
  if(!kind||!['pdf','docx'].includes(kind)||file.size>6291456){error('Choose a PDF or DOCX up to 6 MiB.');return}
  wait(true);error('')
  try{set(await api('analyze?kind='+kind,file));refresh()}catch(e){error((e as Error).message)}finally{wait(false)}
 }
 return <><Heading title="Resume analyzer" subtitle="Check how your resume reads as text and see which details could be clearer."/>
 <section className="panel drop" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();void analyze(e.dataTransfer.files[0])}}><UploadCloud/><div><h3>Drop a resume or choose a file</h3><small>Text PDF (up to 15 pages) or DOCX · 6 MiB max · No OCR</small><p>Extracted text and results are saved locally in History. Original files are not stored.</p></div><label className="pick">Choose file<input aria-label="Upload resume" type="file" accept=".pdf,.docx" disabled={busy} onChange={e=>{void analyze(e.target.files?.[0]);e.target.value=''}}/></label></section>
 <ErrorBox error={err}/>{busy?<Loading/>:data&&<Report data={data}/>}</>
}
