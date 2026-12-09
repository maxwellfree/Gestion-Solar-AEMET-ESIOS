# LiFePO₄ battery preservation

[Español](BATTERY.md) · [Dispatch](DISPATCHen.md) · [Model](MODELen.md)

## Scope and status

This guide specifies the advisory Battery tab developed for Android 0.2.0. The supplied main-branch archive does not contain that implementation. The existing Python dispatch and its settings remain unchanged. No automatic inverter control is implemented.

The aim is to preserve functional storage availability for as long as possible, even at the expense of additional grid imports. Future replacement scarcity is a design scenario, not a forecast. Lifetime, lifetime energy throughput and financial return are distinct objectives. The present rule is heuristic, not a proven optimum.

## Android user guide

1. Check installation coordinates, phone date/time zone, module count and nominal energy in Settings.
2. Enter the indoor temperature near the batteries and the minimum inverter SOC (%). Do not use outdoor forecast temperature as a substitute.
3. Optionally enter actual SOC at sunrise; otherwise the minimum is assumed. The calculation covers the full daylight period, not the remaining hours after opening the app.
4. Read Max A Charge and Max A Discharge, daily SOC and annual current curves. These are total DC bank current ceilings, not AC currents or forced constant currents. Apply manually only if compatible with inverter firmware, BMS and backup requirements.
5. Check actual SOC at sunset and temperature throughout the day. A single ambient reading is not thermal protection.

The upper SOC is a theoretical target (e.g. 30–70% or 35–75%), not an enforced solar charging cutoff. Zero daytime discharge is a modelling assumption, not an executed command. Do not bypass protections or compromise emergency backup. Follow manufacturer balancing and BMS calibration requirements.

## Mathematical specification

For N modules of E kWh at nominal voltage V (51.2 V in Android), Q = 1000 N E / V Ah. Two 5.12 kWh modules give 200 Ah; a 40 percentage-point window gives 80 Ah or 4.096 nominal DC kWh.

```math
H_d=\frac{24}{\pi}\arccos[\operatorname{clip}(-\tan\varphi\tan\delta,-1,1)],\qquad H_n=24-H_d
```

Android uses harmonic solar declination and equation-of-time approximations, longitude and phone time-zone offset. Local horizon, refraction, shading and actual PV surplus are not modelled.

SOC variables are percentages. The target is s_obj = s_min + 40. The absolute current ceiling is 10 A for the entire bank.

```math
q=Q\max(0,s_{obj}-s_0)/100
```
```math
I_c=\left\lfloor\min(q/H_d,10g_c(T))\right\rfloor,\qquad s_p=s_0+100 I_cH_d/Q
```
```math
I_d=\left\lfloor\min(Q\max(0,s_p-s_{min})/(100H_n),10g_d(T))\right\rfloor
```
```math
s_f=s_p-100 I_dH_n/Q
```

Zero-duration stages have zero current. Currents are rounded down. If initial SOC exceeds target, charging is zero; if below minimum, recovery is not guaranteed. Curves assume sufficient surplus and demand, constant nominal voltage and no losses. Annual curves are not weather forecasts.

## Thermal limits

Piecewise linear interpolation between nodes, constant beyond endpoints. Total bank current in A:

| T (°C) | Charge | Discharge |
|---:|---:|---:|
| -20 | 0 | 0 |
| -10 | 0 | 2.5 |
| 0 | 0 | 5 |
| 5 | 2.5 | 7.5 |
| 10 | 5 | 10 |
| 15–30 | 10 | 10 |
| 35 | 5 | 7.5 |
| 40 | 0 | 5 |
| 45 | 0 | 0 |

These are heuristic preservation limits, not certified Deye specifications. Ambient temperature is not cell temperature. Manufacturer and BMS limits always take precedence. At 40 °C charging is zero, but previously stored energy may still be discharged. A full cycle is not mandatory.

## Example and validation

For 200 Ah, initial and minimum SOC 35%, 20 °C and 10 daylight hours: charge 8 A, sunset SOC 75%, discharge 5 A over 14 h, final SOC 40%. At 40 °C with the same initial SOC both recommendations are zero; with initial SOC 65%, discharge may still be recommended.

Log SOC, current, voltage, BMS temperature, ambient temperature and PV generation. Compare measured and predicted trajectories, useful energy, equivalent cycles and SOH. Validate in advisory mode first. Future work may couple weather forecasts, enclosure/battery thermal models and aging-aware predictive control; this is not implemented here.

## References

- Naumann et al. (2018), calendar aging: https://doi.org/10.1016/j.est.2018.01.019
- Schimpe et al. (2018), temperature-dependent degradation: https://doi.org/10.1149/2.1181714jes
- Naumann et al. (2020), cycle aging: https://doi.org/10.1016/j.jpowsour.2019.227666
- Zsoldos et al. (2024), LFP/graphite operation windows: https://doi.org/10.1149/1945-7111/ad6cbd
- Forecast-based residential storage operation (2016): https://doi.org/10.1016/j.egypro.2016.10.100
- Aging-aware predictive control of PV-battery assets in buildings (2019): https://doi.org/10.1016/j.apenergy.2018.12.003

References carried forward from the previous project review, not individually reverified in this documentation revision. They do not establish an exact optimum SOC window for the specific Deye cells.
