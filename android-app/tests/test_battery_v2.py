import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import android_adapter as adapter
from battery import optimize_battery

CFG={'location':{'municipality':'Maracena','region':'Granada','latitude':37.2,'longitude':-3.6},'battery':{'model':'SE-G5.1 Pro-B','units':2,'capacity_kwh_unit':5.12,'max_soc':.85,'efficiency':.9},'inverter':{'model':'SUN-6K-SG05LP1-EU-AM2-P'}}
class V2(unittest.TestCase):
 def test_real_demo_and_modes(self):
  r=adapter.run_plan(config=CFG,soc=.55,demo=True)
  self.assertEqual(r['status'],'ok',r.get('error'))
  self.assertTrue(r['demo']); rows=r['energy']['balance']; self.assertEqual(len(rows),24)
  for w in ([1,0,0],[0,1,0],[0,0,1],[1,1,1],[20,10,70]):
   p=dict(config=CFG,soc=.55,minimum=.35,temperature=20,mode='predictivo',weights=w,now='2026-12-10T10:37:00+01:00',balance=rows)
   result=adapter.run_battery(p);self.assertEqual(result['schedule'][0]['hora'],'11:00');self.assertEqual(len(result['schedule']),13)
   self.assertTrue(result['advisory_only'])
 def test_autonomous(self):
  r=adapter.run_battery(dict(config=CFG,soc=.55,minimum=.35,temperature=20,mode='autonomo',now='2026-12-10T12:00:00+01:00'))
  self.assertEqual(r['charge_a'],6);self.assertEqual(r['discharge_a'],0)
 def test_static_contract(self):
  rows=adapter.run_plan(config=CFG,soc=.55,demo=True)['energy']['balance']
  p=dict(config=CFG,soc=.55,minimum=.35,temperature=20,mode='conservacion',strategy='estatico',weights=[0,0,1],now='2026-12-10T12:01:00+01:00',balance=rows)
  r=adapter.run_battery(p);self.assertEqual(r['mode'],'estatico');self.assertEqual(r['schedule'][0]['hora'],'13:00');self.assertEqual(len(r['annual_reference']),12);self.assertEqual(len(r['objective_map']),121)
  for v in [r,r['baseline'],*r['comparisons'].values()]:
   self.assertEqual(len(v['schedule']),11);self.assertEqual(v['schedule'][0]['hora'],'13:00')
   for f in v['schedule']:
    self.assertLessEqual(f['charge_a'],v['charge_limit_a']+1e-8);self.assertLessEqual(f['discharge_a'],v['discharge_limit_a']+1e-8)
  import json
  json.dumps(r,allow_nan=False)
  fixture=Path(__file__).parent/'fixtures'/'battery-v21.json';fixture.parent.mkdir(exist_ok=True);fixture.write_text(json.dumps(r))
