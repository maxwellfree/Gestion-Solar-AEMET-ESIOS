> V2.1: see [static model](STATIC-V21en.md), [operation](OPERATION-V21.md) and [validation](VALIDATION-V21en.md). This chapter describes earlier or legacy behavior.

# Python V2 engine validation

[Español](VALIDATION-V2.md) · [Model](BATTERYen.md) · [Operation](OPERATION-V2en.md)

## Evidence and reproducibility

`python3 validate_engine.py` runs 18 unit tests, simulated cache checks, 66 weight combinations at 10-point increments and 36 thermal scenarios (12 temperatures from −10 to 50 °C times three pure modes). Across 102 scenarios it checks SOC continuity, charge balance (1e-8 tolerance), AC balance (1e-6 kW), current ceilings, no simultaneous charging/discharging, SOC window and reserve, and finite JSON serialization. Scenarios use `examples/battery_day.json`, not measurements. The exhaustive economic example enumerates 0/1 kWh decisions over three hours; the convergence example compares SOC steps 0.02, 0.01, 0.005 and 0.0025. Neither proves continuous optimality or general convergence.

User log on 9 December 2026: 18/18 tests (0.856 s), simulated cache OK, 66/66 triangle, 36/36 thermal, 102/102 balances, 45.18 s total. Autonomous mode at 17:25:46 CET, SOC 55%, 20 °C, coordinates 37.2/−3.6, recommended 10 A charge, 0 A discharge, 75% target and 0.45 h remaining daylight. These are program outputs, not inverter measurements.

## Integration case: 10 December 2026

Source: user-provided terminal output. First run retrieved daily/hourly AEMET and ESIOS from network. Second run with `--sin-internet` used all three caches and reproduced balanced output at displayed precision. Four modes subsequently ran from cache. Horizon 11:00–24:00, initial SOC 55%, minimum 35%, 20 °C, forecast PV 16.61 kWh and demand 14.65 kWh. These are not energy measurements. Original complete hourly input vectors are unavailable for exact independent reproduction.

| Mode | Import kWh | Export kWh | Cost EUR | Stress | Peak charge A | Peak discharge A | Max SOC % | Final SOC % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Self-consumption | 7.08 | 10.66 | 0.45 | 0.38751 | 31 | 55 | 85 | 35 |
| Economy | 7.08 | 10.66 | 0.35 | 0.55272 | 32 | 55 | 85 | 35 |
| Preservation | 9.61 | 11.74 | 1.07 | 0.19855 | 10 | 10 | 75 | 51 |
| Balanced | 7.47 | 11.09 | 0.46 | 0.35557 | 11 | 21 | 81 | 35 |

`validation-v2-20261210.csv` contains reconstructed hourly trajectories: mean currents and initial/final SOC. Reconstructed from grouped terminal output, not original JSON or telemetry.

Economy has the lowest cost among the four results; preservation has the lowest stress proxy and peak currents. Proxy reduction versus economy is 64.08%, not measured aging reduction. Preservation retains 16 additional SOC percentage points (1.6384 nominal DC kWh). Costs and stress cannot be compared as if terminal energy were identical. Self-consumption and economy imports match at displayed precision; self-consumption has degenerate solutions and need not minimize currents.

## Acceptance status

Validated: engine execution with live service data, reuse of all three caches, differentiated strategies, synthetic tests and autonomous mode. Pending: full physical network isolation (including PVGIS/geocoding), real rollover and earlier-forecast recovery, contractual price validation, DST tests, systematic convergence, forecast uncertainty, physical control and experimental aging. TCP failure cause and a daily AEMET quota have not been established. Python development stage is closed for documentation and Android integration, not production certification.

## Subsequent experimental protocol

Record date/time zone, code version, configuration, forecasts and age, initial/final SOC, voltage, DC current, AC power, ambient/BMS temperature and measured import/export. Compare prediction and measurement using MAE/RMSE and balances; use common terminal SOC or value residual energy. Study SOH and usable capacity over long periods without extrapolating lifetime from the proxy. Retain advisory operation and manufacturer protections.
