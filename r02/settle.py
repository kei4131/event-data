"""One finite settlement pass, without subscribing to any market."""
from recorder import Path,Polymarket,Store,time,verify,sys

def backfill(root):
 pending,unsealed=verify(root)
 if unsealed:raise ValueError('inspect unsigned partitions first')
 s=Store(root)
 try:
  for t in sorted(pending)[:100]:
   if t+300>time.time():continue
   try:
    m=Polymarket.lookup(t)
    if m['payout']:s.write('resolution',**m)
    else:s.write('unresolved',t=t)
   except Exception as e:s.write('lookup_error',t=t,error=type(e).__name__)
   time.sleep(.3)
 finally:s.seal()
 print(dict(s.c))
if __name__=='__main__':backfill(Path(sys.argv[1]))
