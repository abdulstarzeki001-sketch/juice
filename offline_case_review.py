from pathlib import Path
from collections import Counter
import json,hashlib
p=Path(__file__).resolve().parent
f=p/'fixtures'
manifest=json.loads((f/'sha256.json').read_text())
checks={name:hashlib.sha256((f/name).read_bytes()).hexdigest()==digest for name,digest in manifest.items()}
soc=json.loads((f/'soc-case.json').read_text())
custody=json.loads((f/'evidence-custody.json').read_text())
severity=dict(Counter(event['severity'] for event in soc['events']))
report={'scope':'synthetic fixtures only','evidence':{'verified':sum(checks.values()),'total':len(checks),'custody_events':len(custody['events'])},'soc':{'case':soc['case'],'event_count':len(soc['events']),'severity':severity,'timeline_ordered':[e['time'] for e in soc['events']]==sorted(e['time'] for e in soc['events'])}}
assert all(checks.values())
assert severity.get('high')==2 and report['soc']['timeline_ordered']
assert report['evidence']['custody_events']==3
print(json.dumps(report,indent=2))
