from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import build_opener, ProxyHandler
from urllib.parse import urlsplit
from html import escape
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8890
opener = build_opener(ProxyHandler({}))

class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in ("/", "/index.html"):
            self.send_error(404)
            return
        try:
            with opener.open("http://127.0.0.1:8888/health", timeout=3) as r:
                status = "ONLINE" if r.status == 200 else "DEGRADED"
                detail = "HTTP " + str(r.status)
        except Exception:
            status, detail = "OFFLINE", "Health check unavailable"
        color = "#45e6a2" if status == "ONLINE" else "#ff7885"
        stamp = escape(datetime.now().isoformat(timespec="seconds"))
        page = f"""<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="15"><title>STAR Local Lab Monitor</title><style>body{{background:#0b111b;color:#e6edf6;font:17px system-ui;margin:0;padding:32px}}main{{max-width:760px;margin:auto}}h1{{font-size:30px}}section{{background:#131e2d;border:1px solid #304058;border-radius:16px;padding:24px;margin:16px 0}}small{{color:#a9b8ca}}strong{{color:{color};font-size:30px}}code{{direction:ltr;display:inline-block}}a{{color:#8cc9ff}}</style><main><small>STAR / LOCAL LAB / READ ONLY</small><h1>مراقبة المختبر المحلي</h1><section><small>حالة خادم API</small><p><strong>{status}</strong></p><p dir="ltr">{detail}</p><code>127.0.0.1:8888</code></section><section>آخر فحص: <code>{stamp}</code><p>التحديث التلقائي: 15 ثانية</p><small>لا توجد أوامر تنفيذ أو بيانات اعتماد أو أدوات هجومية في هذه الواجهة.</small></section><a href="/">تحديث الحالة</a></main></html>"""
        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer((HOST, PORT), Dashboard).serve_forever()
