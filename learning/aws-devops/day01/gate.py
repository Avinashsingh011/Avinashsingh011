"""Release gate: fail closed if a readiness or synthetic transaction check fails."""
import argparse, json, sys, time, urllib.request, urllib.error

def check(base, path):
    try:
        with urllib.request.urlopen(base+path,timeout=2) as result:
            return result.status, json.loads(result.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())
    except (OSError, ValueError) as exc:
        return 0, {'error': type(exc).__name__}

def verify(port=8765, attempts=3, delay=1):
    base=f'http://127.0.0.1:{port}'
    for attempt in range(1, attempts+1):
        health,_ = check(base,'/health')
        ready,_ = check(base,'/ready')
        txn,body = check(base,'/transaction')
        passed = (health,ready,txn)==(200,200,200) and body.get('transaction')=='synthetic-read'
        print(json.dumps({'attempt':attempt,'health':health,'ready':ready,'transaction':txn,'release':'ALLOW' if passed else 'BLOCK'}))
        if passed: return 0
        if attempt != attempts: time.sleep(delay)
    return 1

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765); p.add_argument('--attempts',type=int,default=3); a=p.parse_args()
    if a.attempts < 1: p.error('attempts must be >=1')
    sys.exit(verify(a.port,a.attempts))
