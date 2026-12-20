"""Run Playwright against a disposable database with explicit server shutdown."""
import os, tempfile, socket, threading, subprocess, time, sys, shutil
from pathlib import Path
os.environ['FORMA_HOME']=tempfile.mkdtemp(prefix='forma-test-')
os.environ['FORMA_EVIDENCE']=os.environ.get('FORMA_EVIDENCE',os.environ['FORMA_HOME'])
os.environ.setdefault('FORMA_CHROME',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
with socket.socket() as s:
    s.bind(('127.0.0.1',0))
    os.environ['FORMA_PORT']=str(s.getsockname()[1])
    from server import app, HOST
    import uvicorn
    daemon=uvicorn.Server(uvicorn.Config(app,log_level='critical',access_log=False))
    worker=threading.Thread(target=daemon.run,kwargs={'sockets':[s]},daemon=True)
    worker.start()
    try:
        for _ in range(100):
            if daemon.started:break
            time.sleep(.1)
        assert daemon.started
        print('Isolated test server ready',flush=True)
        status=subprocess.run(['node','node_modules/@playwright/test/cli.js','test','--workers=1',*sys.argv[1:]],timeout=250)
        sys.exit(status.returncode)
    finally:
        daemon.should_exit=True
        worker.join(timeout=6)
