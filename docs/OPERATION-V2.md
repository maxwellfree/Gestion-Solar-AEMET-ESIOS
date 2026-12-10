> V2.1: véase [modelo estático](STATIC-V21.md), [uso](OPERATION-V21.md) y [validación](VALIDATION-V21.md). Este capítulo describe comportamiento anterior o histórico.

# Operación del motor Python V2

[English](OPERATION-V2en.md) · [Modelo](BATTERY.md) · [Validación](VALIDATION-V2.md)

## Instalación y configuración

Descomprimir el código consolidado, instalar dependencias de `requirements.txt` en un entorno Python compatible y conservar `mytoken.env` local (no publicarlo). Revisar `config.py` y `demand.py`. El instalador .deb antiguo no corresponde a V2. La compatibilidad con MicroPython no está validada.

```bash
python3 -m pip install -r requirements.txt
python3 validate_engine.py
```

## Uso

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo equilibrado
```

SOC en fracción, temperatura en °C. Modos: `autoconsumo`, `economia`, `conservacion`, `equilibrado`, `personalizado`. Para este último añadir `--bateria-pesos 20 10 70` (se normalizan). `--bateria-soc-final-min` fija reserva mínima terminal. `--json` selecciona salida estructurada. Por defecto se planifica desde la siguiente hora completa hasta medianoche; el SOC se supone válido al comienzo de ese intervalo, no se simula el tiempo intermedio. `--desde-medianoche` recupera horizonte completo con SOC inicial a las 00:00. No se resuelven explícitamente días de 23/25 horas ni un horizonte posterior a medianoche.

## Caché y fuentes

`main.py` consulta `cache.py` por separado para AEMET diaria, AEMET horaria y ESIOS. Ruta por defecto `~/.cache/gestion-solar/`, configurable con `GESTION_SOLAR_CACHE_DIR` o `XDG_CACHE_HOME`. Identidad: versión, servicio, clave (municipio para AEMET, clave fija de configuración para ESIOS) y fecha de trabajo; nombre SHA-256. JSON almacena datos procesados y fecha de consulta; escritura temporal seguida de reemplazo atómico. No guarda tokens en esos registros. Fechas se serializan con marcadores propios; la decodificación datetime actual no contempla offsets explícitos.

- Ejecución normal: reutiliza caché válida del día, si no consulta la red. Si falla con excepción de requests o RuntimeError, puede recuperar previsión AEMET anterior que contenga la fecha solicitada.
- `--actualizar-datos`: fuerza consulta, con recuperación de caché si falla.
- `--sin-internet`: solo caché de las tres fuentes; permite AEMET anterior que cubra la fecha actual, indicando fecha de consulta. No usa precios de otro día. Incompatible con actualización forzada.
- No hay TTL intradiario ni bloqueo entre procesos concurrentes. La comprobación de cobertura exige al menos un registro con fecha solicitada, no certifica todas las horas. La caché anterior se selecciona por fecha de consulta más reciente; no hay límite máximo de antigüedad.

La geocodificación y PVGIS tienen cachés independientes `.solar_location_cache.json` y `.solar_pvgis_cache.json` en el directorio del proyecto. **`--sin-internet` no bloquea sus consultas si faltan datos auxiliares**. Para una prueba de aislamiento real, desconectar la red después de poblar todas las cachés. El modo autónomo sí evita esas consultas. No se ha demostrado una cuota de una consulta diaria de AEMET; los timeouts TCP observados no identifican su causa.

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo equilibrado --sin-internet
```

Los mensajes de origen aparecen en stderr; el JSON se escribe en stdout. La salida humana agrupa intervalos contiguos con corrientes iguales redondeadas. Los picos del programa no son necesariamente los límites globales del modelo.

## Modo autónomo explícito

```bash
python3 main.py --soc 0.55 --temperatura-bateria 20 --bateria-soc-min 0.35 --bateria-modo conservacion --autonomo --latitud 37.2 --longitud -3.6
```

Coordenadas aproximadas de Maracena, sustituir por las de la instalación. Puede usar coordenadas configuradas o cacheadas; no geocodifica en línea. No requiere tokens. Solo conservación; no inventa previsiones ni precios. No hay transición automática a este modo. Recalcular cuando cambie SOC, temperatura o fase astronómica. Los límites son orientativos; verificar BMS y fabricante antes de trasladarlos manualmente al inversor.

## Interfaz reutilizable

```bash
python3 -m battery examples/battery_day.json > resultado.json
```

Entrada: `battery` (capacity_ah, voltage_nominal, soc_min, soc_max, soc_current, temperature_c, max_charge_a, max_discharge_a; opcionales efficiency_charge, efficiency_discharge, terminal_soc_min), `preferences` (modo o tres pesos), `solar_forecast`, `demand_forecast` en kW, `electricity_prices` y opcional `export_prices` en EUR/kWh; `time_step_minutes` y `soc_step` opcionales. Vectores de igual longitud. Salida schema_version 1: pesos, schedule (index, SOC inicial/final, corrientes DC positivas separadas, importación/exportación AC, PV, demanda, precios, coste y estrés), objetivo, techo, reserva alcanzada (`soc_final`), límites, totales, paso y advisory_only. `hora` se añade en el adaptador CLI, no en la API directa. El JSON autónomo tiene otro conjunto de campos: mode, datetime, coordenadas, daylight, hours_remaining, solar, SOC, charge_a, discharge_a, temperature_c y forecast_available=false. Android deberá distinguir ambos contratos. No se incluye escritura Modbus.
