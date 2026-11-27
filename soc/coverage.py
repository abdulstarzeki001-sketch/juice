from pathlib import Path
from datetime import datetime, timezone, timedelta
import sqlite3,json
ROOT=Path(__file__).resolve().parent
SERVICES=('api','monitor','lab','soc','juice-shop','webgoat','webwolf')
def make_report(now=None):
    now=now or datetime.now(timezone.utc)
    start=now-timedelta(hours=24)
    output=[]
    with sqlite3.connect(ROOT/'investigations.sqlite3',timeout=5) as c:
        for name in SERVICES:
            rows=c.execute('SELECT time,ok FROM health WHERE service=? AND time>=? AND time<=? ORDER BY time',(name,start.isoformat(),now.isoformat())).fetchall()
            ts=[datetime.fromisoformat(row[0]) for row in rows]
            points=[start,*ts,now]
            gap=max((b-a).total_seconds() for a,b in zip(points,points[1:]))
            passed=sum(int(row[1]) for row in rows)
            accepted=bool(rows) and passed==len(rows) and gap<=360
            output.append({'service':name,'samples':len(rows),'successes':passed,'max_unobserved_minutes':round(gap/60,2),'first_sample':rows[0][0] if rows else None,'last_sample':rows[-1][0] if rows else None,'coverage_criterion_met':accepted})
    return {'window_hours':24,'generated_at':now.isoformat(),'coverage_gap_limit_minutes':6,'criteria':'all observed checks pass and no interval between observations or window edges exceeds six minutes','accepted':all(d['coverage_criterion_met'] for d in output),'services':output,'limitation':'Periodic observations do not prove continuous availability between samples.'}
def publish():
    result=make_report()
    target=ROOT.parent/'coverage-report.json'
    tmp=target.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,indent=2))
    tmp.replace(target)
    return result
if __name__=='__main__':
    print(json.dumps(publish(),indent=2))
