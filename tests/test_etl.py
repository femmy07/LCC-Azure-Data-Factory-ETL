import csv, json, shutil, sqlite3, tempfile, unittest
from contextlib import closing
from pathlib import Path
from etl import load
from generate import ROOT, COUNTS, fields
from build_adf import resources
from build_sql import schema

class Lab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.work=Path(cls.temp.name)
        cls.folder,cls.result=load(ROOT/'data/raw',cls.work)
        cls.t=cls.result['totals']

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_counts(self):
        self.assertEqual({r['dataset']:r['read'] for r in self.result['tables']},COUNTS)
        self.assertEqual(self.t['read'],100870)

    def test_balance(self):
        self.assertEqual(self.t['accepted'],100760)
        for r in self.result['tables']:
            self.assertEqual(r['read'],r['rejected']+r['accepted'])
            self.assertEqual(r['accepted'],r['inserted']+r['updated']+r['unchanged'])

    def test_rejects(self):
        self.assertEqual(self.result['reasons'],{'duplicate':50,'unknown member':30,'invalid number':20,'invalid date':10})
        with (self.folder/'quarantine.csv').open() as fh:
            self.assertEqual(len(list(csv.DictReader(fh))),110)

    def test_categories(self):
        self.assertEqual(self.t['normalised'],200)
        with (self.folder/'curated/digital.csv').open() as fh:
            self.assertEqual({r['category'] for r in csv.DictReader(fh)},{'Facebook','Website','YouTube'})

    def test_integrity(self):
        with closing(sqlite3.connect(self.work/'warehouse.db')) as db:
            self.assertEqual(db.execute('pragma foreign_key_check').fetchall(),[])
            self.assertEqual(db.execute('pragma integrity_check').fetchone()[0],'ok')

    def test_annual(self):
        with (self.folder/'annual.csv').open() as f: annual=list(csv.reader(f))[1:]
        self.assertEqual([r[0] for r in annual],list(map(str,range(2022,2027))))
        self.assertEqual(sum(int(r[1]) for r in annual),49920)
        with (self.folder/'curated/finance.csv').open() as f:
            income=sum(int(r['amount_pence']) for r in csv.DictReader(f) if r['category'] in ('Offering','Donation'))
        self.assertEqual(sum(int(r[5]) for r in annual),income)

    def test_replay(self):
        dest,result=load(ROOT/'data/raw',self.work)
        self.assertEqual(result['totals']['unchanged'],100760)
        self.assertEqual(result['totals']['inserted']+result['totals']['updated'],0)
        self.assertEqual((dest/'annual.csv').read_bytes(),(self.folder/'annual.csv').read_bytes())

    def test_delta_and_rollback(self):
        base=self.work/'delta'
        src=base/'input'
        src.mkdir(parents=True)
        for table in COUNTS:
            (src/(table+'.csv')).write_text(','.join(fields(table))+'\n')
        def put(table,row):
            (src/(table+'.csv')).write_text(','.join(fields(table))+'\n'+row+'\n')
        put('departments','1,2022-01-01,Finance')
        put('members','1,2023-01-01,North,1')
        put('attendance','1,2023-04-02,Sunday service,1,1')
        load(src,base)
        put('members','1,2023-01-01,South,1\n2,2023-02-01,East,1')
        folder,info=load(src,base)
        self.assertEqual((info['totals']['updated'],info['totals']['inserted']),(1,1))
        self.assertEqual(len((folder/'changes/members.csv').read_text().splitlines()),3)
        put('departments','1,2022-01-01,Operations')
        put('members','1,2025-03-01,South,1')
        with self.assertRaisesRegex(ValueError,'Join date'):load(src,base)
        with closing(sqlite3.connect(base/'warehouse.db')) as db:
            self.assertEqual(db.execute('SELECT category FROM departments').fetchone()[0],'Finance')

    def test_template(self):
        doc=json.loads((ROOT/'adf/template.json').read_text())
        self.assertEqual(doc['resources'],resources())
        tasks=doc['resources'][-1]['properties']['activities']
        self.assertEqual([a['name'] for a in tasks],['Load_'+t for t in COUNTS])
        for t,a in zip(COUNTS,tasks):
            self.assertEqual([v['sink']['name'] for v in a['typeProperties']['translator']['mappings']],fields(t))
            self.assertEqual(a['typeProperties']['sink']['upsertSettings']['keys'],['id'])

    def test_schema(self):
        for azure,name in [(False,'schema.sql'),(True,'azure.sql')]:
            self.assertEqual((ROOT/'sql'/name).read_text(),schema(azure))

    def test_dashboard(self):
        self.assertTrue((self.folder/'SUCCESS').exists())
        self.assertIn('"accepted": 100760',(self.folder/'Dashboard.html').read_text(encoding='utf-8'))
