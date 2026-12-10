from .optimization import optimize_battery
from .static import optimize_static
from .astronomy import solar_day
from .thermal import thermal
from .objectives import PRESETS
from math import sqrt


def optimize_from_balance(balance, configuracion, soc, temperature, preferences='equilibrado', soc_min=None, terminal_soc_min=None, strategy="dinamico", **options):
    b=configuracion['bateria']; inv=configuracion['inversor']; lo=b['soc_min_normal'] if soc_min is None else soc_min
    eta=sqrt(b['eficiencia_ciclo'])
    params=dict(capacity_ah=b['capacidad_total_ah'],voltage_nominal=b['tension_nominal_v'],soc_min=lo,soc_max=b['soc_max_normal'],soc_current=soc,temperature_c=temperature,efficiency_charge=eta,efficiency_discharge=eta,max_charge_a=min(b['corriente_carga_preferida_a'],inv['corriente_carga_max_a']),max_discharge_a=min(b['corriente_descarga_preferida_a'],inv['corriente_descarga_max_a']),terminal_soc_min=lo if terminal_soc_min is None else terminal_soc_min)
    if strategy not in ("dinamico","estatico"): raise ValueError("Invalid strategy")
    solver=optimize_static if strategy=="estatico" else optimize_battery
    result=solver(params,preferences,[r['fv_kw'] for r in balance],[r['demanda_kw'] for r in balance],[r['precio_compra'] for r in balance],export_prices=[r['precio_venta'] for r in balance],**options)
    for r,source in zip(result['schedule'],balance): r['hora']=source['hora']
    if strategy=="estatico":
        for variant in [result["baseline"]]+list(result["comparisons"].values()):
            for r,source in zip(variant.get("schedule",[]),balance): r["hora"]=source["hora"]
    return result

from .schedule import conservation_reference
