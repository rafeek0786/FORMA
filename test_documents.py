from test_forma import client,register
from io import BytesIO
from zipfile import ZipFile
from analysis_engine import analyze

SAMPLE="""Taylor Sample
test@example.org
Profile
Analyst focused on data quality and reporting in small business teams.
Skills
Python, SQL, Excel and Power BI
Education
Computing
Projects
Built 12 reports and automated checks for 300 records.
Designed new quality assurance reports."""
def document():
    b=BytesIO()
    with ZipFile(b,'w') as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('word/document.xml','<document xmlns="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><body>'+''.join('<p><r><t>'+s+'</t></r></p>' for s in SAMPLE.splitlines())+'</body></document>')
    return b.getvalue()

def test_document():
    c=client();register(c)
    u='/api/analyze?kind=docx&title=Sample'
    assert c.post(u,content=b'bad').status_code==422
    assert c.post(u.replace('docx','pdf'),content=document()).status_code==422
    r=c.post(u,content=document())
    assert r.status_code==200,r.text
    a=r.json()
    assert a['text']==SAMPLE and 'Power BI' in a['skills'] and 'Education' in a['sections']
    assert a['score']==sum(f['points'] for f in a['factors']) and sum(f['max'] for f in a['factors'])==100
    stranger=client();register(stranger)
    assert stranger.get('/api/records/'+str(a['id'])).status_code==404
    assert not stranger.get('/api/records?kind=analysis').json()['items']
    assert c.post(u,content=b'x'*6291457).status_code==413

def test_match():
    from matcher import match
    r=match(SAMPLE,'Requirements:\nPython, SQL and Tableau\nPreferred: AWS')
    assert r['covered']==6 and r['total']==10 and r['score']==60
    assert r['items'][-1]['priority']=='Preferred'
    assert match(SAMPLE,'Looking for a motivated person')['score'] is None
    c=client();register(c)
    a=c.post('/api/analyze?kind=docx&title=Sample',content=document()).json()
    body={'job':'Must have Python, SQL and Docker.','analysis_id':a['id']}
    assert c.post('/api/match',json=body).json()['score']==67
    other=client();register(other)
    assert other.post('/api/match',json=body).status_code==404

def test_pdf_and_edits():
    from documents import sections,styles
    from pypdf import PdfReader
    c=client();register(c)
    fields=dict.fromkeys(sections,'')
    fields['Experience']=('Analyzed 34 records and built reports.\n'*90).strip()
    d=dict(title='Test',name='Renée Sample',contact='sample@example.org',role='Data Analyst',template='Minimal',fields=fields)
    saved=c.post('/api/drafts',json=d).json()
    d.update(id=saved['id'],revision=1)
    assert c.post('/api/drafts',json=d).json()['revision']==2
    assert c.post('/api/drafts',json=d).status_code==409
    for style in styles:
        d['template']=style
        pages=c.post('/api/preview',json=d).json()
        pdf=c.post('/api/pdf',json=d)
        assert pdf.status_code==200
        doc=PdfReader(BytesIO(pdf.content))
        assert len(doc.pages)==len(pages)>=2
        for page,cmds in zip(doc.pages,pages):
            assert page.extract_text().splitlines()==[r['text'] for r in cmds if 'text' in r]
            assert all(r['y']<800 and r['x']+r['width']<=552 for r in cmds if 'text' in r)
    assert c.post('/api/analyze?kind=pdf&title=Export',content=pdf.content).json()['text'].startswith('Renée Sample')
    d['template']='bad'
    assert c.post('/api/pdf',json=d).status_code==422

def test_scoring():
    assert analyze(SAMPLE)==analyze(SAMPLE)
    assert 'Java' not in analyze('JavaScript')['skills']
    assert analyze('unrelated')['score']<analyze(SAMPLE)['score']
