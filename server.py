"""FORMA local service. Only the loopback launcher serves the built interface."""
import hashlib, os, re, secrets, sqlite3, time
from pathlib import Path
from contextlib import contextmanager
from threading import Lock
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from pydantic import BaseModel, Field, ConfigDict

ROOT = Path(__file__).resolve().parent
HOME = Path(os.environ.get('FORMA_HOME', Path.home()/'AppData/Local/FORMA'))
if not HOME.is_absolute() or any('onedrive' in p.lower() for p in HOME.resolve().parts) or HOME.resolve().is_relative_to(ROOT):
    raise RuntimeError('Choose a local, private directory outside the project and OneDrive.')
HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
DB = HOME/'private.sqlite'
if DB.is_symlink() or DB.resolve().parent!=HOME.resolve():
    raise RuntimeError('The database must be a regular file in the private FORMA directory.')
PORT = int(os.environ.get('FORMA_PORT','8610'))
HOST = f'127.0.0.1:{PORT}'
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
hasher = PasswordHasher(time_cost=3, memory_cost=32768, parallelism=1)
auth_lock = Lock()
attempts = []
dummy = hasher.hash(secrets.token_urlsafe(24))

@contextmanager
def db():
    c = sqlite3.connect(DB, timeout=5)
    c.row_factory = sqlite3.Row
    try:
        c.execute('PRAGMA foreign_keys=ON')
        c.execute('PRAGMA secure_delete=ON')
        with c:
            yield c
    finally:
        c.close()

def migrate():
    with db() as c:
        ver = c.execute('pragma user_version').fetchone()[0]
        if ver > 1:
            raise RuntimeError('Database requires a newer FORMA release.')
        if ver == 0:
            c.executescript("""
            begin immediate;
            create table users(id integer primary key autoincrement, name text not null, email text unique not null, secret text not null);
            create table sessions(hash text primary key, owner integer not null references users on delete cascade, expires integer not null);
            create table records(id integer primary key autoincrement,owner integer not null references users on delete cascade,
             kind text check(kind in ('analysis','match','draft')), title text not null, content text not null,
             score integer, version text, updated integer not null, revision integer not null default 1);
            create index by_owner on records(owner,kind,updated desc,id desc);
            pragma user_version=1;
            commit;""")
migrate()

def failure(status,msg):
    return JSONResponse({'detail':msg}, status_code=status)

@app.middleware('http')
async def guard(req:Request, call_next):
    if req.headers.getlist('host') != [HOST]:
        return failure(400,'Invalid host.')
    if req.headers.get('sec-fetch-site')=='cross-site':
        return failure(403,'Open FORMA in its own local tab.')
    if req.method not in ('GET','HEAD'):
        if req.headers.getlist('origin') != ['http://'+HOST] or req.headers.getlist('x-forma')!=['local']:
            return failure(403,'Open FORMA at its local address and retry.')
        limit=6_291_456 if req.url.path=='/api/analyze' else 196608
        length=req.headers.get('content-length','0' if req.method=='DELETE' else '')
        if not length.isascii() or not length.isdigit() or len(length)>9 or int(length)>limit or req.headers.get('transfer-encoding'):
            return failure(413,'Request too large. Upload a PDF or DOCX up to 6 MiB.')
    if req.url.path.startswith('/api/') and req.url.path not in ('/api/me','/api/auth/login','/api/auth/register'):
        if 'x-workspace' in req.headers and req.headers['x-workspace']!=session_id(req)[:24]:
            return failure(401,'Session changed. Sign in again.')
    try:
        response=await call_next(req)
    except sqlite3.Error:
        return failure(503,'Local storage is unavailable. Check disk space and retry.')
    except Exception:
        # Avoid recording private request data from unhandled library errors.
        return failure(500,'Unable to complete this request. Please retry.')
    response.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
        'Referrer-Policy':'no-referrer','X-Frame-Options':'DENY',
        'Content-Security-Policy':"default-src 'self'; object-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-src 'self' blob:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"})
    return response

from fastapi.exceptions import RequestValidationError
@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return failure(422,'Please check required fields and text lengths.')

