from fetch import root,one,cf
import zipfile,hashlib
with cf.ThreadPoolExecutor(3) as pool:
 for row in pool.map(one,[x.split() for x in open('more.txt')]):print(*row,flush=True)
p=root/'trades.zip'
if p.exists():
 assert hashlib.sha256(p.read_bytes()).hexdigest()==(root/'spot').read_text().split()[0]
 with zipfile.ZipFile(p) as z:
  with z.open(z.namelist()[0]) as f:
   first=next(f);count=1
   for line in f:count+=1
   print('prints, first/last microsecond',count,first.split(b',')[4],line.split(b',')[4])
