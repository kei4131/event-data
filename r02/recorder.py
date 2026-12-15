"""Bounded anonymous public feed recorder. No account, order or signing interface."""
import argparse,collections,datetime as dt,gzip,hashlib,json,os,signal,sys,time,uuid
from pathlib import Path
import requests,websocket

def digest(p):
 with p.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def utc(ns):return dt.datetime.fromtimestamp(ns/1e9,dt.timezone.utc).date().isoformat()
def projected(m):
 t=int(m['slug'].split('-')[-1])
 assert m['slug']==f'btc-updown-5m-{t}' and json.loads(m['outcomes'])==['Up','Down']
 assert int(dt.datetime.fromisoformat(m['eventStartTime']).timestamp())==t
 assert int(dt.datetime.fromisoformat(m['endDate']).timestamp())==t+300
 ids=json.loads(m['clobTokenIds']);assert len(set(ids))==2
 y=json.loads(m['outcomePrices']) if m.get('outcomePrices') else []
 return dict(t=t,end=t+300,market=m['id'],condition=m['conditionId'],tokens=ids,
             payout=y if m['closed'] and sorted(y)==['0','1'] else None,closed=m['closed'],tick=m.get('orderPriceMinTickSize'),fees=m.get('feeSchedule'))
class Polymarket:
 @staticmethod
 def lookup(t):
  response=requests.get(f'https://gamma-api.polymarket.com/events/slug/btc-updown-5m-{t}',timeout=5)
  response.raise_for_status()
  a=projected(response.json()['markets'][0]);assert a['t']==t
  if not a['payout'] and time.time()>=a['end']:
   # The event endpoint can lag the official closed-market index.
   r=requests.get('https://gamma-api.polymarket.com/markets',params={'id':a['market'],'closed':'true'},timeout=5)
   r.raise_for_status()
   if r.json():
    b=projected(r.json()[0])
    if not all(a[k]==b[k] for k in ('t','market','condition','tokens')):raise ValueError('market mismatch')
    return b
  return a
 @staticmethod
 def connect(ids):
  ws=websocket.create_connection('wss://ws-subscriptions-clob.polymarket.com/ws/market',timeout=5)
  ws.send(json.dumps({'type':'market','assets_ids':ids,'custom_feature_enabled':True}))
  ws.settimeout(1)
  return ws
class Predict:
 @staticmethod
 def connect(ids):raise PermissionError('Predict mainnet needs a permitted read-only key. Adapter disabled.')
class Gate:
 @staticmethod
 def connect(ids):raise PermissionError('Event feed and terms unverified. Adapter disabled.')
class Store:
 def __init__(self,root):
  self.root=root;self.file=None;self.n=0;self.c=collections.Counter();self.bytes=0;self.session=uuid.uuid4().hex
 def write(self,kind,ns=None,mono=None,**kw):
  ns=ns or time.time_ns();mono=mono or time.monotonic_ns()
  if self.file is None or utc(ns)!=self.day or self.n>=20000:
   self.seal();self.day=utc(ns)
   folder=self.root/self.day;folder.mkdir(parents=True,exist_ok=True)
   self.path=folder/f'{ns}-{uuid.uuid4().hex}.jsonl.gz'
   self.file=gzip.open(self.path,'xt',encoding='utf8',compresslevel=1);self.n=0;self.opened=set();self.done=set()
  if kind=='market':self.opened.add(kw['t'])
  if kind=='resolution':self.done.add(kw['t'])
  self.file.write(json.dumps(dict(session=self.session,kind=kind,utc_ns=ns,monotonic_ns=mono,**kw),separators=(',',':'))+'\n')
  self.c[kind]+=1;self.n+=1
  if self.n%100==0:self.file.flush()
 def seal(self):
  if not self.file:return
  self.file.close();self.file=None
  size=self.path.stat().st_size;self.bytes+=size
  meta=dict(sha256=digest(self.path),bytes=size,rows=self.n,markets=sorted(self.opened),resolved=sorted(self.done))
  with self.path.with_suffix('.seal').open('x',encoding='utf8') as f:json.dump(meta,f)
def verify(root,full=True):
 opened=set();done=set();rows=size=unsigned=0
 for p in sorted(root.glob('*/*.jsonl.gz')):
  seal=p.with_suffix('.seal')
  if not seal.exists():
   unsigned+=1;print('UNSEALED',p.name);continue
  meta=json.loads(seal.read_text())
  if full:
   if digest(p)!=meta['sha256'] or p.stat().st_size!=meta['bytes']:raise ValueError(p)
   with gzip.open(p,'rt',encoding='utf8') as stream:
    if sum(1 for row in stream if json.loads(row)['session'])!=meta['rows']:raise ValueError(p)
  size+=meta['bytes'];rows+=meta['rows'];opened.update(meta['markets']);done.update(meta['resolved'])
 print(dict(rows=rows,bytes=size,unsealed=unsigned,pending=len(opened-done)))
 return opened-done,unsigned
