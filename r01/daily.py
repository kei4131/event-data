import tarfile,tempfile,shutil,json,sys,time
from pathlib import Path
import duckdb as d
r=Path(sys.argv[1]);d.sql("set threads=2; set memory_limit='3GB';set preserve_insertion_order=false")
(r/'days').mkdir(exist_ok=True)
for i,f,*_ in json.load(open('files.json')):
 if i!=170:continue
 p=r/'170'/f;out=r/'days'/(f[15:25]+'.parquet')
 if out.exists():continue
 if '--wait' in sys.argv:
  while not p.exists():time.sleep(3)
 if not p.exists():print('missing',p);continue
 with tempfile.TemporaryDirectory(dir=r) as temp:
  with tarfile.open(p,'r|gz') as tar:
   for j,m in enumerate(tar):
    if m.isfile() and m.name.startswith('dataset=books_100ms/'):
     with open(f'{temp}/{j}.parquet','wb') as dest:shutil.copyfileobj(tar.extractfile(m),dest)
  # Keep last observed snapshot, including empty books. Do not carry it over.
  d.sql(f"""copy (select market_index id, market_address cid, instrument tok,timestamp_ms//1000 sec,
  count(*) n,max(timestamp_ms) stamp, countif(side_asks[1]<>list_min(side_asks) or side_bids[1]<>list_max(side_bids)) disorder,
  max(struct_pack(ms:=timestamp_ms,a:=coalesce(side_asks[1],1),b:=coalesce(side_bids[1],0),neg:=-coalesce(ask_sizes[1],0))) v
  from '{temp}/*.parquet' group by all order by sec,id,tok) to '{out}.tmp' (format parquet,compression zstd)""")
  Path(str(out)+'.tmp').rename(out);print(out,flush=True)
