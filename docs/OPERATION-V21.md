# Uso V2.1 / V2.1 operation

Desde raíz / From repository root:

```bash
python3 validate_engine.py
python3 -m battery examples/battery_static.json > resultado_estatico.json
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo conservacion --bateria-algoritmo estatico --sin-internet
python3 main.py --soc 0.55 --mostrar-semanal --mostrar-plan-horario --mostrar-precios --mostrar-demanda --mostrar-solar --mostrar-balance --sin-internet
```

`--json`: salida estructurada / structured battery output. `--bateria-soc-max-fisico`: fracción / fraction, default 1. `--bateria-paso-a`: paso entero / integer step, default 1. `--bateria-soc-final-min`: reserva terminal / terminal reserve. `--bateria-modo personalizado --bateria-pesos 20 10 70`: pesos / weights. `--bateria-algoritmo dinamico`: default legacy V2 battery solver. `--sin-internet`: caché AEMET/ESIOS; no garantiza aislamiento PVGIS/geocoding / does not guarantee auxiliary network isolation. Credenciales locales no incluidas / local credentials not included.

Los límites son recomendaciones manuales, no comandos ni garantías de SOC. / Limits are manual advice, not commands or SOC guarantees. El modo autónomo sigue siendo V2. / Autonomous mode remains V2. No usar `--bateria-modo` para imprimir el plan semanal histórico: retorna antes de esa presentación. / Omit battery mode to print legacy weekly plan.
