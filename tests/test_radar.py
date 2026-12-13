import unittest,sys,pathlib,tempfile,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'backend'))
import radar as r
class TestRadar(unittest.TestCase):
 def setUp(self): self.c=r.connect(':memory:'); self.idx={}
 def tearDown(self): self.c.close()
 def event(self,**kw): return dict(source='Fixture',external_id='test-1',title='Test event',city='Barcelona',region='Catalunya',country='ES',category='Art',start='2027-04-15',end='2027-04-15',status='Confirmed',verified='2026-12-13',url='https://example.com',**kw)
 def read(self): return [json.loads(x[0]) for x in self.c.execute('SELECT payload FROM events')]
 def test_no_duplicates(self):
  e=self.event();r.upsert(self.c,e,self.idx);r.upsert(self.c,e,self.idx);self.assertEqual(len(self.read()),1);self.assertEqual(self.c.execute('SELECT count(*) FROM changes').fetchone()[0],1)
 def test_date_changed(self):
  e=self.event();r.upsert(self.c,e,self.idx);r.upsert(self.c,dict(e,start='2027-04-16',end='2027-04-16'),self.idx);self.assertEqual(self.read()[0]['status'],'Date changed');self.assertEqual(len(self.read()),1)
 def test_cancelled(self):
  e=self.event();r.upsert(self.c,e,self.idx);r.upsert(self.c,dict(e,status='Cancelled'),self.idx);self.assertEqual(self.read()[0]['status'],'Cancelled')
 def test_dedup_across_sources(self):
  e=self.event();r.upsert(self.c,e,self.idx);r.upsert(self.c,dict(e,source='Other',external_id='x'),self.idx);self.assertEqual(len(self.read()),1);self.assertEqual(len(self.read()[0]['sources']),2)
 def test_date_window(self):
  r.upsert(self.c,dict(self.event(),start='2027-08-01',end='2027-08-01'),self.idx);self.assertEqual(self.read(),[])
 def test_expected_transition(self):
  e=self.event();r.upsert(self.c,dict(e,start=None,end=None,status='Expected',source='Editorial seed'),self.idx);r.upsert(self.c,e,self.idx);self.assertEqual(len(self.read()),1);self.assertEqual(self.read()[0]['status'],'Confirmed')
 def test_ticketmaster(self):
  row={'id':'A','name':'Example','dates':{'start':{'localDate':'2027-04-10'},'status':{'code':'onsale'}},'_embedded':{'venues':[{'city':{'name':'Madrid'},'location':{'latitude':'40.4','longitude':'-3.7'}}]},'priceRanges':[{'currency':'EUR','min':0}]};e=r.ticketmaster_row(row,'ES');self.assertEqual(e['price'],0);self.assertTrue(e['free']);self.assertEqual(e['lat'],40.4)
 def test_madrid(self):
  e=r.madrid_row({'id':'A','title':'Example','dtstart':'2027-03-04 10:00:00','free':1,'location':{'latitude':40.4,'longitude':-3.7}});self.assertEqual(e['start'],'2027-03-04');self.assertTrue(e['free'])
 def test_cat(self):
  e=r.cat_row({'codi':'A','denominaci':'Example','data_inici':'2027-03-04','municipi':'Girona'});self.assertEqual(e['city'],'Girona')
 def test_schema_failure(self):
  with self.assertRaises(ValueError):r.validated([{'foo':'bar'}],r.cat_row)
 def test_export(self):
  r.upsert(self.c,self.event(),self.idx)
  with tempfile.TemporaryDirectory() as d:
   data=r.export(self.c,pathlib.Path(d)/'data.json');self.assertIsNone(data['last_success']);self.assertEqual(len(data['events']),1)
if __name__=='__main__':unittest.main()
