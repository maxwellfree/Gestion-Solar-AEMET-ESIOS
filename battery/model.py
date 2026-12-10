from math import isfinite
from .thermal import thermal


def limits(b, life_weight):
    q=float(b['capacity_ah']); v=float(b['voltage_nominal']); lo=float(b['soc_min']); hi=float(b['soc_max']); s=float(b['soc_current']); t=float(b['temperature_c'])
    ec=float(b.get('efficiency_charge',.95)); ed=float(b.get('efficiency_discharge',.95))
    c=float(b['max_charge_a']); d=float(b['max_discharge_a']); reserve=float(b.get('terminal_soc_min',lo))
    if not all(isfinite(x) for x in (q,v,lo,hi,s,t,ec,ed,c,d,reserve)) or not (q>0 and v>0 and 0<=lo<hi<=1 and 0<=s<=1 and 0<ec<=1 and 0<ed<=1 and c>=0 and d>=0 and lo<=reserve<=hi):
        raise ValueError('Invalid battery parameters')
    gc,gd=thermal(t)
    target=hi-life_weight*max(0,hi-lo-.4)
    return q*v/1000, v, lo, target, s, ec, ed, gc*(c-life_weight*max(0,c-10)), gd*(d-life_weight*max(0,d-10)), reserve
