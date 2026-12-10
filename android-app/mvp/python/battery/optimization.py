"""Finite-state dynamic programming; PV-only charging, load-only discharge."""
from math import isfinite
from .model import limits
from .objectives import weights
from .degradation import stress


def optimize_battery(battery, preferences, solar_forecast, demand_forecast, electricity_prices, time_step_minutes=60, export_prices=None, soc_step=.005):
    w=weights(preferences)
    E,V,lo,hi,s,ec,ed,c,d,reserve=limits(battery,w[2]); dt=time_step_minutes/60
    pv=list(map(float,solar_forecast)); load=list(map(float,demand_forecast)); price=list(map(float,electricity_prices)); n=len(pv)
    sell=[0.0]*n if export_prices is None else list(map(float,export_prices))
    if not n or not len(load)==len(price)==len(sell)==n or not all(isfinite(x) for x in pv+load+price+sell+[dt,soc_step]) or min(pv+load)<0 or not 0<dt<=24 or not .001<=soc_step<=.1:
        raise ValueError('Invalid forecast or time step')
    if reserve>hi: raise ValueError('Terminal reserve exceeds planning target')
    # Include exact initial SOC and bounds; never silently clip measured SOC.
    states=sorted(set([lo,hi,s,reserve]+[lo+i*soc_step for i in range(1,int((hi-lo)/soc_step)+1) if lo+i*soc_step<hi]))
    start=states.index(s); costs={start:0.0}; history=[]
    deficits=[max(0,l-p) for p,l in zip(pv,load)]; surplus=[max(0,p-l) for p,l in zip(pv,load)]
    norm_a=max(E,sum(deficits)*dt,1e-9)
    norm_e=max(1e-9, sum((a*abs(p)+b*abs(z))*dt for a,b,p,z in zip(deficits,surplus,price,sell)), E*max([abs(x) for x in price+sell]))
    # Conservation retains useful service: track the low-current reference when energy is available.
    # It is a policy preference, not a calibrated ageing optimum.
    norm_b=max(1,n*dt); q=E*1000/V
    daylight=sum(dt for x in pv if x>0); dark=sum(dt for x in pv if x<=0)
    ref_c=min(c, q*.4/max(daylight,dt)); ref_d=min(d,q*.4/max(dark,dt))
    for k in range(n):
        nxt={}; parents={}; a=deficits[k]; b=surplus[k]
        for i,base in costs.items():
            x=states[i]
            for j,y in enumerate(states):
                delta=(y-x)*E
                if y<lo-1e-9 and y<x-1e-9 or y>hi+1e-9 and y>x+1e-9: continue
                if y<lo-1e-9 and x>=lo-1e-9 or y>hi+1e-9 and x<=hi+1e-9: continue
                ch=max(0,delta)/dt; dis=max(0,-delta)/dt
                ic=ch*1000/V; idis=dis*1000/V
                if ic>c+1e-8 or idis>d+1e-8 or ch/ec>b+1e-8 or dis*ed>a+1e-8: continue
                # Pure conservation retains the original no-daytime-discharge policy.
                if w[2]==1 and pv[k]>0 and idis>1e-8: continue
                imp=max(0,a-dis*ed); exp=max(0,b-ch/ec)
                rc=min(ref_c,b*ec*1000/V,max(0,hi-x)*q/dt)
                rd=min(ref_d,a/ed*1000/V,max(0,x-lo)*q/dt) if pv[k]<=0 else 0
                proxy=stress(x,y,ic-idis,q,battery['temperature_c'],dt)
                tracking=dt*((ic-rc)**2+(idis-rd)**2)/max(10,ref_c,ref_d)**2
                cost=imp*dt*price[k]-exp*dt*sell[k]
                value=base+w[0]*imp*dt/norm_a+w[1]*cost/norm_e+w[2]*(proxy+tracking)/norm_b
                if j not in nxt or value<nxt[j]-1e-12:
                    nxt[j]=value; parents[j]=(i,dict(index=k,soc_start=x,soc_end=y,charge_a=ic,discharge_a=idis,grid_import_kw=imp,export_kw=exp,pv_kw=pv[k],demand_kw=load[k],buy_price=price[k],sell_price=sell[k],cost_eur=cost,stress=proxy))
        costs=nxt; history.append(parents)
    feasible=[j for j in costs if states[j]>=reserve-1e-9]
    if not feasible: raise ValueError('Terminal SOC reserve infeasible with supplied forecasts and limits')
    j=min(feasible,key=lambda j:costs[j]); score=costs[j]; schedule=[]
    for parents in reversed(history):
        j,row=parents[j]; schedule.append(row)
    schedule.reverse()
    return dict(schema_version=1,weights=list(w),schedule=schedule,objective=score,soc_target=hi,soc_final=schedule[-1]['soc_end'],charge_limit_a=c,discharge_limit_a=d,grid_import_kwh=sum(r['grid_import_kw']*dt for r in schedule),export_kwh=sum(r['export_kw']*dt for r in schedule),cost_eur=sum(r['cost_eur'] for r in schedule),stress_index=sum(r['stress'] for r in schedule),time_step_minutes=time_step_minutes, soc_step=soc_step, advisory_only=True)
