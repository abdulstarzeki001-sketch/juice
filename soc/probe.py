from urllib.request import build_opener,ProxyHandler
from time import perf_counter
from datetime import datetime,timezone
from store import connect
o=build_opener(ProxyHandler({}))
rows=[]
for name,url in [('api','http://127.0.0.1:8888/health'),('monitor','http://127.0.0.1:8890/'),('lab','http://127.0.0.1:8891/'),('soc','http://127.0.0.1:8892/'),('juice-shop','http://127.0.0.1:3000/'),('webgoat','http://127.0.0.1:8080/WebGoat/login'),('webwolf','http://127.0.0.1:9090/WebWolf/')]:
    start=perf_counter()
    try:
        with o.open(url,timeout=2) as r: ok=int(r.status==200)
    except Exception: ok=0
    rows.append((datetime.now(timezone.utc).isoformat(),name,ok,round((perf_counter()-start)*1000,2)))
with connect() as c:
    c.executemany('INSERT INTO health(time,service,ok,ms) VALUES(?,?,?,?)',rows)
    c.execute('DELETE FROM health WHERE id NOT IN (SELECT id FROM health ORDER BY id DESC LIMIT 10080)')
for row in rows: print(*row)

from coverage import publish
publish()
