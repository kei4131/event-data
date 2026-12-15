"""Verify raw Binance bytes and order-independent projections. The R02 input hashes remain separate."""
from pathlib import Path
import hashlib,sys,duckdb as d,json,collections
raw,btc,sizes=map(Path,sys.argv[1:])
for row in [*open('inventory.log'),*open('more.log')]:
 a=row.split()
 if a[0].startswith('2026-') or a[0]=='trades.zip':
  p=raw/a[0]
  assert p.stat().st_size==int(a[3]) and hashlib.sha256(p.read_bytes()).hexdigest()==a[4]
assert (raw/'spot').read_text().split()[0]==hashlib.sha256((raw/'trades.zip').read_bytes()).hexdigest()
assert len(list(sizes.glob('*.parquet')))==48
for p in sorted(btc.glob('*.parquet')):
 print(p.name,d.sql(f"select count(*),count(distinct sec),bit_xor(hash(t)) from '{p}' t").fetchall())
print('sizes',d.sql(f"select count(*),count(distinct(t,k,u)),countif(matches>1),countif(sell<=0),bit_xor(hash(t,k,u,stamp,sell,matches)) from '{sizes}/*.parquet'").fetchall())
pages=list((raw/'gate02').glob('*.json'))
ann={a['id']:a for f in pages for a in json.load(open(f))}
print('Gate pages, distinct announcements',len(pages),len(ann))
print('Gate named product and fee in title',sum(any(y in a['title'].lower() for y in ['事件合约','event contract']) and any(y in a['title'].lower() for y in ['手续费','费率','fee']) for a in ann.values()))
