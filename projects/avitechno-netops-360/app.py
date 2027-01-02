#!/usr/bin/env python3
"""AVITECHNO NetOps-360 local operator console. Python stdlib only."""
import argparse, csv, io, ipaddress, json, math, os, re, secrets, socket, sqlite3, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from threading import BoundedSemaphore

BASE=Path(__file__).resolve().parent
WEB=BASE/'web'
CATALOG=json.loads((WEB/'tools.json').read_text())
GROUPS={x['name']:x['group'] for x in CATALOG}
SOURCES={k:v for k,v in GROUPS.items() if v!='Lab'}
STATIC={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript'),'/style.css':('style.css','text/css'),'/logo.png':('logo.png','image/png'),'/tools.json':('tools.json','application/json'),'/labs.json':('labs.json','application/json')}
MAX_BODY=256_000
MAX_ROWS=300
SAFE_NETS=tuple(map(ipaddress.ip_network,('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','127.0.0.0/8')))
FIELDS=('source','target','metric','value','unit','status','kind','time')
UNITS={'ms','Mbps','packets','bytes','count','percent','bool','sessions','none'}
STATUSES={'OK','WARN','FAIL','INFO'}
ALIAS=re.compile(r'^[A-Za-z0-9][A-Za-z0-9 _.-]{0,79}$')

def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def exact_ipv4(s):
    try: a=ipaddress.IPv4Address(s)
    except Exception as ex: raise ValueError('Use an exact numeric IPv4 address.') from ex
    if not any(a in n for n in SAFE_NETS) or a.is_multicast or a.is_unspecified or a.is_reserved:
        raise ValueError('Only loopback or explicitly configured private IPv4 addresses are permitted.')
    return str(a)
def number(x):
    if isinstance(x,bool): raise ValueError('Numeric measurement required.')
    try: n=float(x)
    except (ValueError,TypeError): raise ValueError('Numeric measurement required.')
    if not math.isfinite(n) or n<0 or n>1e15:raise ValueError('Measurement out of accepted range.')
    return n
def portnum(x):
    if isinstance(x,bool): raise ValueError('Port must be 1–65535.')
    if not isinstance(x,int) or not 1<=x<=65535: raise ValueError('Port must be an integer from 1 to 65535.')
    return x
def alias(x):
    if not isinstance(x,str) or not ALIAS.fullmatch(x):raise ValueError('Use a short, sanitized alias or metric (letters, numbers, space, dot, underscore, hyphen).')
    return x
def validate_row(raw,source):
    if not isinstance(raw,dict):raise ValueError('Each row must be an object.')
    allowed={'target','metric','value','unit','status'}
    if set(raw)-allowed:raise ValueError('Unknown fields: remove secrets, raw traffic and identifiers; allowed fields are target, metric, value, unit, status.')
    if source not in SOURCES:raise ValueError('Select a supported evidence source.')
    unit=raw.get('unit','none'); status=raw.get('status','INFO')
    if unit not in UNITS or status not in STATUSES:raise ValueError('Invalid unit or status.')
    return dict(source=source,target=alias(raw['target']),metric=alias(raw['metric']),value=number(raw['value']),unit=unit,status=status,kind='imported',time=now())
def parse_import(source,fmt,content):
    if source not in SOURCES or not isinstance(content,str) or len(content.encode('utf-8'))>MAX_BODY:raise ValueError('Invalid input or file too large.')
    if fmt=='iperf3':
        if source!='iPerf3':raise ValueError('Native format is only for iPerf3.')
        d=json.loads(content)
        if not isinstance(d,dict) or d.get('error') or not isinstance(d.get('end'),dict):raise ValueError('No completed iPerf3 measurement.')
        end=d['end']; rows=[]
        for k,metric in [('sum_sent','sent throughput'),('sum_received','received throughput'),('sum','aggregate throughput')]:
            if isinstance(end.get(k),dict) and 'bits_per_second' in end[k]:
                rows.append({'target':'authorized test','metric':metric,'value':number(end[k]['bits_per_second'])/1e6,'unit':'Mbps','status':'INFO'})
        if not rows:raise ValueError('No supported end.summary throughput values.')
    elif fmt=='json':
        rows=json.loads(content)
        if isinstance(rows,dict) and set(rows)=={'rows'}: rows=rows['rows']
    elif fmt=='csv':
        reader=csv.DictReader(io.StringIO(content)); rows=list(reader)
        if reader.fieldnames is None or len(set(reader.fieldnames))!=len(reader.fieldnames):raise ValueError('Invalid CSV header.')
    else:raise ValueError('Choose normalized CSV, JSON or native iPerf3 JSON.')
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_ROWS:raise ValueError('Import between 1 and 300 rows.')
    return [validate_row(x,source) for x in rows]

class Store:
    def __init__(self,path):
        self.path=path
        with sqlite3.connect(path) as db:db.execute('CREATE TABLE IF NOT EXISTS evidence(id INTEGER PRIMARY KEY,source TEXT,target TEXT,metric TEXT,value REAL,unit TEXT,status TEXT,kind TEXT,time TEXT)')
    def add(self,rows):
        with sqlite3.connect(self.path,timeout=5) as db:
            db.executemany('INSERT INTO evidence(source,target,metric,value,unit,status,kind,time) VALUES (?,?,?,?,?,?,?,?)',[tuple(x[k] for k in FIELDS) for x in rows])
    def list(self):
        with sqlite3.connect(self.path,timeout=5) as db:
            db.row_factory=sqlite3.Row
            return [dict(row) for row in db.execute('SELECT * FROM evidence ORDER BY id DESC LIMIT 2000')]
    def clear(self):
        with sqlite3.connect(self.path,timeout=5) as db:db.execute('DELETE FROM evidence')
def row(metric,value,unit,status,target):
    return dict(source='NetOps-360',target=target,metric=metric,value=round(value,3),unit=unit,status=status,kind='live',time=now())
def check(data,allowed):
    if data.get('authorized') is not True:raise ValueError('Confirm that you own or have permission to check the target.')
    kind=data.get('check')
    if kind=='resolver':
        if data.get('target')!='localhost':raise ValueError('Resolver test is restricted to localhost.')
        start=time.monotonic()
        try:
            values=socket.getaddrinfo('localhost',None,socket.AF_INET)
            ok=bool(values) and all(ipaddress.ip_address(x[4][0]).is_loopback for x in values)
        except OSError:ok=False
        return [row('localhost system resolver',1000*(time.monotonic()-start),'ms','OK' if ok else 'FAIL','localhost')]
    target=exact_ipv4(data.get('target')); port=portnum(data.get('port'))
    if target not in allowed:raise ValueError('Target not in the startup allowlist.')
    if kind!='tcp':raise ValueError('Only one TCP connect or local resolver check is supported.')
    start=time.monotonic()
    try:
        with socket.create_connection((target,port),timeout=1.5):ok=True
    except OSError:ok=False
    return [row('TCP connect port '+str(port),1000*(time.monotonic()-start),'ms','OK' if ok else 'FAIL',target)]
def as_csv(rows):
    out=io.StringIO(newline=''); writer=csv.DictWriter(out,fieldnames=FIELDS,extrasaction='ignore')
    writer.writeheader();writer.writerows(rows)
    return out.getvalue().encode()
class AppServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port,store,allowed):
        super().__init__(('127.0.0.1',port),Handler)
        self.store=store;self.allowed=allowed;self.token=secrets.token_urlsafe(32);self.slots=BoundedSemaphore(1);self.last_check=0.0
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def valid(self):
        host=self.headers.get('Host','')
        port=self.server.server_address[1]
        return host in (f'127.0.0.1:{port}',f'localhost:{port}')
    def respond(self,status,b,mime='application/json',attachment=None):
        if isinstance(b,(list,dict)):b=json.dumps(b,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'")
        self.send_header('X-Frame-Options','DENY')
        if attachment:self.send_header('Content-Disposition',f'attachment; filename="{attachment}"')
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if not self.valid():return self.respond(403,{'error':'Invalid Host'})
        path=urlparse(self.path).path
        if path in STATIC:
            name,mime=STATIC[path];return self.respond(200,(WEB/name).read_bytes(),mime)
        if path=='/api/session':return self.respond(200,{'token':self.server.token,'allowed_targets':sorted(self.server.allowed),'version':'1.0.0'})
        if path=='/api/evidence':return self.respond(200,{'rows':self.server.store.list()})
        if path=='/api/export.csv':return self.respond(200,as_csv(self.server.store.list()),'text/csv; charset=utf-8','netops-evidence.csv')
        if path=='/api/export.json':return self.respond(200,{'rows':self.server.store.list()},attachment='netops-evidence.json')
        return self.respond(404,{'error':'Not found'})
    def do_POST(self):
        origin=self.headers.get('Origin')
        expected='http://'+self.headers.get('Host','')
        if not self.valid() or origin not in (None,expected) or not secrets.compare_digest(self.headers.get('X-NetOps-Token',''),self.server.token):
            return self.respond(403,{'error':'Local session verification failed'})
        if self.headers.get_content_type()!='application/json':return self.respond(415,{'error':'Send application/json'})
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=MAX_BODY:raise ValueError('Payload must be under 256 KB.')
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):raise ValueError('JSON object required.')
            path=urlparse(self.path).path
            if path=='/api/check':
                if not self.server.slots.acquire(False):return self.respond(429,{'error':'A check is already running'})
                try:
                    if time.monotonic()-self.server.last_check<0.75:return self.respond(429,{'error':'Wait before repeating a check'})
                    self.server.last_check=time.monotonic()
                    rows=check(data,self.server.allowed);self.server.store.add(rows)
                finally:self.server.slots.release()
            elif path=='/api/import':
                if data.get('sanitized') is not True:raise ValueError('Confirm evidence is sanitized and authorized.')
                rows=parse_import(data.get('source'),data.get('format'),data.get('content'))
                self.server.store.add(rows)
            elif path=='/api/clear':
                if data.get('confirm')!='CLEAR LOCAL EVIDENCE':raise ValueError('Explicit confirmation required.')
                self.server.store.clear();return self.respond(200,{'cleared':True})
            else:return self.respond(404,{'error':'Not found'})
            return self.respond(200,{'rows':rows})
        except (ValueError,TypeError,KeyError,OverflowError,csv.Error) as ex:return self.respond(400,{'error':str(ex)[:250]})
        except sqlite3.Error:return self.respond(503,{'error':'Local evidence database unavailable'})
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port',type=int,default=8765);p.add_argument('--allow-target',action='append',default=[],help='Exact owned private IPv4; repeat for additional targets.')
    p.add_argument('--db',default=str(BASE/'data'/'evidence.sqlite3'))
    a=p.parse_args(); allowed={'127.0.0.1',*(exact_ipv4(x) for x in a.allow_target)}; path=Path(a.db);path.parent.mkdir(parents=True,exist_ok=True)
    server=AppServer(a.port,Store(path),allowed); print(f'Open http://127.0.0.1:{server.server_address[1]} • Local only • Ctrl+C to stop',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