def session_id(req):
    return hashlib.sha256(req.cookies.get('forma_sid','').encode()).hexdigest()

def user(req:Request):
    with db() as c:
        row=c.execute('select u.* from users u join sessions s on s.owner=u.id where hash=? and expires>?',(session_id(req),time.time())).fetchone()
    if not row: raise HTTPException(401,'Sign in to continue.')
    return row

class Credentials(BaseModel):
    model_config=ConfigDict(extra='forbid')
    name:str=Field(default='',max_length=60)
    email:str=Field(max_length=180)
    password:str=Field(min_length=12,max_length=128)

@app.get('/api/me')
def me(req:Request,response:Response):
    response.headers["X-Workspace"]=session_id(req)[:24]
    u=user(req)
    return {'name':u['name'],'email':u['email']}

@app.post('/api/auth/{action}')
def auth(action:str, data:Credentials, req:Request, response:Response):
    email=data.email.strip().lower()
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or not data.password.strip():
        raise HTTPException(422,'Use a valid email and a password of 12–128 characters.')
    with auth_lock, db() as c:
        now=int(time.time())
        attempts[:]=[x for x in attempts if x>now-60]
        if len(attempts)>=10: raise HTTPException(429,'Too many attempts. Wait one minute.')
        attempts.append(now)
        if action=='register':
            if not data.name.strip(): raise HTTPException(422,'Enter a name.')
            try:
                uid=c.execute('insert into users(name,email,secret) values(?,?,?)',(data.name.strip(),email,hasher.hash(data.password))).lastrowid
            except sqlite3.IntegrityError:
                raise HTTPException(409,'Cannot create this account. Try signing in.')
        elif action=='login':
            row=c.execute('select * from users where email=?',(email,)).fetchone()
            try: hasher.verify(row['secret'] if row else dummy,data.password)
            except VerificationError: raise HTTPException(401,'Email or password is incorrect.')
            if not row: raise HTTPException(401,'Email or password is incorrect.')
            uid=row['id']
        else: raise HTTPException(404)
        attempts.pop()
        key=secrets.token_urlsafe(32)
        c.execute('delete from sessions where expires<=? or hash=?',(now,session_id(req)))
        c.execute('insert into sessions values(?,?,?)',(hashlib.sha256(key.encode()).hexdigest(),uid,now+28800))
        response.headers['X-Workspace']=hashlib.sha256(key.encode()).hexdigest()[:24]
        response.set_cookie('forma_sid',key,httponly=True,samesite='strict',max_age=28800)
        return dict(c.execute('select name,email from users where id=?',(uid,)).fetchone())

@app.post('/api/logout')
def logout(req:Request,response:Response):
    with db() as c:c.execute('delete from sessions where hash=?',(session_id(req),))
    response.delete_cookie('forma_sid')
    return {'ok':True}

@app.get('/api/health')
def health():
    return {'service':'FORMA','ready':True}

from storage import save,read
from analysis_engine import parse,analyze
from fastapi import Depends, Query

@app.get('/api/records')
def records(kind:str=Query(pattern='^(analysis|match|draft)$'),offset:int=Query(0,ge=0,le=1000000),u=Depends(user)):
    with db() as c:
        rows=c.execute('select id,title,kind,score,version,updated,revision from records where owner=? and kind=? order by updated desc,id desc limit 21 offset ?',(u['id'],kind,offset)).fetchall()
    return {'items':[dict(r) for r in rows[:20]],'more':len(rows)>20}

@app.get('/api/records/{ident}')
def detail(ident:int,u=Depends(user)):
    with db() as c:return read(c,u['id'],ident)

@app.post('/api/analyze')
async def upload(req:Request,kind:str,u=Depends(user)):
    from starlette.concurrency import run_in_threadpool
    from urllib.parse import unquote
    title=unquote(req.headers.get('x-forma-title','Resume'))[:100]
    data=await req.body()
    text=await run_in_threadpool(parse,data,kind)
    report=await run_in_threadpool(analyze,text)
    with db() as c:return save(c,u['id'],'analysis',title.strip() or 'Resume',report,'readiness-1')

