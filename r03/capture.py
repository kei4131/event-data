"""Bounded public R02 websocket client with a separate zstd storage adapter."""
import argparse,datetime,gzip,hashlib,json,os,sys,time,uuid,collections
from pathlib import Path
import zstandard as zstd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r02'))
import recorder as v2

def encode(x):return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def size(root):return sum(f.stat().st_size for f in root.rglob('*') if f.is_file())
def exclusive(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def rawrow(x):
 return {k:v for k,v in x.items() if k not in ('flags','sha256')} if x['kind']=='frame' else x
def scan(root,detail=False):
 # Detached SHA list and the data directory must agree in both directions.
 store=root/'raw';catalog=root/'index'
 blobs={x.relative_to(store).as_posix() for x in store.glob('*/*.zst')}
 opened=set();done=set();sessions=set();stops=set();n=0;previous=''
 for ix in sorted(catalog.glob('*.json')):
  m=json.loads(ix.read_bytes())
  if m['prev']!=previous or m['path'] not in blobs:raise ValueError('missing or reordered segment')
  previous=sha(ix.read_bytes())
  blobs.remove(m['path']);b=(store/m['path']).read_bytes()
  if len(b)!=m['bytes'] or sha(b)!=m['sha256']:raise ValueError('checksum')
  rows=zstd.ZstdDecompressor().decompress(b).splitlines()
  if len(rows)!=m['rows']:raise ValueError('row count')
  for line in rows:
   x=json.loads(line);kind=x['kind'];n+=1
   if v2.utc(x['utc_ns'])!=m['day']:raise ValueError('partition')
   if kind=='market':opened.add(x['t'])
   if kind=='resolution':done.add(x['t'])
   if kind=='start':sessions.add(x['session'])
   if kind=='stop':stops.add(x['session'])
 if blobs:raise ValueError('orphan raw segment, preserve for review')
 if detail:print(dict(rows=n,bytes=size(root),unclosed_sessions=len(sessions-stops),pending=len(opened-done),tip=previous))
 return opened-done,previous
def verify(root,full=True):return scan(root,full)[0],0
class Full(BaseException):pass
class Store:
 def __init__(self,root,cap=64*1024**2):
  self.root=root;self.cap=cap;self.used=size(root);self.c=collections.Counter();self.bytes=0
  self.session=uuid.uuid4().hex;self.buf=[];self.total=0;self.day=None;self.closed=False
  self.prev=scan(root)[1];self.seq=len(list((root/'index').glob('*.json')))
 def put(self,x):
  if self.closed:return
  d=v2.utc(x['utc_ns']);k=x['kind'];line=encode(rawrow(x))
  if self.day!=d or self.total+len(line)>1048576 or len(self.buf)>=512:self.seal()
  self.day=d;self.buf.append(line);self.total+=len(line);self.c[k]+=1
  if k in ('start','market','resolution','disconnect','boundary','stop','test_disconnect'):self.seal()
 def write(self,kind,ns=None,mono=None,**kw):
  self.put(dict(session=self.session,kind=kind,utc_ns=ns or time.time_ns(),monotonic_ns=mono or time.monotonic_ns(),**kw))
 def seal(self):
  if not self.buf or self.closed:return
  b=zstd.ZstdCompressor(level=6,write_checksum=True).compress(b''.join(self.buf))
  ident=f'{self.seq:010d}-{self.session}';path=self.day+'/'+ident+'.zst'
  m=encode(dict(path=path,day=self.day,bytes=len(b),rows=len(self.buf),sha256=sha(b),prev=self.prev))
  if self.used+len(b)+len(m)>self.cap-512:
   self.closed=True
   err=encode(dict(reason='quota',session=self.session,uncommitted=len(self.buf),last_tip=self.prev))
   if self.used+len(err)<=self.cap:exclusive(self.root/(ident+'.limit'),err)
   raise Full
  exclusive(self.root/'raw'/path,b);exclusive(self.root/'index'/(ident+'.json'),m)
  self.prev=sha(m);self.used+=len(b)+len(m);self.bytes+=len(b);self.seq+=1;self.buf=[];self.total=0

def run(root,seconds,cap,exercise):
 if not 1<=seconds<=60 or not 2<=cap<=256:raise ValueError('1..60 seconds and 2..256 MiB')
 limit=cap*1024**2
 if size(root)+4096>limit:raise ValueError('insufficient quota')
 src,check=v2.Store,v2.verify
 try:
  v2.Store=lambda r:Store(r,limit);v2.verify=verify
  v2.run(root,seconds,exercise)
 except Full:print('QUOTA STOP. Last uncommitted block excluded.');return 2
 finally:v2.Store,v2.verify=src,check
 scan(root,True);return 0
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('root',type=Path);p.add_argument('--seconds',type=int,default=10);p.add_argument('--mib',type=int,default=64)
 p.add_argument('--verify',action='store_true');p.add_argument('--exercise',action='store_true')
 a=p.parse_args()
 if a.verify:scan(a.root,True)
 else:sys.exit(run(a.root,a.seconds,a.mib,a.exercise))
