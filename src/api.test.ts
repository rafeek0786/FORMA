import {test,expect,vi,afterEach} from 'vitest'
import {api} from './common'
afterEach(()=>vi.unstubAllGlobals())
test('file name stays out of URLs and binary payload is unchanged',async()=>{
 const mock=vi.fn(async()=>Response.json({score:5}))
 vi.stubGlobal('fetch',mock)
 const file=new File(['text'],'A & B.pdf')
 expect(await api('analyze?kind=pdf',file)).toEqual({score:5})
 expect(mock).toHaveBeenCalledWith('/api/analyze?kind=pdf',expect.objectContaining({method:'POST',body:file,headers:expect.objectContaining({'X-Forma':'local','X-Forma-Title':'A%20%26%20B.pdf'})}))
})
test('a long filename cut at a non-BMP character can still be uploaded',async()=>{
 const mock=vi.fn(async()=>Response.json({}))
 vi.stubGlobal('fetch',mock)
 const file=new File(['text'],'a'.repeat(99)+'📄.docx')
 await api('analyze?kind=docx',file)
 expect(mock).toHaveBeenCalledWith('/api/analyze?kind=docx',expect.objectContaining({headers:expect.objectContaining({'X-Forma-Title':encodeURIComponent('a'.repeat(99)+'📄')})}))
})
test('download is binary',async()=>{
 vi.stubGlobal('fetch',async()=>new Response('abc',{headers:{'Content-Type':'application/pdf'}}))
 expect((await api('pdf',{})).size).toBe(3)
})
test('unstructured error never renders raw server output',async()=>{
 vi.stubGlobal('fetch',async()=>new Response('sensitive',{status:500}))
 await expect(api('overview')).rejects.toThrow('Please retry')
})
test('expired account clears workspace',async()=>{
 const w=new EventTarget(),clear=vi.fn()
 w.addEventListener('signed-out',clear)
 vi.stubGlobal('window',w)
 vi.stubGlobal('fetch',async()=>Response.json({detail:'Expired'},{status:401}))
 await expect(api('overview')).rejects.toThrow('Expired')
 expect(clear).toHaveBeenCalledOnce()
})
