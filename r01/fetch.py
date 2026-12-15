import json,time,sys,requests,hashlib,concurrent.futures as cf,datetime
from pathlib import Path
base=Path(sys.argv[1]);files=json.load(open('files.json'))
def fetch(a):
 i,f,size,h,repo,rev=a
 url=f'https://huggingface.co/datasets/{repo}/resolve/{rev}/{f}'
 p=base/str(i)/f;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  tmp=p.with_suffix('.part')
  for k in range(5):
   try:
    time.sleep(.28)
    pos=tmp.stat().st_size if tmp.exists() else 0
    if pos==size:break
    with requests.get(url,headers={'Range':f'bytes={pos}-'} if pos else {},stream=True,timeout=90) as r:
     r.raise_for_status()
     with tmp.open('ab' if r.status_code==206 else 'wb') as o:
      for chunk in r.iter_content(2**20):o.write(chunk)
    break
   except requests.RequestException:time.sleep(2**k)
  if not tmp.exists() or tmp.stat().st_size!=size:print('failed',p,flush=True);return
  tmp.rename(p)
 if len(h)==64:
  with p.open('rb') as src:actual=hashlib.file_digest(src,'sha256').hexdigest()
 else:actual=hashlib.sha1(b'blob '+str(size).encode()+b'\0'+p.read_bytes()).hexdigest()
 assert actual==h,(f,h,actual)
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),i,f,flush=True)
with cf.ThreadPoolExecutor(6) as pool:
 list(pool.map(fetch,[a for a in files if str(a[0]) in sys.argv[2:]]))
