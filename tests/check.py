from pathlib import Path
import duckdb as d,pandas as pd,sys,hashlib
r=Path(sys.argv[1]);g=pd.read_csv(r/'labels.csv')
assert len(g)==11611 and g.t.is_unique and g.id.is_unique and g.cid.is_unique
assert g.win.isin([0,1]).all() and (g.t%300==0).all()
assert hashlib.sha256((r/'labels.csv').read_bytes()).hexdigest()==Path('manifests/labels.sha256').read_text().split()[0]
d.sql(f"create view s as from '{r}/seconds.parquet'")
assert d.sql('select count(*) from s where not ok or k not between 0 and 299 or ms not between 0 and 999 or z<0 or a not between 0 and 1000 or b not between 0 and 1000').fetchall()[0][0]==0
assert d.sql('select count(*) from (select t,k,u from s group by all having count(*)>1)').fetchall()[0][0]==0
print('PASS gamma projection, timing, token alignment, quote bounds and uniqueness')
