import unittest
from datetime import datetime
from battery.autonomous import autonomous
from battery import optimize_battery
from itertools import product

B=dict(capacity_ah=200,voltage_nominal=50,soc_min=.35,soc_max=.85,soc_current=.55,temperature_c=20,max_charge_a=50,max_discharge_a=50)
class AdditionalTests(unittest.TestCase):
    def test_day_night(self):
        for h in (0,12):
            r=autonomous(B,datetime(2026,12,9,h),37.2,-3.6,1)
            self.assertEqual(r['daylight'],h==12)
            self.assertEqual(r['discharge_a' if h==12 else 'charge_a'],0)
    def test_hot(self):
        self.assertEqual(autonomous(dict(B,temperature_c=40),datetime(2026,12,9,12),37.2,-3.6,1)['charge_a'],0)
    def test_economy_exhaustive(self):
        b=dict(B,soc_min=.35,soc_max=.55,soc_current=.55,max_discharge_a=20,efficiency_discharge=1)
        prices=[.1,.6,.4]; r=optimize_battery(b,'economia',[0]*3,[1]*3,prices,soc_step=.1)
        # Independent enumeration of 0 or 1 kWh discharge per interval.
        expected=min(sum((1-x)*p for x,p in zip(xs,prices)) for xs in product((0,1),repeat=3) if sum(xs)<=2)
        self.assertAlmostEqual(r['cost_eur'],expected)
    def test_convergence_example(self):
        b=dict(B,efficiency_discharge=1)
        costs=[optimize_battery(b,'economia',[0]*3,[1]*3,[.1,.6,.4],soc_step=s)['cost_eur'] for s in (.02,.01,.005,.0025)]
        self.assertLessEqual(costs[-1],costs[0]+1e-8)
        self.assertAlmostEqual(costs[-1],costs[-2],places=7)
