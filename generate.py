"""Reproducible fictional fixtures. No imports from any organisation."""
from pathlib import Path
from datetime import date, timedelta
import csv, random

ROOT = Path(__file__).resolve().parent
COUNTS = dict(departments=20, members=2000, attendance=50000, finance=20000,
              visitors=5000, workers=350, digital=15000, registrations=8000, assets=500)
LABELS = ['Administration','Finance','Multimedia','Digital Communications','Hospitality',
          'Welcome','Facilities','Outreach','Music','Training','Community','IT','Logistics',
          'Transport','Creative Arts','Events','Publishing','Support','Projects','Operations']
TYPES = dict(departments=LABELS, members=['North','South','East','West','Central'],
 attendance=['Sunday service','Midweek','Prayer','Conference'],
 finance=['Offering','Donation','Programme cost','Operating cost'],
 visitors=['Walk-in','Referral','Website','Outreach'], workers=['Regular','Reserve'],
 digital=['YouTube','Facebook','Website'], registrations=['Conference','Workshop','Retreat'],
 assets=['Audio','Video','Network','Computer','Furniture'])
PERSON={'attendance','workers','registrations'}
NUMERIC=dict(finance='amount_pence', digital='views', assets='cost_pence')

def fields(table):
    return ['id','event_date','category'] + ([] if table=='departments' else ['department_id']) + (
        ['member_id'] if table in PERSON else []) + ([NUMERIC[table]] if table in NUMERIC else [])

def generate(folder):
    folder.mkdir(exist_ok=True, parents=True)
    rng=random.Random(7026)
    start=date(2022,1,1)
    joined={}
    for table,count in COUNTS.items():
        with (folder/(table+'.csv')).open('w',encoding='utf-8',newline='') as fh:
            writer=csv.writer(fh,lineterminator='\n')
            writer.writerow(fields(table))
            for i in range(1,count+1):
                dept=rng.randint(1,20)
                member=i if table=='workers' else rng.randint(1,2000)
                earliest=joined[member] if table in PERSON else 0
                day=rng.randint(earliest,1825)
                label=rng.choice(TYPES[table])
                if table=='departments':
                    day,label=0,LABELS[i-1]
                if table=='members':
                    day=0 if i<=500 else rng.randint(1,1825)
                    joined[i]=day
                if table=='attendance' and label=='Sunday service':
                    day+=(6-(start+timedelta(days=day)).weekday())%7
                    if day>1825:
                        day,label=1825,'Midweek'
                row=[str(i),(start+timedelta(days=day)).isoformat(),label]
                if table!='departments': row.append(str(dept))
                if table in PERSON: row.append(str(member))
                if table in NUMERIC:
                    upper={'digital':160,'finance':12000,'assets':250000}[table]
                    row.append(str(rng.randint(1,upper)))
                if table=='attendance':
                    if 101<=i<=150: row=previous.copy()
                    if 201<=i<=230: row[-1]='999999'
                if table=='finance' and i<=20: row[-1]='-1'
                if table=='visitors' and i<=10: row[1]='2025-02-30'
                if table=='digital' and i<=200: row[2]=' '+label.lower()+' '
                if i==100: previous=row.copy()
                writer.writerow(row)
if __name__=='__main__':
    generate(ROOT/'data'/'raw')
