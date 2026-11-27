from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
from store import snapshot
import json,csv,io
ROOT=Path(__file__).resolve().parent
STATIC={'/':('index.html','text/html; charset=utf-8'),'/index.html':('index.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8')}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self): self.serve(False)
    def do_HEAD(self): self.serve(True)
    def serve(self,head):
        if self.headers.get('Host') not in ('127.0.0.1:8892','localhost:8892'):
            self.send_error(403); return
        path=urlsplit(self.path).path
        extra={}
        if path in STATIC:
            file,kind=STATIC[path]; body=(ROOT/file).read_bytes()
        elif path in ('/data.json','/report.json','/report.csv'):
            data=snapshot()
            if path.endswith('.csv'):
                out=io.StringIO(); fields=['case_id','time','severity','source','description']
                w=csv.DictWriter(out,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(data['events'])
                body=out.getvalue().encode('utf-8-sig'); kind='text/csv; charset=utf-8'
            else: body=json.dumps(data,ensure_ascii=False,indent=2).encode(); kind='application/json'
            if path.startswith('/report.'): extra['Content-Disposition']='attachment; filename="star-soc-'+path.split('.')[1]+'-report.'+path.split('.')[1]+'"'
        else: self.send_error(404); return
        self.send_response(200)
        headers={'Content-Type':kind,'Content-Length':str(len(body)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",**extra}
        for k,v in headers.items(): self.send_header(k,v)
        self.end_headers()
        if not head: self.wfile.write(body)
if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',8892),Handler).serve_forever()
