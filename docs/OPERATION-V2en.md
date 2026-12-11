> V2.1: see [static model](STATIC-V21en.md), [operation](OPERATION-V21.md) and [validation](VALIDATION-V21en.md). This chapter describes earlier or legacy behavior.

# Python V2 engine operation

[Español](OPERATION-V2.md) · [Model](BATTERYen.md) · [Validation](VALIDATION-V2en.md)

## Installation and configuration

Extract the consolidated source, install `requirements.txt` in a compatible Python environment and retain local `mytoken.env` (never publish it). Review `config.py` and `demand.py`. The old .deb installer is not V2. MicroPython compatibility is unverified.

```bash
python3 -m pip install -r requirements.txt
python3 validate_engine.py
```

## Usage

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo equilibrado
```

SOC is fractional; temperature is °C. Modes: `autoconsumo`, `economia`, `conservacion`, `equilibrado`, `personalizado`. For custom mode add `--bateria-pesos 20 10 70` (normalized). `--bateria-soc-final-min` sets minimum terminal reserve. `--json` selects structured output. Default horizon starts at the next complete hour and ends at midnight; SOC is assumed valid at that interval's start, without simulating intervening time. `--desde-medianoche` restores the full-day horizon with SOC at 00:00. No explicit 23/25-hour DST handling or horizon beyond midnight.

## Cache and sources

`main.py` calls `cache.py` separately for daily AEMET, hourly AEMET and ESIOS. Default directory `~/.cache/gestion-solar/`, configurable with `GESTION_SOLAR_CACHE_DIR` or `XDG_CACHE_HOME`. Identity: version, service, key (municipality for AEMET, fixed configuration key for ESIOS) and working date; SHA-256 filename. JSON stores processed data and retrieval timestamp; temporary file followed by atomic replacement. Tokens are not stored in these records. Dates use custom markers; current datetime decoder does not handle explicit offsets.

- Normal run: reuse valid same-day cache or query network. On requests exception or RuntimeError, an earlier AEMET forecast covering the requested date may be recovered.
- `--actualizar-datos`: force retrieval, falling back to cache on failure.
- `--sin-internet`: cache only for these three sources; permits earlier AEMET forecasts covering today, displaying retrieval timestamp. No prior-day electricity prices. Incompatible with forced refresh.
- No intraday TTL or interprocess lock. Coverage check requires at least one record matching the requested date, not every hour. Earlier cache is selected by latest retrieval timestamp, without a maximum age.

Geocoding and PVGIS have separate project-local `.solar_location_cache.json` and `.solar_pvgis_cache.json` files. **`--sin-internet` does not prevent their network calls on cache misses.** For a true isolation test, disconnect the network after populating all caches. Autonomous mode avoids these calls. A one-query-per-day AEMET quota has not been established; TCP timeouts do not identify their cause.

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo equilibrado --sin-internet
```

Source messages go to stderr, JSON to stdout. Human output groups adjacent intervals with equal rounded currents. Scheduled peaks need not equal global model ceilings.

## Explicit autonomous mode

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo conservacion --autonomo --latitud 37.2 --longitud -3.6
```

Approximate Maracena coordinates; replace with installation coordinates. Configured or cached coordinates may be used; no online geocoding. No tokens required. Preservation only, no invented forecasts or prices. No automatic transition to this mode. Recalculate when SOC, temperature or solar phase changes. Advisory limits must be checked against BMS and manufacturer before manual inverter adjustment.

## Reusable interface

```bash
python3 -m battery examples/battery_day.json > resultado.json
```

Input: `battery` (capacity_ah, voltage_nominal, soc_min, soc_max, soc_current, temperature_c, max_charge_a, max_discharge_a; optional efficiency_charge, efficiency_discharge, terminal_soc_min), `preferences` (mode or three weights), `solar_forecast`, `demand_forecast` in kW, `electricity_prices` and optional `export_prices` in EUR/kWh; optional `time_step_minutes`, `soc_step`. Equal-length vectors. Output schema_version 1: weights, schedule (index, start/end SOC, separate positive DC currents, AC import/export, PV, demand, prices, cost and stress), objective, target, final SOC, ceilings, totals, step and advisory_only. `hora` is added by CLI adapter, not direct API. Autonomous JSON has a different field set: mode, datetime, coordinates, daylight, hours_remaining, solar, SOC, charge_a, discharge_a, temperature_c and forecast_available=false. Android must distinguish these contracts. No Modbus writes.
