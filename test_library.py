from test_forma import client,register,db
from storage import save

def test_private_library():
    a,b=client(),client()
    data=register(a)
    register(b)
    with db() as c:
        uid=c.execute('select id from users where email=?',(data['email'],)).fetchone()[0]
        for i in range(21):
            item=save(c,uid,'analysis','Sample',dict(score=i),'readiness-1')
        save(c,uid,'analysis','Earlier',dict(score=99),'older')
        save(c,uid,'match','Role',dict(analysis_id=item['id']),'coverage-1')
    summary=a.get('/api/overview').json()
    assert [x['score'] for x in summary['scores']]==list(range(11,21))
    assert len(summary['recent'])==4
    assert a.get('/api/records?kind=analysis').json()['more']
    assert len(a.get('/api/records?kind=analysis&offset=20').json()['items'])==2
    path='/api/records/'+str(item['id'])
    assert b.get('/api/overview').json()['counts']=={}
    assert b.get(path).status_code==b.delete(path).status_code==404
    assert a.delete(path).status_code==200
    assert a.get('/api/overview').json()['counts']=={'analysis':21}
    assert a.post('/api/profile',json={'name':'Avery'}).json()['name']=='Avery'
    assert a.request('DELETE','/api/account',json={'password':'wrong fixture password'}).status_code==403
    assert a.request('DELETE','/api/account',json={'password':data['password']}).status_code==200
    assert a.get('/api/me').status_code==401 and b.get('/api/me').status_code==200
    with db() as c:
        for t in ['records','sessions']:
            assert not c.execute('select 1 from '+t+' where owner=?',(uid,)).fetchone()
        assert not c.execute('pragma foreign_key_check').fetchall()
