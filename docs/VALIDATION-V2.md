> V2.1: véase [modelo estático](STATIC-V21.md), [uso](OPERATION-V21.md) y [validación](VALIDATION-V21.md). Este capítulo describe comportamiento anterior o histórico.

# Validación del motor Python V2

[English](VALIDATION-V2en.md) · [Modelo](BATTERY.md) · [Operación](OPERATION-V2.md)

## Evidencia y reproducibilidad

`python3 validate_engine.py` ejecuta 18 pruebas unitarias, caché simulada, 66 combinaciones de pesos en incrementos de 10 puntos y 36 escenarios térmicos (12 temperaturas entre −10 y 50 °C por tres modos puros). En los 102 escenarios comprueba continuidad SOC, balance de carga (tolerancia 1e-8), balance AC (1e-6 kW), límites de corriente, ausencia de carga/descarga simultánea, ventana y reserva, y serialización JSON finita. Los escenarios usan `examples/battery_day.json`, no medidas reales. El caso económico exhaustivo enumera decisiones de 0/1 kWh en tres horas; la convergencia compara pasos 0,02, 0,01, 0,005 y 0,0025 en un caso. No son pruebas generales de optimalidad continua ni de convergencia para cualquier entrada.

El usuario registró el 9 de diciembre de 2026: 18/18 pruebas (0,856 s), caché simulada OK, 66/66 triángulo, 36/36 térmicas, 102/102 balances, 45,18 s totales. El modo autónomo a las 17:25:46 CET, SOC 55 %, 20 °C, coordenadas 37,2/−3,6, recomendó 10 A carga, 0 A descarga, techo 75 %, 0,45 h restantes de luz. Se trata de salida del programa, no medida del inversor.

## Caso de integración del 10 de diciembre de 2026

Fuente: salidas de terminal aportadas por el usuario. Primera ejecución: AEMET diaria, horaria y ESIOS desde red. Segunda ejecución con `--sin-internet`: las tres desde caché y salida equilibrada idéntica a la primera a la precisión mostrada. Cuatro modos ejecutados posteriormente desde caché. Horizonte 11:00–24:00, SOC inicial 55 %, mínimo 35 %, temperatura 20 °C, generación prevista 16,61 kWh y demanda prevista 14,65 kWh. No son mediciones de energía. No se dispone de vectores horarios originales completos para reproducir exactamente este caso en otra máquina.

| Modo | Importación kWh | Exportación kWh | Coste EUR | Estrés | Pico carga A | Pico descarga A | SOC máximo % | SOC final % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Autoconsumo | 7,08 | 10,66 | 0,45 | 0,38751 | 31 | 55 | 85 | 35 |
| Economía | 7,08 | 10,66 | 0,35 | 0,55272 | 32 | 55 | 85 | 35 |
| Conservación | 9,61 | 11,74 | 1,07 | 0,19855 | 10 | 10 | 75 | 51 |
| Equilibrado | 7,47 | 11,09 | 0,46 | 0,35557 | 11 | 21 | 81 | 35 |

Datos tabulados y trayectorias reconstruidas en `validation-v2-20261210.csv`. Corrientes medias por intervalo, SOC al inicio y final. Los valores se reconstruyen de la salida agrupada, no de telemetría ni JSON original.

Economía presenta el menor coste de los cuatro resultados; conservación el menor proxy de estrés y picos de corriente. La reducción del proxy respecto a economía es 64,08 %, no una reducción medida de degradación. Conservación retiene 16 puntos adicionales de SOC (1,6384 kWh nominales DC). No se puede comparar coste o estrés como si todos tuvieran la misma energía terminal. Autoconsumo y economía importan igual a la precisión mostrada; el primero tiene soluciones degeneradas y no minimiza necesariamente corrientes.

## Estado de aceptación

Validado: ejecución del motor con datos reales de servicios, reutilización de las tres cachés, diferenciación de estrategias, pruebas sintéticas y modo autónomo. Pendiente: aislamiento físico completo de red (incluye PVGIS/geocodificación), rollover y recuperación de previsiones anteriores en condiciones reales, validación de precios contractuales, pruebas de horario de verano, convergencia sistemática, incertidumbre meteorológica, control real y envejecimiento experimental. No se ha establecido la causa del fallo TCP ni una cuota diaria de AEMET. Se cierra la etapa de desarrollo Python para iniciar documentación e integración Android, no una certificación de producción.

## Protocolo experimental posterior

Registrar fecha y zona horaria, versión de código, configuración, previsiones y su antigüedad, SOC inicial/terminal, tensión, corriente DC, potencia AC, temperatura ambiente y BMS, importación/exportación medidas. Comparar predicción y medida con MAE/RMSE y balances; controlar SOC terminal común o valorar energía residual. Estudiar SOH y capacidad útil durante periodos largos, sin extrapolar años de vida a partir del proxy. Mantener operación asesora y protecciones de fabricante.
