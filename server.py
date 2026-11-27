from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
ROUTES={'/':('index.html','text/html; charset=utf-8'),'/index.html':('index.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/modules.json':('modules.json','application/json')}
for name in ('auth.log','sample.txt','inventory.json','http-headers.txt','incident.json','network.csv','secure-code.txt','sha256.json'):
    ROUTES['/fixtures/'+name]=('fixtures/'+name,'application/json' if name.endswith('.json') else 'text/plain; charset=utf-8')

for name in ('web-audit.txt', 'soc-events.json', 'forensic-timeline.csv', 'backup-policy.txt', 'iam-policy.json', 'dependency-review.txt', 'cloud-policy.json', 'privacy-review.txt', 'packet-summary.csv', 'threat-model.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"application/json" if name.endswith(".json") else "text/plain; charset=utf-8")
ROUTES["/fixtures/training.pcap"]=("fixtures/training.pcap","application/vnd.tcpdump.pcap")
for name in ('juice-shop-readiness.txt', 'webgoat-readiness.txt', 'evidence-custody.json', 'soc-case.json', 'static-analysis.txt', 'report-template.txt', 'scenario-catalog.json', 'stability-plan.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"application/json" if name.endswith(".json") else "text/plain; charset=utf-8")
for name in ('re-file-types.txt', 're-elf-header.txt', 're-symbols.txt', 're-disassembly.txt', 're-sample.c.txt', 're-binary-hashes.txt', 're-runtime.txt', 're-validation.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"text/plain; charset=utf-8")
for name in ('re-sim-events.json', 're-triage.txt', 're-false-positive.json', 're-case-report.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"application/json" if name.endswith(".json") else "text/plain; charset=utf-8")
ROUTES["/study-guide.txt"]=("study-guide.txt","text/plain; charset=utf-8")
for name in ('re-memory-layout.txt', 're-offline-protocol.txt', 're-debug-types.txt', 're-unit-results.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"text/plain; charset=utf-8")
ROUTES["/workbench.html"]=("workbench.html","text/html; charset=utf-8")
for name in ("re-yara-test.txt","re-tool-inventory.txt"):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"text/plain; charset=utf-8")
ROUTES["/cases.html"]=("cases.html","text/html; charset=utf-8")
for name in ('re-v7-ghidra.txt', 're-v7-rizin.txt', 're-v7-comparison.json', 're-v7-report.txt'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"application/json" if name.endswith(".json") else "text/plain; charset=utf-8")
ROUTES["/analysis-center.html"]=("analysis-center.html","text/html; charset=utf-8")
for name in ('re-v8-pe.txt', 're-v8-elf.txt', 're-v8-memory.txt', 're-v8-gui.txt', 're-v8-report.json'):
    ROUTES["/fixtures/"+name]=("fixtures/"+name,"application/json" if name.endswith(".json") else "text/plain; charset=utf-8")
ROUTES["/acceptance-report.json"]=("acceptance-report.json","application/json")
ROUTES["/operations-guide.txt"]=("operations-guide.txt","text/plain; charset=utf-8")
ROUTES["/coverage-report.json"]=("coverage-report.json","application/json")
class Handler(BaseHTTPRequestHandler):
    def do_GET(self): self.serve(False)
    def do_HEAD(self): self.serve(True)
    def serve(self,head):
        if self.headers.get('Host') not in ('127.0.0.1:8891','localhost:8891'):
            self.send_error(403); return
        route=ROUTES.get(urlsplit(self.path).path)
        if not route:
            self.send_error(404); return
        try: body=(ROOT/route[0]).read_bytes()
        except FileNotFoundError: self.send_error(404); return
        self.send_response(200)
        for key,val in [('Content-Type',route[1]),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")]:
            self.send_header(key,val)
        self.end_headers()
        if not head: self.wfile.write(body)
if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',8891),Handler).serve_forever()
