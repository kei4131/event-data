"""Clock diagnostics on original public archives. Never used for strategy selection."""
import duckdb as d,sys
from pathlib import Path
r=Path(sys.argv[1])
d.sql("set timezone='UTC';set threads=2")
def clock(name,sql):
 print(name,'raw, unknown, negative, over 2s, median ms, max ms',d.sql(f"select count(*),countif(lag_ms is null),countif(lag_ms<0),countif(lag_ms>2000),median(lag_ms),max(lag_ms) from ({sql})").fetchall()[0],flush=True)
clock('BTC 235',f"select epoch_ms(recv::timestamptz)-epoch_ms(ts::timestamptz) lag_ms from '{r}/235/data/book_snapshots/*/*.parquet' where coin='btc'")
p=next(r.glob('999/**/*predict-orderbook*.gz'))
clock('999',f"select recv_ms-update_ts_ms lag_ms from read_json_auto('{p}',format='newline_delimited',columns={{recv_ms:'BIGINT',update_ts_ms:'BIGINT'}})")
for i in [12,188]:
 for field in ['quote_age_ms','book_age_ms']:clock(str(i)+' '+field,f"select {field} lag_ms from '{r}/{i}/*.parquet'")
