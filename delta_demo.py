"""Demonstrate insert, correction and replay in a disposable warehouse."""
from tempfile import TemporaryDirectory
from pathlib import Path
from etl import load, export
from generate import ROOT, COUNTS, fields

def run():
    with TemporaryDirectory() as temp:
        target=Path(temp)
        load(ROOT/'data/raw',target)
        source=target/'delta'
        source.mkdir()
        for table in COUNTS:
            export(source/(table+'.csv'),fields(table),[])
        export(source/'digital.csv',fields('digital'),[
          (1,'2026-12-01','Website',1,250),
          (15001,'2026-12-02','Facebook',2,100)])
        for step in ('Apply','Replay'):
            _,result=load(source,target)
            t=result['totals']
            print(step,{k:t[k] for k in ('inserted','updated','unchanged','stored')})
            expected=(1,1,0) if step=='Apply' else (0,0,2)
            if (t['inserted'],t['updated'],t['unchanged'])!=expected:
                raise RuntimeError('Incremental loading check failed')
if __name__=='__main__':
    run()
