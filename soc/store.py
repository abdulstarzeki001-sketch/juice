from pathlib import Path
import sqlite3,json,datetime,hashlib
ROOT=Path(__file__).resolve().parent
DB=ROOT/'investigations.sqlite3'
def connect():
    c=sqlite3.connect(DB,timeout=5)
    c.row_factory=sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    return c
def initialize():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,title TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('open','review','closed')),scope TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),time TEXT NOT NULL,severity TEXT NOT NULL CHECK(severity IN ('low','medium','high')),source TEXT NOT NULL,description TEXT NOT NULL,UNIQUE(case_id,time,source,description));
        CREATE TABLE IF NOT EXISTS evidence(name TEXT PRIMARY KEY,sha256 TEXT NOT NULL,verified INTEGER NOT NULL CHECK(verified IN (0,1)));
        CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY,case_id TEXT REFERENCES cases(id),time TEXT NOT NULL,action TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS health(id INTEGER PRIMARY KEY,time TEXT NOT NULL,service TEXT NOT NULL,ok INTEGER NOT NULL,ms REAL NOT NULL);
        """)
        c.execute("INSERT OR IGNORE INTO cases VALUES(?,?,?,?)",('LAB-SOC-02','Synthetic authentication investigation','open','synthetic training only'))
        source=json.loads((ROOT.parent/'fixtures/soc-case.json').read_text())
        for e in source['events']:
            c.execute("INSERT OR IGNORE INTO events(case_id,time,severity,source,description) VALUES(?,?,?,?,?)",('LAB-SOC-02',e['time'],e['severity'],e['source'],e['event']))
        f=ROOT.parent/'fixtures'
        for name,digest in json.loads((f/'sha256.json').read_text()).items():
            verified=int(hashlib.sha256((f/name).read_bytes()).hexdigest()==digest)
            c.execute("INSERT INTO evidence VALUES(?,?,?) ON CONFLICT(name) DO UPDATE SET sha256=excluded.sha256,verified=excluded.verified",(name,digest,verified))
    DB.chmod(0o600)
def resources():
    values={}
    for line in Path('/proc/meminfo').read_text().splitlines():
        key,_,rest=line.partition(':')
        if key in ('MemTotal','MemAvailable','SwapTotal','SwapFree'):
            values[key]=int(rest.split()[0])//1024
    available=values.get('MemAvailable',0)
    return {'total_mib':values.get('MemTotal',0),'available_mib':available,'swap_mib':values.get('SwapTotal',0),'swap_free_mib':values.get('SwapFree',0),'training_readiness':'ready_for_review' if available>=2048 else 'deferred','review_threshold_mib':2048}
def snapshot():
    with connect() as c:
        def rows(q): return [dict(r) for r in c.execute(q)]
        return {'resources':resources(),'scope':'synthetic training only','cases':rows('SELECT * FROM cases ORDER BY id'),'events':rows('SELECT * FROM events ORDER BY time,id'),'evidence':rows('SELECT * FROM evidence ORDER BY name'),'severity':rows('SELECT severity,count(*) AS count FROM events GROUP BY severity'),'health':rows('SELECT service,count(*) AS samples,sum(ok) AS successes,round(avg(ms),2) AS avg_ms FROM health GROUP BY service'),'recent_health':rows('SELECT time,service,ok,ms FROM health ORDER BY id DESC LIMIT 15'),'history':rows('SELECT case_id,time,action FROM history ORDER BY id DESC LIMIT 30')}
def set_status(case,status):
    assert status in ('open','review','closed')
    with connect() as c:
        changed=c.execute('UPDATE cases SET status=? WHERE id=?',(status,case)).rowcount
        if changed!=1: raise ValueError('Unknown case')
        c.execute('INSERT INTO history(case_id,time,action) VALUES(?,?,?)',(case,datetime.datetime.now(datetime.timezone.utc).isoformat(),'status:'+status))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--status',nargs=2,metavar=('CASE','STATUS'))
    args=parser.parse_args()
    initialize()
    if args.status: set_status(*args.status)
    print(json.dumps(snapshot(),ensure_ascii=False,indent=2))
