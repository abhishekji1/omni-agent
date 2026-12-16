"""Local durable experiment ledger. No network calls or scheduler."""
import argparse, csv, json, sqlite3, datetime
from pathlib import Path

def main():
 p=argparse.ArgumentParser(); p.add_argument('--db',default='.omni/state.sqlite'); sub=p.add_subparsers(dest='cmd',required=True)
 for name in ('record','event'):
  a=sub.add_parser(name); a.add_argument('json_file')
 sub.add_parser('list'); a=sub.add_parser('export'); a.add_argument('path'); a=sub.add_parser('backup'); a.add_argument('path')
 a=sub.add_parser('rank'); a.add_argument('component'); a.add_argument('protocol'); a.add_argument('metric'); a.add_argument('--direction',choices=['min','max'],required=True)
 args=p.parse_args(); path=Path(args.db); path.parent.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(path) as db:
  db.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, payload TEXT NOT NULL)'); db.execute('CREATE TABLE IF NOT EXISTS events (time TEXT, payload TEXT)')
  if args.cmd in ('record','event'):
   d=json.loads(Path(args.json_file).read_text()); assert isinstance(d,dict)
   if args.cmd=='record':
    for k in ('id','component','protocol','status'): assert isinstance(d[k],str) and d[k]
    prev=db.execute('SELECT payload FROM runs WHERE id=?',(d['id'],)).fetchone()
    if prev:
     old=json.loads(prev[0]); assert all(old[k]==d[k] for k in ('component','protocol')); old.update(d); d=old
    db.execute('INSERT OR REPLACE INTO runs VALUES (?,?)',(d['id'],json.dumps(d,allow_nan=False)))
   db.execute('INSERT INTO events VALUES (?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),json.dumps(d,allow_nan=False)))
  elif args.cmd=='backup':
   with sqlite3.connect(args.path) as dest: db.backup(dest)
  else:
   rows=[json.loads(r[0]) for r in db.execute('SELECT payload FROM runs ORDER BY id')]
   if args.cmd=='rank':
    import math
    rows=[r for r in rows if r['component']==args.component and r['protocol']==args.protocol and r['status']=='evaluated' and r.get('eligible') is True and isinstance(r.get('validation',{}).get(args.metric),(int,float)) and not isinstance(r['validation'][args.metric],bool) and math.isfinite(r['validation'][args.metric])]; rows.sort(key=lambda r:r['validation'][args.metric],reverse=args.direction=='max')
   if args.cmd=='export':
    with open(args.path,'w',newline='',encoding='utf-8') as f:
     keys=sorted({k for r in rows for k in r}); w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in r.items()} for r in rows)
   else: print(json.dumps(rows,indent=2))
if __name__=='__main__': main()
