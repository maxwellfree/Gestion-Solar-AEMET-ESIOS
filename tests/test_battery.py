import unittest, json
from battery import optimize_battery, conservation_reference, solar_day, thermal, optimize_from_balance
from battery.objectives import weights

B=dict(capacity_ah=200,voltage_nominal=51.2,soc_min=.35,soc_max=.95,soc_current=.65,temperature_c=20,max_charge_a=50,max_discharge_a=50)

def run(mode, pv=(0,0,3,3,0,0), load=(1,1,1,1,1,1), prices=(.1,.4,.1,.1,.2,.5), **kw):
    return optimize_battery(dict(B,**kw),mode,pv,load,prices)

class BatteryTests(unittest.TestCase):
    def test_weights(self): self.assertAlmostEqual(sum(weights([5,6,89])),1)
    def test_invalid_weights(self):
        with self.assertRaises(ValueError): weights([0,0,0])
    def test_thermal(self): self.assertEqual(thermal(40),(0,.5))
    def test_seasons(self): self.assertGreater(solar_day(172,37)['day'],solar_day(355,37)['day'])
    def test_reference(self):
        r=conservation_reference(355,37,-3,1,200,51.2,.35,.65,40)
        self.assertEqual(r['charge_a'],0); self.assertGreater(r['discharge_a'],0)
    def test_balance(self):
        for mode in ('autoconsumo','economia','conservacion','equilibrado',[5,6,89]):
            r=run(mode); json.dumps(r,allow_nan=False)
            for row in r['schedule']:
                c=row['charge_a']*51.2/1000; d=row['discharge_a']*51.2/1000
                self.assertAlmostEqual(row['pv_kw']+row['grid_import_kw']+d*.95,row['demand_kw']+row['export_kw']+c/.95)
                self.assertAlmostEqual(row['soc_end']-row['soc_start'],(c-d)/10.24)
                self.assertFalse(c>0 and d>0)
                self.assertGreaterEqual(row['soc_end'],.35-1e-8)
    def test_economy(self):
        r=run('economia',pv=(0,0),load=(2,2),prices=(.1,.5),soc_current=.5)
        self.assertGreater(r['schedule'][1]['discharge_a'],r['schedule'][0]['discharge_a'])
    def test_hot(self):
        r=run('conservacion',temperature_c=40)
        self.assertTrue(all(x['charge_a']==0 and x['discharge_a']<=5+1e-8 for x in r['schedule']))
    def test_life(self):
        r=run('conservacion'); self.assertAlmostEqual(r['soc_target'],.75)
        self.assertTrue(all(x['charge_a']<=10+1e-8 and x['discharge_a']<=10+1e-8 for x in r['schedule']))
        self.assertTrue(all(x['discharge_a']==0 for x in r['schedule'] if x['pv_kw']>0))
    def test_initial_outside(self):
        r=run('conservacion',soc_current=.9); self.assertEqual(r['schedule'][0]['soc_start'],.9)
    def test_infeasible(self):
        with self.assertRaises(ValueError): run('economia',pv=(0,),load=(1,),prices=(.1,),soc_current=.2)
    def test_reserve(self): self.assertGreaterEqual(run('economia',terminal_soc_min=.6)['soc_final'],.6-1e-8)
    def test_invalid_forecast(self):
        with self.assertRaises(ValueError): run('economia',pv=(-1,))
    def test_adapter(self):
        from config import obtener_configuracion_sistema
        cfg=obtener_configuracion_sistema(); r=optimize_from_balance([dict(hora='00:00',fv_kw=0,demanda_kw=1,precio_compra=.2,precio_venta=.05)],cfg,.6,20)
        self.assertEqual(r['schedule'][0]['hora'],'00:00')

if __name__=='__main__': unittest.main()
