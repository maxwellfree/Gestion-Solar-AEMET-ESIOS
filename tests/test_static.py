import unittest,json
from pathlib import Path
from battery import optimize_static

class StaticTests(unittest.TestCase):
    def data(self):
        d=json.loads((Path(__file__).resolve().parents[1]/'examples/battery_static.json').read_text());d.pop('strategy');d['comparisons']=False;return d
    def test_grid_and_balances(self):
        d=self.data();r=optimize_static(**d);b=d['battery'];q=b['capacity_ah'];v=b['voltage_nominal']/1000;ec=b.get('efficiency_charge',.95);ed=b.get('efficiency_discharge',.95)
        self.assertAlmostEqual(r['objective'],min(z for _,_,z in r['objective_map'] if z is not None))
        for f in r['schedule']:
            c=f['charge_a'];a=f['discharge_a'];self.assertLessEqual(c,r['charge_limit_a']+1e-9);self.assertLessEqual(a,r['discharge_limit_a']+1e-9);self.assertAlmostEqual(c*a,0);self.assertAlmostEqual(f['soc_end']-f['soc_start'],(c-a)/q);self.assertAlmostEqual(f['pv_kw']+f['grid_import_kw']+a*v*ed,f['demand_kw']+f['export_kw']+c*v/ec);self.assertGreaterEqual(f['soc_end'],b['soc_min']-1e-9);self.assertLessEqual(f['soc_end'],1+1e-9)
        json.dumps(r,allow_nan=False)
    def test_hot(self):
        d=self.data();d['battery']['temperature_c']=45;r=optimize_static(**d);self.assertEqual((r['charge_limit_a'],r['discharge_limit_a']),(0,0))
    def test_target_not_cutoff(self):
        d=self.data();d.update(solar_forecast=[5]*12,demand_forecast=[0]*12,electricity_prices=[.2]*12,export_prices=[0]*12,preferences='autoconsumo');d['battery']['soc_current']=.85;r=optimize_static(**d);self.assertGreater(r['soc_peak'],.85);self.assertLessEqual(r['soc_peak'],1+1e-9)
    def test_no_surplus(self):
        d=self.data();d['solar_forecast']=[0]*24;r=optimize_static(**d);self.assertEqual(r['charge_limit_a'],0)
    def test_comparisons(self):
        d=self.data();d['comparisons']=True;r=optimize_static(**d);self.assertEqual(len(r['comparisons']),4);self.assertAlmostEqual(r['baseline']['soc_final'],d['battery']['soc_current']);self.assertAlmostEqual(r['adjusted_cost_eur'],r['cost_eur']-r['terminal_value_eur_kwh']*10.24*(r['soc_final']-.55))
    def test_invalid_soc(self):
        d=self.data();d['battery']['soc_current']=.2
        with self.assertRaises(ValueError):optimize_static(**d)
