"""Constant integer current limits; greedy PV-first inverter approximation."""
from math import floor, isfinite
from .model import limits
from .objectives import weights, PRESETS
from .degradation import stress
from .thermal import thermal


def optimize_static(battery, preferences, solar_forecast, demand_forecast, electricity_prices, time_step_minutes=60, export_prices=None, current_step_a=1, physical_soc_max=1.0, terminal_value_eur_kwh=None, comparisons=True):
    w=weights(preferences)
    E,V,lo,target,s,ec,ed,c,d,reserve=limits(battery,w[2]); q=E*1000/V
    dt=time_step_minutes/60
    pv,load,buy=map(lambda a:list(map(float,a)),(solar_forecast,demand_forecast,electricity_prices)); n=len(pv)
    sell=[0.]*n if export_prices is None else list(map(float,export_prices))
    if not n or not len(load)==len(buy)==len(sell)==n or not all(isfinite(x) for x in pv+load+buy+sell+[dt,physical_soc_max,current_step_a]) or min(pv+load)<0 or not 0<dt<=24 or not lo<physical_soc_max<=1 or not lo<=s<=physical_soc_max or current_step_a<1 or int(current_step_a)!=current_step_a or reserve>physical_soc_max:
        raise ValueError('Invalid static forecast, SOC or grid step')
    # Value stored energy at a disclosed reference purchase price, adjusted for discharge efficiency.
    value=max(0,sum(buy)/n)*ed if terminal_value_eur_kwh is None else float(terminal_value_eur_kwh)
    if not isfinite(value) or value<0: raise ValueError('Invalid terminal energy value')
    surplus=[max(0,p-l) for p,l in zip(pv,load)]; deficit=[max(0,l-p) for p,l in zip(pv,load)]
    na=max(E,sum(deficit)*dt); ne=max(1e-9,E*max([abs(x) for x in buy+sell]+[value]),sum((a*abs(p)+b*abs(z))*dt for a,b,p,z in zip(deficit,surplus,buy,sell))); nb=max(1,n*dt)
    daylight=sum(dt for p in pv if p>0); dark=n*dt-daylight
    gc,gd=thermal(battery['temperature_c']); rc0=min(10,q*.4/max(daylight,dt))*gc; rd0=min(10,q*.4/max(dark,dt))*gd
    def simulate(ic,idd,weight,goal,details=False):
        x=s; imp=exp=cost=st=track=above=0.; rows=[]; peak=s
        # Same service preference as dynamic engine: low-current reference, not pure idling.
        for k,(a,b) in enumerate(zip(deficit,surplus)):
            ch=min(ic,b*ec*1000/V,max(0,physical_soc_max-x)*q/dt)
            dis=min(idd,a/ed*1000/V,max(0,x-lo)*q/dt)
            y=x+(ch-dis)*dt/q; peak=max(peak,y)
            gi=max(0,a-dis*V/1000*ed); ge=max(0,b-ch*V/1000/ec)
            co=(gi*buy[k]-ge*sell[k])*dt; z=stress(x,y,ch-dis,q,battery['temperature_c'],dt)
            rc=min(rc0,b*ec*1000/V,max(0,goal-x)*q/dt); rd=min(rd0,a/ed*1000/V,max(0,x-lo)*q/dt) if pv[k]<=0 else 0
            track+=dt*((ch-rc)**2+(dis-rd)**2)/100
            above+=dt*max(0,(x+y)/2-goal)**2
            imp+=gi*dt; exp+=ge*dt; cost+=co; st+=z
            if details:
                rows.append(dict(index=k,soc_start=x,soc_end=y,charge_a=ch,discharge_a=dis,pv_kw=pv[k],demand_kw=load[k],grid_import_kw=gi,export_kw=ge,buy_price=buy[k],sell_price=sell[k],cost_eur=co,stress=z,reason=('excedente FV' if ch>1e-9 else 'déficit FV' if dis>1e-9 else 'sin intercambio de batería'),soc_above_target=y>goal+1e-9))
            x=y
        adjusted=cost-value*E*(x-s)
        # Import objective credits usable residual energy; no claim of actual future self-consumption.
        components=[(imp-ed*E*(x-s))/na,adjusted/ne,(st+track+above)/nb]
        score=sum(a*b for a,b in zip(weight,components))
        return dict(objective=score,components=components,soc_final=x,soc_peak=peak,grid_import_kwh=imp,export_kwh=exp,cost_eur=cost,adjusted_cost_eur=adjusted,stress_index=st,tracking_index=track,soc_excess_index=above,charge_limit_a=ic,discharge_limit_a=idd,soc_target=goal,feasible=x>=reserve-1e-9,schedule=rows)
    def grid(cap):
        end=floor(cap+1e-9); return sorted(set(range(0,end+1,int(current_step_a)))|{end})
    def solve(weight, include_map):
        _,_,_,goal,_,_,_,cc,dd,_=limits(battery,weight[2]); best=None; surface=[]; count=0
        for ic in grid(cc):
            for idd in grid(dd):
                r=simulate(ic,idd,weight,goal); count+=1
                if include_map: surface.append([ic,idd,r['objective'] if r['feasible'] else None])
                if r['feasible'] and (best is None or (round(r['objective'],12),ic+idd,ic,idd)<(round(best['objective'],12),best['charge_limit_a']+best['discharge_limit_a'],best['charge_limit_a'],best['discharge_limit_a'])): best=r
        if best is None: return dict(feasible=False,evaluated_pairs=count,objective_map=surface)
        r=simulate(best['charge_limit_a'],best['discharge_limit_a'],weight,goal,True); r.update(weights=list(weight),evaluated_pairs=count,objective_map=surface)
        return r
    r=solve(w,True)
    if not r['feasible']: raise ValueError('No constant-current pair satisfies terminal reserve')
    r.update(schema_version=2,mode='estatico',advisory_only=True,time_step_minutes=time_step_minutes,physical_soc_max=physical_soc_max,terminal_value_eur_kwh=value,terminal_soc_min=reserve,current_step_a=current_step_a,temperature_c=battery['temperature_c'],capacity_ah=q,voltage_nominal=V,normalization=[na,ne,nb],thermal_curve=[dict(temperature_c=t,charge_factor=thermal(t)[0],discharge_factor=thermal(t)[1]) for t in range(-20,51)],baseline=simulate(0,0,w,target,True))
    r['comparisons']={name:solve(weights(name),False) for name in PRESETS} if comparisons else {}
    r['explanations']=[f"Se evaluaron {r['evaluated_pairs']} parejas de límites constantes; mínimo en la malla de {current_step_a} A.",f"Límites: carga {r['charge_limit_a']} A, descarga {r['discharge_limit_a']} A; SOC final previsto {r['soc_final']:.1%}.",f"Techo deseado {target:.1%}; máximo físico supuesto {physical_soc_max:.1%}; pico previsto {r['soc_peak']:.1%}.",f"Valor residual supuesto: {value:.4f} EUR/kWh almacenado; coste neto {r['cost_eur']:.2f} EUR, ajustado {r['adjusted_cost_eur']:.2f} EUR.","Modelo PV primero: carga solo con excedente y descarga solo con déficit. No reproduce toda la lógica Deye ni garantiza el SOC real."]
    if r['soc_peak']>target+1e-9:r['explanations'].append('El SOC previsto supera el objetivo de conservación; el objetivo no es un corte físico.')
    return r
