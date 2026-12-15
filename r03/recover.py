"""Read-only inspection of source. Copy verified prefix into a separate, new directory."""
from capture import *
def recover(src,dst):
 if dst.exists() or src.resolve() in dst.resolve().parents:raise ValueError('use a new independent path')
 dst.mkdir(parents=True);tip='';count=0
 for ix in sorted((src/'index').glob('*.json')):
  try:
   data=ix.read_bytes();m=json.loads(data);p=Path(m['path'])
   if p.is_absolute() or '..' in p.parts or len(p.parts)!=2:raise ValueError
   b=(src/'raw'/p).read_bytes()
   if sha(b)!=m['sha256'] or m['prev']!=tip or len(b)!=m['bytes']:break
   rows=zstd.ZstdDecompressor().decompress(b).splitlines()
   if len(rows)!=m['rows'] or any(v2.utc(json.loads(r)['utc_ns'])!=m['day'] for r in rows):break
  except (ValueError,KeyError,OSError,zstd.ZstdError):break
  exclusive(dst/'raw'/p,b);exclusive(dst/'index'/ix.name,data)
  tip=sha(data);count+=1
 print('verified prefix blocks',count,'source raw blocks',len(list((src/'raw').glob('*/*.zst'))))
 scan(dst,True)
def settle(root):
 pending,_=scan(root);s=Store(root,32*1024**2)
 if size(root)>s.cap-4096:raise ValueError('quota')
 for t in sorted(pending)[:4]:
  if t+300>time.time():continue
  a=v2.Polymarket.lookup(t)
  if a['payout']:s.write('resolution',**a)
  else:s.write('unresolved',t=t)
 s.seal();scan(root,True)
if __name__=='__main__':
 if sys.argv[1]=='prefix':recover(Path(sys.argv[2]),Path(sys.argv[3]))
 elif sys.argv[1]=='settle':settle(Path(sys.argv[2]))
 else:raise ValueError
