"""Local snapshot/delta importer for the LCC independent case study."""
import argparse, csv, json, sqlite3, uuid
from pathlib import Path
from contextlib import closing
from datetime import date, datetime, timezone
from generate import ROOT, COUNTS, TYPES, PERSON, NUMERIC, fields
from dashboard import render

def number(raw,minimum=1):
    if not raw.isascii() or not raw.isdecimal() or len(raw)>18 or int(raw)<minimum:
        raise ValueError('invalid number')
    return int(raw)

def clean(table,raw,departments,members):
    row=[v.strip() for v in raw]
    row[0]=number(row[0])
    try:
        day=date.fromisoformat(row[1])
        if day.isoformat()!=row[1] or not 2022<=day.year<=2026: raise ValueError
    except ValueError: raise ValueError('invalid date') from None
    canonical=next((s for s in TYPES[table] if s.casefold()==row[2].casefold()),None)
    if not canonical: raise ValueError('invalid category')
    row[2]=canonical
    if table!='departments':
        row[3]=number(row[3])
        if row[3] not in departments: raise ValueError('unknown department')
    if table in PERSON:
        row[4]=number(row[4])
        if row[4] not in members: raise ValueError('unknown member')
        if row[1]<members[row[4]]: raise ValueError('before join date')
    if table in NUMERIC: row[-1]=number(row[-1],0)
    return tuple(row)

def export(path,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def load(source,work):
    source,work=Path(source),Path(work)
    work.mkdir(parents=True,exist_ok=True)
    batch=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
    folder=work/batch
    folder.mkdir()
    for sub in ['curated','changes']: (folder/sub).mkdir()
    audit=[]; rejects=[]; reasons={}; departments=set(); members={}
    try:
        with closing(sqlite3.connect(work/'warehouse.db')) as db:
            db.executescript((ROOT/'sql/schema.sql').read_text(encoding='utf-8'))
            db.execute('BEGIN IMMEDIATE')
            for table in COUNTS:
                header=fields(table)
                old={r[0]:r for r in db.execute(f'SELECT * FROM {table}')}
                seen={}; changes=[]; inserted=updated=fixed=read=bad=0
                with (source/(table+'.csv')).open(encoding='utf-8-sig',newline='') as infile:
                    reader=csv.reader(infile,strict=True)
                    if next(reader,None)!=header: raise ValueError('Header mismatch in '+table)
                    for line,raw in enumerate(reader,2):
                        read+=1
                        try:
                            if len(raw)!=len(header): raise ValueError('wrong column count')
                            row=clean(table,raw,departments,members)
                            key=row[0]
                            if key in seen:
                                if row!=seen[key]: raise ValueError('conflicting key')
                                raise ValueError('duplicate')
                        except ValueError as err:
                            reason=str(err)
                            bad+=1
                            reasons[reason]=reasons.get(reason,0)+1
                            rejects.append((table,line,reason,json.dumps(raw,ensure_ascii=True)))
                            continue
                        seen[key]=row
                        if list(map(str,row))!=raw: fixed+=1
                        if old.get(key)!=row:
                            changes.append(row)
                            if key in old: updated+=1
                            else: inserted+=1
                setters=','.join(f'{c}=excluded.{c}' for c in header[1:])
                sql=f"INSERT INTO {table} VALUES ({','.join('?' for _ in header)}) ON CONFLICT(id) DO UPDATE SET {setters}"
                db.executemany(sql,changes)
                if table=='departments': departments={r[0] for r in db.execute('SELECT id FROM departments')}
                if table=='members': members=dict(db.execute('SELECT id,event_date FROM members'))
                if table in PERSON and db.execute(f'SELECT 1 FROM {table} x JOIN members m ON m.id=x.member_id WHERE x.event_date<m.event_date LIMIT 1').fetchone():
                    raise ValueError('Join date conflicts with existing '+table)
                export(folder/'changes'/(table+'.csv'),header,changes)
                export(folder/'curated'/(table+'.csv'),header,db.execute(f'SELECT * FROM {table} ORDER BY id'))
                audit.append(dict(dataset=table,read=read,normalised=fixed,rejected=bad,accepted=len(seen),
                                  inserted=inserted,updated=updated,unchanged=len(seen)-len(changes),
                                  stored=len(old)+inserted))
            if db.execute('PRAGMA foreign_key_check').fetchone(): raise ValueError('Foreign key failure')
            totals={k:sum(r[k] for r in audit) for k in audit[0] if k!='dataset'}
            export(folder/'audit.csv',list(audit[0]),[r.values() for r in audit])
            export(folder/'quarantine.csv',['dataset','record','reason','source_json'],rejects)
            annual=list(db.execute((ROOT/'sql/annual.sql').read_text(encoding='utf-8')))
            export(folder/'annual.csv',['year','attendance_visits','visitor_records','registrations','views','income_pence','cost_pence'],annual)
            result=dict(batch=batch,totals=totals,reasons=reasons,tables=audit)
            (folder/'run.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
            render(folder,result,annual)
            db.commit()
    except Exception:
        (folder/'FAILED.txt').write_text('Incomplete run. Do not publish these files.',encoding='utf-8')
        raise
    (folder/'SUCCESS').write_text(batch,encoding='utf-8')
    return folder,result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,default=ROOT/'data/raw')
    parser.add_argument('--work',type=Path,default=ROOT/'output')
    options=parser.parse_args()
    directory,stats=load(options.source,options.work)
    print(json.dumps(stats['totals']))
    print(directory/'Dashboard.html')
