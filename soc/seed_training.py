from pathlib import Path
import json
from store import initialize, connect
initialize()
root=Path(__file__).resolve().parent.parent
sim=json.loads((root/'fixtures/re-sim-events.json').read_text())
assert sim['synthetic'] is True
with connect() as c:
    c.execute('INSERT OR IGNORE INTO cases VALUES(?,?,?,?)',('LAB-RE-06','Synthetic reverse-engineering telemetry review','review','synthetic training only'))
    for e in sim['events']:
        c.execute('INSERT OR IGNORE INTO events(case_id,time,severity,source,description) VALUES(?,?,?,?,?)',(sim['case'],e['time'],e['severity'],e['source'],e['event']))
    for case,title,scope,events in [
        ('LAB-RE-07','Benign binary analysis and comparison','local training binary only',[('12:00','ghidra','Headless analysis and project save succeeded'),('12:01','rizin','Training symbol score found'),('12:02','integrity','Two distinct SHA-256 binary hashes recorded')]),
        ('LAB-RE-08','PE and ELF structure and synthetic memory review','benign local binaries and synthetic memory',[('13:00','pefile','PE32+ header verified'),('13:01','readelf','ELF sections recorded'),('13:02','volatility','Synthetic FileLayer record verified'),('13:03','cutter','Training file window observed')])]:
        c.execute('INSERT OR IGNORE INTO cases VALUES(?,?,?,?)',(case,title,'review',scope))
        for time,source,desc in events:
            c.execute('INSERT OR IGNORE INTO events(case_id,time,severity,source,description) VALUES(?,?,?,?,?)',(case,time,'low',source,desc))
from coverage import publish
publish()
print('Training cases initialized; historical events are training records, not new measurements.')
