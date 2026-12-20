import {createContext,useContext,useState} from 'react'
import {ArrowRight, FileText, Moon, Sun, LoaderCircle} from 'lucide-react'
export type User={name:string,email:string}
export type Item={id:number,title:string,kind:string,updated:number,score:number|null,version:string,revision:number}
export type Page='Overview'|'Analyzer'|'Job Matcher'|'Builder'|'Templates'|'History'|'Settings'
export type Target={page:Page,id?:number,template?:string}
export const State=createContext({} as {user:User,update:(u:User|null)=>void,go:(page:Page,id?:number,template?:string)=>void,target:Target,refresh:()=>void,epoch:number,block:{current:boolean}})
export const useApp=()=>useContext(State)
let workspace=''
export async function api(path:string,body?:unknown,method?:string){
 const binary=body instanceof File
 const response=await fetch('/api/'+path,{method:method??(body===undefined?'GET':'POST'),headers:{...(workspace?{'X-Workspace':workspace}:{}),...(binary?{'X-Forma-Title':encodeURIComponent(Array.from(body.name).slice(0,100).join(''))}:{}),'X-Forma':'local','Content-Type':binary?'application/octet-stream':'application/json'},body:binary?body:JSON.stringify(body)})
 if(!response.ok){
  if(response.status===401&&!path.startsWith('auth/'))window.dispatchEvent(new Event('signed-out'))
  const detail=(await response.json().catch(()=>null))?.detail
  throw Error(typeof detail==='string'?detail:'The request failed. Please retry.')
 }
 if(path==='me'||path.startsWith('auth/')) workspace=response.headers.get('X-Workspace')||''
 return response.headers.get('content-type')?.includes('application/pdf')?response.blob():response.json()
}
export const when=(ms:number)=>new Date(ms).toLocaleString(undefined,{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})
export function Logo(){return <div className="logo"><img src="/mark.svg" width="36" alt=""/>FORMA</div>}
export function Theme(){const [dark,set]=useState(document.documentElement.dataset.theme==='dark');return <button className="icon" aria-label={dark?'Use light theme':'Use dark theme'} onClick={()=>{const value=dark?'light':'dark';try{localStorage.setItem('forma.theme',value)}catch{/* Session theme only when storage is disabled. */}document.documentElement.dataset.theme=value;set(!dark)}}>{dark?<Sun/>:<Moon/>}</button>}
export function ErrorBox({error}:{error:string}){return error?<div role="alert">{error}</div>:null}
export function Loading(){return <div role="status"><LoaderCircle className="spin"/> Loading…</div>}
export function Empty({text='No saved analyses yet.'}:{text?:string}){const {go}=useApp();return <section className="panel empty"><FileText/><h3>{text}</h3><p>Upload a searchable PDF or DOCX to get started.</p><button onClick={()=>go('Analyzer')}>Analyze a resume <ArrowRight/></button></section>}
export function Heading({title,subtitle}:{title:string,subtitle:string}){return <div className="heading"><h1>{title}</h1><p>{subtitle}</p></div>}
