"""Run a synthetic local workload against the real loopback launcher, never the user's DB."""
import io
import json
import os
from pathlib import Path
import secrets
import socket
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
import zipfile

import httpx
import psutil

ROOT = Path(__file__).resolve().parent.parent
clock = time.perf_counter
MIB = 1024**2
# Record actual interpreter and parser PIDs. A Windows venv may add a launcher.
BOOT = """
import runpy,sys,os,threading,uvicorn,subprocess
from pathlib import Path
home=Path(os.environ['FORMA_HOME'])
(home/'pid').write_text(str(os.getpid()))
launch=subprocess.Popen
def record(*args,**kw):
    p=launch(*args,**kw)
    if args and any(str(a).endswith('parser_worker.py') for a in args[0]):
        (home/'parser').write_text(str(p.pid))
    return p
subprocess.Popen=record
run=uvicorn.Server.run
def serve(self,*args,**kwargs):
    def stop():
        sys.stdin.readline()
        self.should_exit=True
    threading.Thread(target=stop,daemon=True).start()
    return run(self,*args,**kwargs)
uvicorn.Server.run=serve
runpy.run_path('start.py',run_name='__main__')
"""

def fixture():
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('word/document.xml','<document xmlns="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><body>'+
                   ''.join('<p><r><t>'+line+'</t></r></p>' for line in ['Skills','Python and SQL','Projects']+
                   ['Built 12 reports and reviewed inventory records with the sample team.']*14)+'</body></document>')
    return buf.getvalue()

def trial(home, account, analysis=None):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1',0))
        port=probe.getsockname()[1]
    addr='http://127.0.0.1:'+str(port)
    env=dict(os.environ,FORMA_PORT=str(port),FORMA_HOME=str(home),PYTHONIOENCODING='utf-8')
    report={}
    with httpx.Client(base_url=addr,headers={'Origin':addr,'X-Forma':'local'},trust_env=False,timeout=20) as c:
        start=clock()
        p=subprocess.Popen([sys.executable,'-B','-c',BOOT,'--no-browser'],cwd=ROOT,env=env,
                           stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        try:
            for _ in range(160):
                if p.poll() is not None:raise RuntimeError('Isolated launcher stopped before readiness')
                try:
                    if c.get('/api/health').json()=={'service':'FORMA','ready':True}:break
                except httpx.HTTPError:pass
                time.sleep(.05)
            else:raise RuntimeError('Startup did not complete')
            report['startup_seconds']=round(clock()-start,3)
            server=psutil.Process(int((home/'pid').read_text()))
            wrapper=psutil.Process(p.pid) if server.pid!=p.pid else None
            def rss():
                return server.memory_info().rss+(wrapper.memory_info().rss if wrapper else 0)
            report['ready_mib']=round(rss()/MIB,2)
            assert c.get('/').status_code==200
            c.post('/api/auth/'+('login' if analysis else 'register'),json=account).raise_for_status()
            if analysis is None:
                duplicate=subprocess.run([sys.executable,'-B','start.py','--no-browser'],cwd=ROOT,
                                         env=env,capture_output=True,timeout=15)
                assert duplicate.returncode and b'port unavailable' in duplicate.stderr
                report['duplicate_refused']=True
                fields=dict.fromkeys(['Professional summary','Experience','Education','Skills',
                                      'Projects','Certifications','Achievements'],'')
                fields['Skills']='Python, SQL, Excel'
                fields['Experience']='Built weekly reports and processed 300 records for sample data analysis.\n'*16
                draft=dict(title='Demo',template='Modern',fields=fields,name='Example Writer',role='Analyst',contact='')
                c.post('/api/drafts',json=draft).raise_for_status()
                start=clock()
                pdf=c.post('/api/pdf',json=draft).raise_for_status().content
                report['pdf_export_ms']=round((clock()-start)*1000,2)
                report['pdf_bytes']=len(pdf)
                import threading
                finished=threading.Event()
                peak=[0,0]
                def sample():
                    parser=None
                    while not finished.wait(.02):
                        try:
                            parent=rss()
                            path=home/'parser'
                            if path.exists():
                                pid=int(path.read_text())
                                if parser is None or parser.pid!=pid:parser=psutil.Process(pid)
                                child=parser.memory_info().rss if parser.is_running() else 0
                                peak[0]=max(peak[0],child)
                                parent+=child
                            peak[1]=max(peak[1],parent)
                        except (ValueError,psutil.NoSuchProcess,PermissionError):pass
                monitor=threading.Thread(target=sample)
                monitor.start()
                try:
                    for kind,content in [('pdf',pdf),('docx',fixture())]:
                        start=clock()
                        row=c.post('/api/analyze?kind='+kind,content=content).raise_for_status().json()
                        report[kind+'_analysis_ms']=round((clock()-start)*1000,2)
                        assert 'SQL' in row['skills']
                        if kind=='pdf':analysis=row
                finally:
                    finished.set()
                    monitor.join()
                assert 0<peak[0]<peak[1]
                report['parser_sampled_peak_mib'],report['combined_sampled_peak_mib']=[round(n/MIB,2) for n in peak]
                start=clock()
                result=c.post('/api/match',json={'job':'Required: SQL, Python, preferred: Docker.',
                              'analysis_id':analysis['id']}).raise_for_status().json()
                assert result['score']==86
                report['match_ms']=round((clock()-start)*1000,2)
            assert c.get('/api/records/'+str(analysis['id'])).json()['text']==analysis['text']
            timings=[]
            for _ in range(20):
                start=clock()
                assert c.get('/api/overview').json()['counts']=={'analysis':2,'draft':1,'match':1}
                timings.append((clock()-start)*1000)
            report.update(overview_p50_ms=round(statistics.median(timings),2),overview_p95_ms=round(sorted(timings)[18],2),
                          server_peak_mib=round(server.memory_info().peak_wset/MIB,2),final_mib=round(rss()/MIB,2))
        finally:
            output=p.communicate(b'stop\n',timeout=20)[0]
            assert p.returncode==0 and b'Application running successfully' in output
            report['clean_exit']=True
    return report,analysis

if __name__=='__main__':
    ram=psutil.virtual_memory()
    with tempfile.TemporaryDirectory(prefix='forma-measure-') as name:
        home=Path(name)
        identity=dict(name='Example',email='fixture@example.org',password=secrets.token_urlsafe(22))
        initial,row=trial(home,identity)
        restart,_=trial(home,identity,row)
        con=sqlite3.connect(home/'private.sqlite')
        try:
            assert con.execute('pragma integrity_check').fetchall()==[('ok',)]
            assert not con.execute('pragma foreign_key_check').fetchall()
        finally:con.close()
        print(json.dumps(dict(usable_gib=round(ram.total/2**30,2),available_gib=round(ram.available/2**30,2),
              initial=initial,restart=restart,integrity='ok',foreign_keys='ok'),indent=2))
