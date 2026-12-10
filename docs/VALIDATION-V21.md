# Validación V2.1 — 10 diciembre 2026

Fuente: validacion_.zip aportado por el usuario; ocho ejecuciones estáticas con caché, horizonte 13:00–24:00, y una ejecución integral histórica de 24 horas. CSV adjunto transcrito de salidas redondeadas. No contiene tests.txt. En el entorno de desarrollo se volvió a ejecutar validate_engine.py: 24/24 unitarias (6 estáticas), 66/66 ponderaciones dinámicas, 36/36 térmicas dinámicas, 102/102 balances dinámicos, caché simulada OK (7.86 s). No confundir estas últimas pruebas con pruebas estáticas exhaustivas.

Plan semanal: 10–16 diciembre, índices solares 1,1,1,1,1,0.60,0.52; confianza alta, alta, media, media, baja, baja, baja. Se generaron tareas y recomendaciones ACS. El termo eléctrico figura como tarea y también como apoyo condicionado: no es una orden incondicional. No se ha comprobado factibilidad conjunta de todas las tareas ni acoplamiento a demanda.

Despacho histórico: demanda 21.38 kWh, carga 4.31 kWh, descarga 5.35 kWh, compra 12.88 kWh, venta 12.36 kWh, coste neto 1.762 EUR, SOC final 40%, mínimo 40%, máximo 80%. Este despacho supone SOC inicial a medianoche y no usa los límites estáticos. No comparar directamente con horizonte parcial.

Resultados estáticos: conservación 8/10 A, pico 75%, final 50.1%; economía 52/45 A, pico 100%, final 35%; autoconsumo 20/0 A, pico/final 100%; equilibrado 11/10 A, pico 82.4%, final 57.5%. Conservación reduce el proxy de estrés 87.9% frente a economía, no el envejecimiento medido. El caso autoconsumo evidencia la influencia del crédito residual. Sensibilidad: SOC inicial 35,55,75,95% produce carga 10,8,0,0 A y descarga 10 A en todos los casos. Se confirma respuesta al SOC en estos casos, no monotonicidad universal.

Pendientes: validación estática triangular/térmica ampliada, escalado 0.05 C, intervalo inicial parcial, contraste con telemetría Deye, revisión del criterio de autoconsumo, prueba Android y aislamiento total de red (PVGIS/geolocalización auxiliares). No se afirma validación física definitiva ni exactitud meteorológica.
