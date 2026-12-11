from math import isfinite

PRESETS={'autoconsumo':(1,0,0),'economia':(0,1,0),'conservacion':(0,0,1),'equilibrado':(1,1,1)}

def weights(preferences):
    if isinstance(preferences,str):
        preferences=PRESETS[preferences]
    if isinstance(preferences,dict):
        preferences=[preferences[k] for k in ('self_consumption','economy','battery_lifetime')]
    w=tuple(float(x) for x in preferences)
    if len(w)!=3 or not all(isfinite(x) and x>=0 for x in w) or sum(w)<=0:
        raise ValueError('Invalid objective weights')
    return tuple(x/sum(w) for x in w)
