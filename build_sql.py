from generate import COUNTS,NUMERIC,ROOT,fields

def schema(azure):
    out=['SET XACT_ABORT ON;','BEGIN TRANSACTION;'] if azure else ['PRAGMA foreign_keys=ON;']
    for table in COUNTS:
        name='dbo.'+table if azure else table
        if azure: out.append(f"IF OBJECT_ID(N'{name}',N'U') IS NULL")
        columns=[]
        for col in fields(table):
            typ='INTEGER' if not azure else 'BIGINT'
            if col=='event_date': typ='DATE' if azure else 'TEXT'
            if col=='category': typ='NVARCHAR(80)' if azure else 'TEXT'
            extra=' PRIMARY KEY CHECK (id > 0)' if col=='id' else ''
            if col in NUMERIC.values(): extra=f' CHECK ({col} >= 0)'
            if col in ('department_id','member_id'):
                parent='departments' if col=='department_id' else 'members'
                extra=' REFERENCES '+('dbo.' if azure else '')+parent+'(id)'
            columns.append(f'    {col} {typ} NOT NULL{extra}')
        out.append('CREATE TABLE '+('' if azure else 'IF NOT EXISTS ')+name+' (\n'+',\n'.join(columns)+'\n);')
    if azure: out+=['COMMIT TRANSACTION;','GO']
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    for azure,file in [(False,'schema.sql'),(True,'azure.sql')]:
        (ROOT/'sql'/file).write_text(schema(azure),encoding='utf-8')
