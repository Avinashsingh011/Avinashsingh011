import csv,http.client,io,json,socket,tempfile,threading,time,unittest
from pathlib import Path
from app import AppServer,Store,parse_import,exact_ipv4,check,CATALOG,as_csv
class TestNetOps(unittest.TestCase):
    def test_catalog_all_16(self):
        self.assertEqual(len(CATALOG),16);self.assertEqual(len({x['name'] for x in CATALOG}),16)
    def test_approved_addresses(self):
        self.assertEqual(exact_ipv4('192.168.1.1'),'192.168.1.1')
        for value in ['8.8.8.8','169.254.169.254','0.0.0.0','localhost','::1','127.1','10.0.0.0/24','224.0.0.1']:
            with self.assertRaises(ValueError):exact_ipv4(value)
    def test_every_evidence_source(self):
        for t in CATALOG:
            if t['group']=='Lab':continue
            with self.subTest(source=t['name']):
                r=parse_import(t['name'],'json','[{"target":"fictional","metric":"count","value":1}]')
                self.assertEqual(r[0]['source'],t['name'])
    def test_all_four_labs(self):
        labs=json.loads((Path(__file__).resolve().parents[1]/'web'/'labs.json').read_text())
        self.assertEqual(len(labs),4)
        for l in labs:
            self.assertTrue(0<=l['fault']<len(l['nodes']))
            self.assertTrue(all(x in {t['name'] for t in CATALOG} for x in l['tools']))
    def test_csv(self):
        rows=parse_import('Zabbix','csv','target,metric,value,unit,status\nlab,CPU,30,percent,OK')
        self.assertEqual(rows[0]['kind'],'imported');self.assertEqual(rows[0]['value'],30)
    def test_iperf_native(self):
        rows=parse_import('iPerf3','iperf3','{"end":{"sum_received":{"bits_per_second":100000000}}}')
        self.assertEqual(rows[0]['value'],100)
    def test_no_unknown_or_payload_fields(self):
        for s in ('[{"target":"foo","metric":"CPU","value":12,"secret":"x"}]',
                  '[{"target":"=cmd()","metric":"CPU","value":12}]',
                  '[{"target":"foo","metric":"CPU","value":NaN}]'):
            with self.assertRaises(ValueError):parse_import('Zabbix','json',s)
    def test_lab_no_import(self):
        with self.assertRaises(ValueError):parse_import('GNS3','json','[]')
    def test_check_consent(self):
        with self.assertRaises(ValueError):check({'check':'resolver','target':'localhost'}, {'127.0.0.1'})
    def test_check_allowlist(self):
        with self.assertRaises(ValueError):check({'check':'tcp','target':'192.168.1.1','port':80,'authorized':True},{'127.0.0.1'})
    def test_check_no_external_dns(self):
        with self.assertRaises(ValueError):check({'check':'resolver','target':'example.com','authorized':True},{'127.0.0.1'})
    def test_store(self):
        with tempfile.TemporaryDirectory() as td:
            store=Store(Path(td)/'test.db'); r=parse_import('Zabbix','json','[{"target":"lab","metric":"CPU","value":30}]');store.add(r)
            self.assertEqual(store.list()[0]['metric'],'CPU');self.assertEqual(len(list(csv.DictReader(io.StringIO(as_csv(store.list()).decode())))),1);store.clear();self.assertEqual(store.list(),[])
    def test_actual_local_socket(self):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0));sock.listen();p=sock.getsockname()[1]
            r=check({'check':'tcp','target':'127.0.0.1','port':p,'authorized':True},{'127.0.0.1'})
            self.assertEqual(r[0]['status'],'OK')
        r=check({'check':'tcp','target':'127.0.0.1','port':p,'authorized':True},{'127.0.0.1'})
        self.assertEqual(r[0]['status'],'FAIL')
    def test_real_resolver(self):
        r=check({'check':'resolver','target':'localhost','authorized':True},{'127.0.0.1'})
        self.assertEqual(r[0]['status'],'OK')
    def test_http_entrypoint(self):
        with tempfile.TemporaryDirectory() as td:
            server=AppServer(0,Store(Path(td)/'test.db'),{'127.0.0.1'});port=server.server_address[1]
            worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
            def request(method,path,body=None,headers=None):
                c=http.client.HTTPConnection('127.0.0.1',port,timeout=4);c.request(method,path,body,headers or {});r=c.getresponse();out=(r.status,r.read());c.close();return out
            try:
                status,doc=request('GET','/');self.assertEqual(status,200);self.assertIn(b'Operator console',doc)
                self.assertEqual(request('GET','/api/session',headers={'Host':'evil.example'})[0],403)
                session=json.loads(request('GET','/api/session')[1]);token=session['token']
                body=json.dumps({'source':'Zabbix','format':'json','content':'[{"target":"lab","metric":"CPU","value":30}]','sanitized':True})
                self.assertEqual(request('POST','/api/import',body,{'Content-Type':'application/json'})[0],403)
                headers={'Content-Type':'application/json','X-NetOps-Token':token}
                self.assertEqual(request('POST','/api/import',body,dict(headers,Origin='https://evil.example'))[0],403)
                self.assertEqual(request('POST','/api/import',body,headers)[0],200)
                self.assertEqual(len(json.loads(request('GET','/api/evidence')[1])['rows']),1)
                self.assertIn(b'lab',request('GET','/api/export.csv')[1]);self.assertEqual(request('GET','/logo.png')[0],200)
                self.assertEqual(request('GET','/../app.py')[0],404)
            finally:server.shutdown();server.server_close();worker.join()
if __name__=='__main__':unittest.main(verbosity=2)
