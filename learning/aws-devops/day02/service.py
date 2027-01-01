from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json, argparse
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            status, message = 200, 'process alive'
        elif self.path == '/ready':
            ok = Path(__file__).with_name('dependency.ok').exists()
            status, message = (200, 'dependency ready') if ok else (503, 'dependency unavailable')
        else:
            status, message = 404, 'not found'
        payload = json.dumps({'status':status,'message':message}).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8765)
    HTTPServer(('127.0.0.1',p.parse_args().port),Handler).serve_forever()
