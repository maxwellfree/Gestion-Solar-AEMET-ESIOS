"""Offline current ceilings, not a forecast or inverter controller."""
from math import floor
from calendar import isleap
from .astronomy import solar_day
from .model import limits


def autonomous(b, now, latitude, longitude, offset):
    E,V,lo,hi,s,ec,ed,c,d,reserve=limits(b,1)
    q=E*1000/V
    sun=solar_day(now.timetuple().tm_yday,latitude,longitude,offset,366 if isleap(now.year) else 365)
    h=now.hour+now.minute/60+now.second/3600
    daylight=sun['day']>0 and (sun['day']>=24 or (h-sun['rise'])%24<sun['day'])
    remaining=(sun['set']-h)%24 if daylight else (sun['rise']-h)%24
    remaining=min(remaining,sun['day'] if daylight else sun['night'])
    if sun['day'] in (0,24): remaining=24-h
    charge=floor(min(c,q*max(0,hi-s)/max(remaining,1e-9))) if daylight else 0
    discharge=floor(min(d,q*max(0,s-max(lo,reserve))/max(remaining,1e-9))) if not daylight else 0
    return dict(schema_version=1,mode='autonomo',advisory_only=True,datetime=now.isoformat(),latitude=latitude,longitude=longitude,daylight=daylight,hours_remaining=remaining,solar=sun,soc_initial=s,soc_min=lo,soc_target=hi,charge_a=charge,discharge_a=discharge,temperature_c=b['temperature_c'],forecast_available=False)
