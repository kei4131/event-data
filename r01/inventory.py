import sys,json,hashlib,datetime as dt,collections,gzip
from pathlib import Path
r=Path(sys.argv[1]);files=json.load(open('files.json'))
def digest(f):
 with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def dates(f):return dt.datetime.fromtimestamp(f.stat().st_mtime,dt.timezone.utc).isoformat(timespec='seconds')
for i in sorted(set(a[0] for a in files)):
 group=[a for a in files if a[0]==i];fs=[]
 for j,f,size,h,*_ in group:
  p=r/str(j)/f;fs.append(p);assert p.stat().st_size==size
  assert (digest(p) if len(h)==64 else hashlib.sha1(b'blob '+str(size).encode()+b'\0'+p.read_bytes()).hexdigest())==h
 print(i,len(fs),sum(f.stat().st_size for f in fs),min(map(dates,fs)),max(map(dates,fs)),flush=True)
for group in ['official/g','official/p','official/k','official/t','gate/','predict/']:
 fs=sorted(r.glob(group+'*.json'));h=hashlib.sha256()
 for p in fs:h.update((p.name+' '+digest(p)+'\n').encode())
 print(group,len(fs),min(map(dates,fs)),max(map(dates,fs)),h.hexdigest(),flush=True)
for p in sorted((r/'999').rglob('*.gz')):
 print(p.name,sum(1 for _ in gzip.open(p)),flush=True)
