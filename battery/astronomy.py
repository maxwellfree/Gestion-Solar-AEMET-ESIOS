from math import pi, sin, cos, tan, acos, isfinite


def solar_day(day_of_year, latitude, longitude=0, utc_offset_hours=0, days_in_year=365):
    if days_in_year not in (365,366) or not 1 <= day_of_year <= days_in_year or not all(isfinite(x) for x in (latitude,longitude,utc_offset_hours)) or abs(latitude)>90 or abs(longitude)>180:
        raise ValueError('Invalid solar coordinates/date')
    a=2*pi*(day_of_year-1)/days_in_year
    dec=.006918-.399912*cos(a)+.070257*sin(a)-.006758*cos(2*a)+.000907*sin(2*a)-.002697*cos(3*a)+.00148*sin(3*a)
    eq=229.18*(.000075+.001868*cos(a)-.032077*sin(a)-.014615*cos(2*a)-.040849*sin(2*a))
    h=24/pi*acos(max(-1,min(1,-tan(latitude*pi/180)*tan(dec))))
    noon=12-longitude/15-eq/60+utc_offset_hours
    return dict(day=h,night=24-h,rise=noon-h/2,set=noon+h/2)