from matcher import match
class Job(BaseModel):
    analysis_id:int
    model_config=ConfigDict(str_strip_whitespace=True,extra='forbid')
    job:str=Field(min_length=20,max_length=15000)

@app.post('/api/match')
def compare(body:Job,u=Depends(user)):
    with db() as c:
        source=read(c,u['id'],body.analysis_id)
        if source['kind']!='analysis':raise HTTPException(422,'Select an analysis.')
        result=match(source['text'],body.job)
        c.execute('begin immediate')
        # Analysis rows are immutable. Recheck ownership after scoring, without
        # holding a writer lock during the dictionary scan.
        if not c.execute("select 1 from records where id=? and owner=? and kind='analysis'",(body.analysis_id,u['id'])).fetchone():
            raise HTTPException(404,'Saved item not found.')
        return save(c,u['id'],'match',source['title'],dict(**result,resume=source['title'],**body.model_dump()),'coverage-2')

from documents import Draft,render
import json
@app.post('/api/preview')
def preview(d:Draft,u=Depends(user)):return render(d)

@app.post('/api/pdf')
def pdf(d:Draft,u=Depends(user)):
    return Response(render(d,True),media_type='application/pdf',headers={'Content-Disposition':'attachment; filename="FORMA-resume.pdf"'})

@app.post('/api/drafts')
def draft(d:Draft,u=Depends(user)):
    d.check()
    content=d.model_dump(exclude={'title','id','revision'})
    with db() as c:
        if d.id is None:
            return save(c,u['id'],'draft',d.title,content)
        changed=c.execute("update records set title=?,content=?,updated=?,revision=revision+1 where owner=? and id=? and kind='draft' and revision=?",
            (d.title,json.dumps(content),time.time_ns()//1000000,u['id'],d.id,d.revision))
        if not changed.rowcount:raise HTTPException(409,'This draft changed or was deleted. Duplicate it to save a separate copy.')
        return read(c,u['id'],d.id)

@app.get('/api/overview')
def overview(u=Depends(user)):
    with db() as c:
        c.execute('begin')
        uid=(u['id'],)
        counts=dict(c.execute('select kind,count(*) from records where owner=? group by kind',uid))
        base='select id,title,kind,updated,score,version,revision from records where owner=? '
        recent=c.execute(base+'order by updated desc,id desc limit 4',uid)
        scores=c.execute(base+"and kind='analysis' and version='readiness-1' order by updated desc,id desc limit 10",uid)
        return dict(counts=counts,recent=list(map(dict,recent)),scores=list(map(dict,scores))[::-1])

@app.delete('/api/records/{ident}')
def remove(ident:int,u=Depends(user)):
    with db() as c:
        if not c.execute('delete from records where owner=? and id=?',(u['id'],ident)).rowcount:
            raise HTTPException(404,'Saved item not found.')
        c.execute("delete from records where owner=? and kind='match' and json_extract(content,'$.analysis_id')=?",(u['id'],ident))
    return {'ok':True}

class Profile(BaseModel):
    name:str=Field(min_length=1,max_length=60)

@app.post('/api/profile')
def profile(p:Profile,u=Depends(user)):
    if not p.name.strip():raise HTTPException(422,'Enter a display name.')
    with db() as c:c.execute('update users set name=? where id=?',(p.name.strip(),u['id']))
    return dict(name=p.name.strip(),email=u['email'])

class Confirm(BaseModel):
    password:str=Field(min_length=12,max_length=128)

@app.delete('/api/account')
def erase(p:Confirm,response:Response,u=Depends(user)):
    with auth_lock,db() as c:
        now=int(time.time())
        attempts[:]=[x for x in attempts if x>now-60]
        if len(attempts)>=10:raise HTTPException(429,'Too many attempts. Wait one minute.')
        try:hasher.verify(u['secret'],p.password)
        except VerificationError:
            attempts.append(now)
            raise HTTPException(403,'Password incorrect. Account retained.')
        c.execute('delete from users where id=?',(u['id'],))
    response.delete_cookie('forma_sid')
    return {'ok':True}

if (ROOT/'dist').is_dir():
    app.mount('/',StaticFiles(directory=ROOT/'dist',html=True))
