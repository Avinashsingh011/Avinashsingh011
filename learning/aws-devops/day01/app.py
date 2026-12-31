"""Local service readiness exercise. No AWS SDK, credentials or external network."""
import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FLAG = ROOT / 'evidence' / 'dependency.ready'

def response(path, ready):
    if path == '/health':
        return 200, {'status': 'alive'}
    if path == '/ready':
        return (200, {'status':'ready'}) if ready else (503, {'status':'not_ready','dependency':'mock_database'})
    if path == '/transaction':
        return (200, {'status':'ok','transaction':'synthetic-read'}) if ready else (503, {'status':'unavailable'})
    return 404, {'error':'not_found'}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        started = time.monotonic()
        code, payload = response(self.path, FLAG.exists())
        raw = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(raw)))
        self.end_headers(); self.wfile.write(raw)
        print(json.dumps({'path':self.path,'status_code':code,'latency_ms':round((time.monotonic()-started)*1000,2)}),flush=True)
    def log_message(self, *args):
        pass

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'Local-only service: http://127.0.0.1:{args.port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
