"""Dimensionless stress proxy; not a lifetime or SOH prediction."""

def stress(s0,s1,current,capacity_ah,temperature,dt):
    soc=(s0+s1)/2
    return dt*(max(0,soc-.6)**2 + (abs(current)/capacity_ah)**2)*(1+max(0,temperature-25)/15) + abs(s1-s0)*(.1+max(0,soc-.6))
