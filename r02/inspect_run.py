"""Audit stored frames and reconnection boundaries, independent of console counters."""
from recorder import *
root=Path(sys.argv[1]);pending,unsigned=verify(root)
assert not unsigned
opened={};counts=collections.Counter()
for p in sorted(root.glob('*/*.jsonl.gz')):
 print(p.name,digest(p))
 for x in map(json.loads,gzip.open(p)):
  k=x['kind'];counts[k]+=1
  if k in ['market','resolution']:
   print(k,x['market'],x['t'],x['payout'])
   if k=='market':opened[x['connection']]=State(x)
  if k=='frame':
   assert hashlib.sha256(x['raw'].encode()).hexdigest()==x['sha256']
   v=json.loads(x['raw']);s=opened[x['connection']]
   flags=[s.accept(a,x['utc_ns']//1000000) for a in (v if isinstance(v,list) else [v])]
   assert flags==x['flags']
   for f in flags:
    for e in f['entries']:counts[e[-1]]+=1
print(counts)
