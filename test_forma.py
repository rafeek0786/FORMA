import os,tempfile,secrets
from pathlib import Path
sandbox=tempfile.TemporaryDirectory()
os.environ['FORMA_HOME']=sandbox.name
from fastapi.testclient import TestClient
from server import app,HOST,db,migrate

base='http://'+HOST
headers={'Origin':base,'X-Forma':'local'}
def client():
    return TestClient(app,base_url=base,headers=headers)
def register(c):
    data=dict(name='Test Person',email=secrets.token_hex(6)+'@example.org',password=secrets.token_urlsafe(20))
    assert c.post('/api/auth/register',json=data).status_code==200
    return data

def test_session():
    c=client()
    assert c.get('/api/me').status_code==401
    data=register(c)
    assert c.get('/api/me').json()['email']==data['email']
    assert c.post('/api/logout',headers={'Origin':'https://example.org'}).status_code==403
    previous=c.get('/api/me').headers['x-workspace']
    prev=c.cookies.get('forma_sid')
    c.post('/api/logout')
    assert c.get('/api/me',headers={'Cookie':'forma_sid='+prev}).status_code==401
    assert c.post('/api/auth/login',json=data).status_code==200
    assert c.get('/api/me',headers={'Host':'example.org'}).status_code==400
    assert c.get('/api/overview',headers={'X-Workspace':previous}).status_code==401
    migrate()
    with db() as conn:
        assert conn.execute('pragma integrity_check').fetchone()[0]=='ok'
        assert conn.execute('select secret from users where email=?',(data['email'],)).fetchone()[0].startswith('$argon2id$')
