from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent/"fixtures"
m=json.loads((p/"sha256.json").read_text())
for n,h in m.items():
 assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
 print("PASS",n)
print("All fixtures verified")
