import {test,expect,type Page} from '@playwright/test'
import {randomUUID} from 'node:crypto'

async function enter(page:Page){
 await page.goto('/')
 await page.getByText('Create account').click()
 await page.getByLabel('Your name').fill('Taylor Sample')
 await page.getByLabel('Email address').fill(randomUUID()+'@example.org')
 await page.locator('[name=password]').fill(randomUUID())
 await page.getByRole('button',{name:'Create account'}).click()
 await expect(page.getByText('No scores yet')).toBeVisible()
}
async function nav(page:Page,label:string){
 if(await page.getByLabel('Open navigation').isVisible())await page.getByLabel('Open navigation').click()
 await page.getByRole('navigation').getByRole('button',{name:label,exact:true}).click()
}
test('keyboard, reflow, templates and recovery from invalid files',async({page})=>{
 const errors:string[]=[]
 page.on('pageerror',e=>errors.push(e.name))
 await enter(page)
 for(const [width,height] of [[1364,722],[768,768],[320,640]]){
  await page.setViewportSize({width,height})
  if(width===320){
   await page.getByLabel('Open navigation').click()
   await expect(page.getByLabel('Close navigation')).toBeFocused()
   await page.keyboard.press('Escape')
   await expect(page.getByLabel('Open navigation')).toBeFocused()
  }
  for(const area of ['Analyzer','Job Matcher','Templates','History','Settings','Builder','Overview']){
   await nav(page,area)
   await expect(page.locator('main h1')).toBeVisible()
   await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),{message:area+' at '+width,timeout:1800}).toBeLessThanOrEqual(1)
  }
 }
 await nav(page,'Analyzer')
 await page.getByLabel('Upload resume').setInputFiles({name:'empty.pdf',mimeType:'application/pdf',buffer:Buffer.from('broken')})
 await expect(page.getByRole('alert')).toContainText('Unsupported')
 await nav(page,'Templates')
 await page.getByText('Use template').last().click()
 const select=page.getByRole('combobox',{name:'Template',exact:true})
 await expect(select).toHaveValue('ATS single column')
 await page.getByLabel('Full name').fill('Taylor Sample')
 await page.getByLabel('Education',{exact:true}).fill('Example College')
 for(const option of ['Minimal','Professional','Modern','Executive','Fresher','ATS single column']){
   await select.selectOption(option)
   await expect(page.getByText('Saved locally',{exact:true})).toBeVisible()
   await expect(page.locator('svg.paper')).toContainText('Example College')
 }
 await page.getByRole('button',{name:'Duplicate'}).click()
 await expect(page.getByText('Saved locally',{exact:true})).toBeVisible()
 await nav(page,'History')
 await page.getByRole('button',{name:'Drafts'}).click()
 await expect(page.locator('.record')).toHaveCount(2)
 expect(errors).toEqual([])
})
test('a job match can reopen and rescore a source beyond the first page',async({page})=>{
 await enter(page)
 const headers={'Origin':new URL(page.url()).origin,'X-Forma':'local'}
 const data={title:'Example',template:'Modern',name:'Taylor Example',contact:'',role:'Analyst',
   fields:{'Professional summary':'Working with monthly records in a small example studio and writing clear weekly reports about inventory quality and missing data.',Experience:'',Education:'',Skills:'Python SQL',Projects:'',Achievements:'',Certifications:''}}
 const raw=await page.request.post('/api/pdf',{headers,data})
 expect(raw.status()).toBe(200)
 const bytes=await raw.body()
 let id=0
 for(let i=0;i<22;i++){
   const upload=await page.request.post('/api/analyze?kind=pdf',{headers:{...headers,'X-Forma-Title':'Edition'+i},data:bytes})
   expect(upload.status()).toBe(200)
   if(!i)id=(await upload.json()).id
 }
 const job='Required: SQL and Python, preferred: Docker.'
 const saved=await page.request.post('/api/match',{headers,data:{job,analysis_id:id}})
 expect((await saved.json()).score).toBe(86)
 await nav(page,'History')
 await page.getByRole('button',{name:'Job matches'}).click()
 await page.locator('.record').click()
 const pick=page.getByLabel('Saved resume')
 await expect(pick).toHaveValue(String(id))
 await page.getByRole('button',{name:'Load older analyses'}).click()
 await expect(pick.locator('option')).toHaveCount(22)
 expect(new Set(await pick.locator('option').allTextContents()).size).toBe(22)
 await page.getByLabel('Job description').fill('Must have SQL and Python.')
 await page.getByRole('button',{name:'Compare skills'}).click()
 await expect(page.locator('.ring b')).toHaveText('100')
})
