"""Offline audit; no connection, account, or order client."""
from capture import *
from decimal import Decimal
def original(root):
 for f in sorted(root.glob('*/*.jsonl.gz')):
  yield from map(json.loads,gzip.open(f))
def recorded(root):
 scan(root)
 for m in sorted((root/'index').glob('*.json')):
  p=root/'raw'/json.loads(m.read_bytes())['path']
  yield from map(json.loads,zstd.ZstdDecompressor().decompress(p.read_bytes()).splitlines())
def derive(rows):
 states={}
 for x in rows:
  if x['kind']=='market':states[x['connection']]=v2.State(x)
  if x['kind']=='frame':
   a=json.loads(x['raw']);flags=[states[x['connection']].accept(v,x['utc_ns']//1000000) for v in (a if isinstance(a,list) else [a])]
   yield dict(session=x['session'],connection=x['connection'],utc_ns=x['utc_ns'],monotonic_ns=x['monotonic_ns'],sha256=sha(x['raw'].encode()),flags=flags)
def ratios(rows):
 seen=set();n=dup=pc=mirror=legs=0
 for x in rows:
  if x['kind']!='frame':continue
  n+=1;h=sha(x['raw'].encode());dup+=h in seen;seen.add(h)
  a=json.loads(x['raw'])
  for v in a if isinstance(a,list) else [a]:
   if v.get('event_type')!='price_change':continue
   pc+=1;items=v['price_changes'];legs+=len(items)
   if len(items)!=2:continue
   u,w=items
   mirror+=int(u['asset_id']!=w['asset_id'] and u['side']!=w['side'] and Decimal(u['size'])==Decimal(w['size']) and Decimal(u['price'])+Decimal(w['price'])==1)
 print(dict(frames=n,exact_repeats=dup,price_messages=pc,entries=legs,two_leg_mirrors=mirror))
def packed(rows):
 b=b''.join(encode(x) for x in rows)
 print('bytes plain gzip1 gzip9 zstd3 zstd6',len(b),*(len(gzip.compress(b,compresslevel=k,mtime=0)) for k in [1,9]),*(len(zstd.ZstdCompressor(level=k).compress(b)) for k in [3,6]))
def export(root,dest,cap=32*1024**2):
 # Derived records can be discarded/regenerated. Never touch raw.
 scan(root);buf=[];n=0
 for x in derive(recorded(root)):
  buf.append(encode(x));n+=1
  if len(buf)==512:
   publish(dest,buf,n,cap);buf=[]
 if buf:publish(dest,buf,n,cap)
def publish(dest,buf,n,cap):
 b=zstd.ZstdCompressor(level=6,write_checksum=True).compress(b''.join(buf))
 if size(dest)+len(b)>cap:raise ValueError('derived quota')
 exclusive(dest/f'{n:010d}.zst',b)
def stress(src,dest):
 if dest.exists():raise FileExistsError(dest)
 v2.verify(src)
 ratios(original(src))
 for tag,seq in [('full',original(src)),('causal',(rawrow(x) for x in original(src))),('derived',derive(original(src)))]:
  print(tag);packed(seq)
 s=Store(dest,32*1024**2)
 for row in original(src):s.put(row)
 s.seal()
 import itertools
 for a,b in itertools.zip_longest(original(src),recorded(dest)):assert rawrow(a)==b
 for a,b in itertools.zip_longest((x for x in original(src) if x['kind']=='frame'),derive(recorded(dest))):
  assert a['flags']==b['flags'] and a['sha256']==b['sha256']
 print('single pass compressed raw and index',size(dest/'raw'),size(dest/'index'))
 for _ in range(2):
  for row in original(src):s.put(row)
  s.seal()
 scan(dest,True)
 print('stress raw rows',sum(s.c.values()),'bytes',size(dest))
if __name__=='__main__':
 src,dest=map(Path,sys.argv[2:])
 if sys.argv[1]=='stress':stress(src,dest)
 elif sys.argv[1]=='derive':
  ratios(recorded(src));export(src,dest)
  print('raw,index,derived',size(src/'raw'),size(src/'index'),size(dest))
 else:raise ValueError
