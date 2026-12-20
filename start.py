"""Start the locally built UI with a single loopback server."""
import os, socket, sys, threading, time, urllib.request, json
from pathlib import Path
import uvicorn
from server import app,PORT,HOST,ROOT

def show():
    url='http://'+HOST
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(80):
        try:
            with opener.open(url+'/api/health',timeout=1) as r:
                if json.load(r).get('service')=='FORMA':
                    print(f'Application running successfully - {url}   |   Ctrl+C to stop',flush=True)
                    if os.name=='nt' and '--no-browser' not in sys.argv:
                        try: os.startfile(url)
                        except OSError: print('Open the local address above in your browser.')
                    return
        except (OSError, ValueError): pass
        time.sleep(.2)
    print('Startup check timed out. Check the server terminal.')

if __name__=='__main__':
    if not (ROOT/'dist/index.html').exists(): sys.exit('Missing frontend build. Run npm run build here first.')
    print('Starting application...',flush=True)
    with socket.socket() as sock:
        if os.name=='nt': sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        try: sock.bind(('127.0.0.1',PORT))
        except OSError: sys.exit('Local port unavailable. Check the existing application before restarting.')
        threading.Thread(target=show,daemon=True).start()
        uvicorn.Server(uvicorn.Config(app,log_level='critical',access_log=False,proxy_headers=False,limit_concurrency=32)).run(sockets=[sock])
