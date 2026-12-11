"""Offline synthetic acceptance checks; no credentials or network needed."""
import json, math, time, tempfile, unittest
from datetime import date, datetime
from pathlib import Path
from battery import optimize_battery
from cache import consultar_diario


def main():
    start=time.monotonic()
    suite=unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent/'tests'))
    if not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful(): return 1
    with tempfile.TemporaryDirectory() as root:
        day=date.today(); rows=[{'fecha':day,'datetime':datetime.combine(day,datetime.min.time())}]
        def fail(): raise RuntimeError('simulated outage')
        assert consultar_diario('test','x',day,lambda:rows,directorio=root)==(rows,'red')
        assert consultar_diario('test','x',day,fail,offline=True,directorio=root)==(rows,'caché')
        assert consultar_diario('test','x',day,fail,actualizar=True,directorio=root)[0]==rows
    print('Cache: OK (simulated)')
    data=json.loads((Path(__file__).resolve().parent/'examples/battery_day.json').read_text())
    count=0
    def check(mode,t=20):
        nonlocal count
        args=dict(data); b=dict(args['battery'],temperature_c=t); args.update(battery=b,preferences=mode)
        r=optimize_battery(**args); q=b['capacity_ah']; v=b['voltage_nominal']; dt=r['time_step_minutes']/60
        s=b['soc_current']
        for row in r['schedule']:
            c=row['charge_a']; d=row['discharge_a']; assert abs(row['soc_start']-s)<1e-8
            assert abs(row['soc_end']-s-(c-d)*dt/q)<1e-8
            assert 0<=c<=r['charge_limit_a']+1e-8 and 0<=d<=r['discharge_limit_a']+1e-8 and c*d<1e-8
            assert abs(row['pv_kw']+row['grid_import_kw']+d*v/1000*b.get('efficiency_discharge',.95)-row['demand_kw']-row['export_kw']-c*v/1000/b.get('efficiency_charge',.95))<1e-6
            s=row['soc_end']; assert b['soc_min']-1e-8<=s<=r['soc_target']+1e-8
        assert s>=b['terminal_soc_min']-1e-8
        json.dumps(r,allow_nan=False); count+=1
    for a in range(0,101,10):
        for e in range(0,101-a,10): check([a,e,100-a-e])
    print('Triangle: 66/66')
    for t in (-10,0,5,10,15,20,25,30,35,40,45,50):
        for mode in ('autoconsumo','economia','conservacion'): check(mode,t)
    print('Temperature: 36/36; physical balances: {}/{}; {:.2f}s'.format(count,count,time.monotonic()-start))
    return 0

if __name__=='__main__': raise SystemExit(main())
