import requests,hashlib,sys
from pathlib import Path
for line in Path('probes.txt').read_text().splitlines():
 key,url=line.split()
 try:
  r=requests.get(url,timeout=15)
  print(key,r.status_code,len(r.content),hashlib.sha256(r.content).hexdigest(),flush=True)
 except requests.RequestException as err:print(key,type(err).__name__)
