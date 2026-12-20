"""The preview and PDF consume the same text coordinates in A4 points."""
from pathlib import Path
from io import BytesIO
import os, re, threading
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from fastapi import HTTPException
from pydantic import BaseModel,Field,ConfigDict

styles={
 'Minimal':('#26332e','left',False),
 'Professional':('#244969','band',False),
 'Modern':('#00664f','rail',False),
 'Executive':('#703c29','center',True),
 'Fresher':('#504483','top',False),
 'ATS single column':('#151515','simple',False)}
sections=['Professional summary','Experience','Education','Skills','Projects','Certifications','Achievements']
fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
for alias,filename in [('Body','arial'),('Strong','arialbd'),('Serif','georgiab')]:
    pdfmetrics.registerFont(TTFont(alias,str(fonts/(filename+'.ttf'))))
lock=threading.Lock()

class Draft(BaseModel):
    model_config=ConfigDict(extra='forbid',str_strip_whitespace=True)
    title:str=Field(min_length=1,max_length=96)
    template:str
    name:str=Field(max_length=90)
    role:str=Field(max_length=100)
    contact:str=Field(max_length=320)
    fields:dict[str,str]
    id:int|None=None
    revision:int=0
    def check(self):
        if self.template not in styles or set(self.fields)!=set(sections) or any(len(v)>4000 for v in self.fields.values()):
            raise HTTPException(422,'Invalid template or section. Use at most 4,000 characters per section.')

def render(d,download=False):
    d.check()
    with lock:
        return layout(d,download)

def layout(d,download):
    color,mode,serif=styles[d.template]
    pages=[]
    x=53 if mode=='rail' else 44
    width=595-x-44
    y=0
    def rect(left,top,w,h,fill):
        pages[-1].append(dict(x=left,y=top,w=w,h=h,color=fill))
    def page():
        nonlocal y
        if len(pages)>=8:raise HTTPException(422,'Shorten your resume to eight pages or fewer.')
        pages.append([])
        y=48
        if mode=='rail':rect(0,0,16,842,color)
        if mode=='top':rect(0,0,595,10,color)
        if len(pages)>1:rect(x,30,width,1,color)
    def lines(text,font,size):
        face=pdfmetrics.getFont(font).face
        line=''
        for word in text.split():
            if any(ord(ch) not in face.charWidths for ch in word):
                raise HTTPException(422,'A character is not supported by the PDF fonts. Remove emoji or use a supported alphabet.')
            trial=(line+' '+word).strip()
            if pdfmetrics.stringWidth(trial,font,size)<=width:
                line=trial
                continue
            if line:yield line
            line=''
            for char in word:
                if pdfmetrics.stringWidth(line+char,font,size)>width:
                    yield line
                    line=''
                line+=char
        if line:yield line
    def write(text,size=11,font='Body',ink='#242b31',center=False):
        nonlocal y
        for line in lines(text,font,size):
            if y+size+5>798:page()
            w=pdfmetrics.stringWidth(line,font,size)
            left=x+(width-w)/2 if center else x
            y+=size
            pages[-1].append(dict(x=left,y=y,text=line,size=size,font=font,color=ink,width=w))
            y+=size*.46
    page()
    if mode=='band':
        y=29
        rect(0,0,595,1,color)
    start=len(pages[0])
    write(d.name,26,'Serif' if serif else 'Strong',color,mode=='center')
    write(d.role,13,'Strong',color,mode=='center')
    write(d.contact,10,'Body','#414d56',mode=='center')
    if mode=='band':
        pages[0][0]['h']=y+15
        for r in pages[0][start:]:r['color']='#ffffff'
        y+=19
    elif mode!='simple':rect(x,y+7,width,1.4,color)
    y+=12
    order=sections if mode!='top' else [sections[i] for i in (0,2,4,3,1,5,6)]
    for name in order:
        content=d.fields[name].strip()
        if not content:continue
        if y+57>798:page()
        y+=10
        write(name if mode in ('simple','center') else name.upper(),12,'Serif' if serif else 'Strong',color)
        y+=3
        for line in content.splitlines():
            if line.strip():write(line)
            else:y+=5
    if not download:return pages
    if not d.name or not any(v.strip() for v in d.fields.values()):
        raise HTTPException(422,'Enter your name and at least one section before downloading.')
    stream=BytesIO()
    pdf=Canvas(stream,pagesize=(595,842),pageCompression=1)
    pdf.setTitle('Resume')
    pdf.setAuthor('FORMA')
    for commands in pages:
        for r in commands:
            pdf.setFillColor(r['color'])
            if 'text' in r:
                pdf.setFont(r['font'],r['size'])
                pdf.drawString(r['x'],842-r['y'],r['text'])
            else:pdf.rect(r['x'],842-r['y']-r['h'],r['w'],r['h'],fill=1,stroke=0)
        pdf.showPage()
    pdf.save()
    return stream.getvalue()
