import json,datetime,csv,sys,collections,hashlib
from pathlib import Path
out=[];seen=set()
def epoch(x):return datetime.datetime.fromisoformat(x).timestamp()
for t in range(1796860800,1797120000,300):
 p=Path(sys.argv[1])/'labels_only'/f'{t}.json'
 a=json.loads(p.read_text());f=a['feed'];id=a['id']
 assert id not in seen and t==a['t'] and id==f['marketId']
 seen.add(id)
 assert f['priceFeedProvider']=='CHAINLINK' and f['priceFeedSymbol']=='BTCUSDT'
 assert a['status']=='RESOLVED' and [a[k] for k in ['decimalPrecision','makerFeeBps','takerFeeBps']]==[2,0,200]
 assert [e['node']['name'] for e in a['outcomes']['edges']]==['Up','Down']
 y='Up' if f['endPrice']>f['startPrice'] else 'Tie' if f['endPrice']==f['startPrice'] else 'Down'
 statuses=[r['node']['status'] for r in a['outcomes']['edges']]
 assert statuses=={'Up':['WON','LOST'],'Down':['LOST','WON'],'Tie':['WON','WON']}[y]
 assert y=='Tie' or a['resolution']['name']==y
 assert a['resolution']['status']=='WON'
 out.append([t,id,y,epoch(f['startPricePublishTime'])-t,epoch(f['endPricePublishTime'])-t-300,hashlib.sha256(p.read_bytes()).hexdigest(),a['resolution']['name'],*statuses])
with open('labels.csv','w',newline='') as h:
 w=csv.writer(h,lineterminator='\n');w.writerow('start_utc_s market result start_offset_s end_offset_s projection_sha256 resolution_name up_status down_status'.split());w.writerows(out)
for i in range(0,len(out),288):
 a=out[i:i+288];print(a[0][0],collections.Counter(r[2] for r in a),sum(any(r[3:5]) for r in a))
