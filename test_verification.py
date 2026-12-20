"""Synthetic tests. Loading test_forma first isolates SQLite before importing server."""
import sys, os, io, subprocess, time, zipfile
from pathlib import Path
import pytest
from fastapi import HTTPException
from test_forma import client, register, db, base, headers
from test_documents import document
import analysis_engine as engine
from matcher import match
from documents import sections

def test_mixed_priority_and_empty_job():
    report=match('Python and SQL','Required: Python, SQL, preferred: Docker.')
    assert [i['priority'] for i in report['items']]==['Required','Required','Preferred']
    assert report['score']==86 and report['total']==7
    assert match('Docker','Optional: Docker; Must have Docker')['items'][0]['priority']=='Required'
    assert not match('JavaScript and HTML','Java and C++ required')['covered']
    c=client()
    register(c)
    assert c.post('/api/match',json={'analysis_id':1,'job':' '*25}).status_code==422

def test_parser_uses_monitored_process_and_recovers(monkeypatch):
    if os.name=='nt' and sys.prefix!=sys.base_prefix:
        command=engine.worker_command('pdf')
        probe=command[:command.index('-c')+1]+['import os;print(os.getpid())']
        with subprocess.Popen(probe,stdout=subprocess.PIPE) as p:
            assert int(p.communicate(timeout=5)[0])==p.pid
    with monkeypatch.context() as patch:
        patch.setattr(engine,'PARSER_RSS_LIMIT',1024)
        patch.setattr(engine,'worker_command',lambda kind:[sys.executable if os.name!='nt' else sys._base_executable,
            '-I','-B','-c','import time;time.sleep(4)'])
        start=time.monotonic()
        with pytest.raises(HTTPException) as failed:
            engine.parse(b'test','docx')
        assert failed.value.status_code==422 and time.monotonic()-start<3
    assert 'Python' in engine.parse(document(),'docx')

def test_docx_word_separators_and_unsupported_uploads():
    stream=io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(document())) as source,zipfile.ZipFile(stream,'w') as out:
        for n in source.namelist():
            out.writestr(n,source.read(n).replace(b'Python, SQL',b'Python</t><tab/><t>SQL'))
    assert 'Python\tSQL' in engine.parse(stream.getvalue(),'docx')
    with zipfile.ZipFile(stream,'a') as out:
        out.writestr('word/vbaProject.bin',b'fixture')
    with pytest.raises(HTTPException):
        engine.parse(stream.getvalue(),'docx')
    with pytest.raises(HTTPException):
        engine.parse(b'%PDF-damaged','pdf')

def test_document_bounds_and_privacy():
    a,b=client(),client()
    register(a)
    register(b)
    fields=dict.fromkeys(sections,'')
    doc=dict(title='Only A',template='Executive',name='Example',role='',contact='',fields=fields)
    assert a.post('/api/pdf',json=doc).status_code==422
    fields['Skills']='Python and SQL'
    stored=a.post('/api/drafts',json=doc).json()
    assert b.post('/api/drafts',json={**doc,'id':stored['id'],'revision':1}).status_code==409
    assert a.get('/api/records/'+str(stored['id'])).json()['revision']==1
    fields['Skills']='📄'
    assert a.post('/api/pdf',json=doc).status_code==422
    fields['Skills']='Line\n'*600
    assert a.post('/api/pdf',json=doc).status_code==422
    fields['Skills']='x'*4001
    assert a.post('/api/drafts',json=doc).status_code==422

def test_request_boundary_and_logout():
    session=client()
    details=register(session)
    view=session.get('/api/overview')
    assert view.headers['cache-control']=='no-store'
    assert "frame-ancestors 'none'" in view.headers['content-security-policy']
    assert session.get('/api/overview',headers={'sec-fetch-site':'cross-site'}).status_code==403
    assert session.post('/api/profile',json={'name':'not allowed'},headers={'X-Forma':'wrong'}).status_code==403
    assert session.get('/api/me').json()['name']==details['name']
    assert session.post('/api/logout').status_code==200
    assert session.get('/api/records?kind=analysis').status_code==401
    assert session.get('/api/overview').status_code==401
    assert session.post('/api/auth/login',json=details).status_code==200
    with db() as conn:
        conn.execute('update sessions set expires=0 where owner=(select id from users where email=?)',(details['email'],))
    assert session.get('/api/me').status_code==401
    assert session.post('/api/analyze?kind=pdf',content=b'fixture').status_code==401
