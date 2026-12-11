"""Ideal astronomical reference, port of the Android V1 policy."""
from math import floor, isfinite
from .astronomy import solar_day
from .thermal import thermal


def conservation_reference(day_of_year, latitude, longitude, utc_offset_hours, capacity_ah, voltage, soc_min, soc_initial, temperature, days_in_year=365):
    if not all(isfinite(x) for x in (capacity_ah,voltage,soc_min,soc_initial,temperature)) or not (capacity_ah>0 and voltage>0 and 0<=soc_min<=.6 and 0<=soc_initial<=1):
        raise ValueError('Invalid reference inputs')
    sun=solar_day(day_of_year,latitude,longitude,utc_offset_hours,days_in_year)
    gc,gd=thermal(temperature); target=soc_min+.4
    c=floor(min(10*gc,capacity_ah*max(0,target-soc_initial)/sun['day'])) if sun['day']>0 else 0
    peak=soc_initial+c*sun['day']/capacity_ah
    d=floor(min(10*gd,capacity_ah*max(0,peak-soc_min)/sun['night'])) if sun['night']>0 else 0
    return dict(sun,charge_a=c,discharge_a=d,soc_target=target,soc_peak=peak,soc_final=peak-d*sun['night']/capacity_ah,ideal=True)