class State:
 def __init__(self,m):
  self.market=m;self.cursor={};self.book_ms={}
 def accept(self,x,ms):
  typ=x.get('event_type','unknown');stamp=x.get('timestamp')
  stale=stamp is None or ms-int(stamp)>2000 or ms-int(stamp)<-500
  ids=set(self.market['tokens']);foreign=x.get('market',self.market['condition'])!=self.market['condition']
  gap=foreign and typ in ('price_change','book')
  items=[x] if typ=='book' else x.get('price_changes',[]) if typ=='price_change' else []
  flags=[]
  for v in items:
   tok=v.get('asset_id');epoch=v.get('epoch');seq=int(v['seq']) if epoch and v.get('seq') is not None else None
   old,num=self.cursor.get(tok,(None,None))
   if tok not in ids:gap=True;status='unknown_token'
   elif typ=='book':
    if 'asks' not in v or 'bids' not in v:gap=True;status='bad_snapshot'
    elif epoch==old and num is not None and seq is not None and seq<num:status='old_snapshot'
    else:status='snapshot'
   elif tok not in self.cursor:status='await_snapshot'
   elif num is not None and (epoch!=old or seq is None or seq>num+1):gap=True;status='gap'
   elif num is not None and seq<=num:status='duplicate'
   else:status='update'
   if status in ('snapshot','update'):
    self.cursor[tok]=(epoch,seq)
    if not stale:self.book_ms[tok]=ms
    else:self.book_ms.pop(tok,None)
   flags.append([tok,epoch,seq,status])
  if gap:self.cursor.clear();self.book_ms.clear()
  aged=any(ms-self.book_ms.get(i,0)>2000 for i in ids)
  synced=set(self.cursor)==ids
  return dict(type=typ,source_ms=stamp,entries=flags,gap=gap,stale=stale,book_aged=aged,synced=synced,
              foreign=foreign,usable=synced and not (foreign or gap or stale or aged) and self.market['t']*1000<=ms<self.market['end']*1000)
def run(root,seconds,exercise=False,previous=False):
 pending,_=verify(root,False);store=Store(root);stop=time.monotonic()+seconds;halt=False
 def interrupt(*args):
  nonlocal halt
  halt=True
 for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,interrupt)
 if previous:pending.add(int(time.time())//300*300-600)
 retry=1;again=0;seen=collections.OrderedDict();counts=collections.Counter()
 try:
  store.write('start',prior=sorted(pending),exercise=exercise)
  while not halt and time.monotonic()<stop:
   ws=None;cid=uuid.uuid4().hex
   try:
    now=int(time.time());t=now//300*300
    if time.monotonic()>=again:
     for old in sorted(pending)[:4]:
      if halt or time.monotonic()>=stop:break
      if old>=t:continue
      try:
       a=Polymarket.lookup(old)
       if a['payout']:
        store.write('resolution',**a);pending.remove(old)
       else:store.write('unresolved',t=old)
      except Exception as e:store.write('lookup_error',t=old,error=type(e).__name__)
      time.sleep(.25)
     again=time.monotonic()+20
    if halt or time.monotonic()>=stop:break
    m=Polymarket.lookup(t);store.write('market',connection=cid,**m);pending.add(t)
    if m['closed']:raise ValueError('closed')
    ws=Polymarket.connect(m['tokens']);state=State(m)
    store.write('connected',connection=cid,t=t);last=ping=time.monotonic();synced=False
    while not halt and time.monotonic()<stop and int(time.time())<t+300:
     if time.monotonic()-ping>9:ws.send('PING');ping=time.monotonic()
     try:raw=ws.recv()
     except websocket.WebSocketTimeoutException:
      store.write('silence',connection=cid,t=t)
      if time.monotonic()-last>5:raise TimeoutError()
      continue
     ns=time.time_ns();mono=time.monotonic_ns()
     if not raw:raise ConnectionError()
     if raw=='PONG':continue
     last=time.monotonic()
     h=hashlib.sha256(raw.encode()).hexdigest();dup=h in seen
     seen[h]=None
     if len(seen)>10000:seen.popitem(last=False)
     try:
      a=json.loads(raw);flags=[state.accept(x,ns//1000000) for x in (a if isinstance(a,list) else [a])]
     except Exception:
      store.write('malformed',ns,mono,t=t,connection=cid,raw=raw);raise
     store.write('frame',ns,mono,t=t,connection=cid,sha256=h,duplicate=dup,raw=raw,flags=flags)
     for flag in flags:
      counts[flag['type']]+=1
      for k in ['gap','stale','usable','book_aged','foreign']:counts[k]+=int(flag[k])
     if dup:counts['duplicate_frame']+=1
     if any(x['gap'] for x in flags):raise ValueError('gap')
     if flags and flags[-1]['synced'] and not flags[-1]['book_aged'] and not synced:
      store.write('restored',connection=cid,t=t);synced=True;retry=1
      if exercise:
       exercise=False;store.write('test_disconnect',connection=cid);break
    if time.time()>=t+300:again=0
   except Exception as e:
    store.write('disconnect',connection=cid,error=type(e).__name__)
    time.sleep(min(retry,max(0,stop-time.monotonic())));retry=min(30,retry*2)
   finally:
    if ws:
     try:ws.close(timeout=1)
     except Exception as e:store.write('close_error',error=type(e).__name__)
    store.write('boundary',connection=cid)
 finally:
  store.write('stop',counts=dict(counts),pending=sorted(pending));store.seal()
  print(dict(events=counts,log=store.c,bytes=store.bytes))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--seconds',type=int,default=15);p.add_argument('--verify',action='store_true');p.add_argument('--exercise',action='store_true');p.add_argument('--previous',action='store_true')
 args=p.parse_args()
 if args.verify:
  if verify(args.root)[1]:sys.exit(2)
 elif 1<=args.seconds<=3600:run(args.root,args.seconds,args.exercise,args.previous)
 else:p.error('seconds must be 1..3600')
