import json,time
from fastapi import HTTPException

def save(c,uid,kind,title,data,version=None):
    timestamp=time.time_ns()//1000000
    ident=c.execute('insert into records(owner,kind,title,content,score,version,updated) values(?,?,?,?,?,?,?)',
        (uid,kind,title,json.dumps(data),data.get('score'),version,timestamp)).lastrowid
    return dict(id=ident,title=title,updated=timestamp,kind=kind,version=version,revision=1,**data)

def read(c,uid,ident):
    row=c.execute('select * from records where owner=? and id=?',(uid,ident)).fetchone()
    if not row:raise HTTPException(404,'Saved item not found.')
    record=dict(row)
    record.pop('owner')
    return unpack(record)

def unpack(record):
    data=json.loads(record.pop('content'))
    return {**record,**data}
