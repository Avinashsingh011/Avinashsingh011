"""Repeatable end-to-end demonstration. Starts a local server and always stops it."""
import pathlib,subprocess,sys,time,urllib.request,socket
ROOT=pathlib.Path(__file__).resolve().parent
EVIDENCE=ROOT/'evidence'; EVIDENCE.mkdir(exist_ok=True)
FLAG=EVIDENCE/'dependency.ready'; LOG=EVIDENCE/'service.jsonl'
FLAG.unlink(missing_ok=True)
with socket.socket() as s:
    s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
with LOG.open('w',encoding='utf-8') as log:
    server=subprocess.Popen([sys.executable,'app.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=log)
    try:
        for i in range(50):
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{port}/health',timeout=.5): break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Local service did not start; see service.jsonl')
        for label,ready,expected in [('BEFORE recovery',False,1),('AFTER recovery',True,0)]:
            if ready: FLAG.touch()
            print(label,flush=True)
            result=subprocess.run([sys.executable,'gate.py','--port',str(port),'--attempts','2'],cwd=ROOT)
            print(f'Exit code: {result.returncode}; expected {expected}',flush=True)
            if result.returncode!=expected: raise RuntimeError('Unexpected release gate result')
        print('PASS: unhealthy release blocked, recovered transaction released.',flush=True)
    finally:
        server.terminate()
        try: server.wait(timeout=5)
        except subprocess.TimeoutExpired: server.kill(); server.wait()
        FLAG.unlink(missing_ok=True)
