# Conservación de baterías LiFePO₄

[English version](BATTERYen.md) · [Despacho](DISPATCH.md) · [Modelo](MODEL.md)

## Estado y finalidad

Esta guía documenta la estrategia de conservación desarrollada para la pestaña Batería de Android 0.2.0. El ZIP de la rama principal no contiene esa implementación: su despacho Python conserva sus parámetros y comportamiento originales. No se modifica el inversor automáticamente.

La prioridad es prolongar la disponibilidad funcional del almacenamiento, incluso comprando más electricidad de red. La dificultad futura de reposición es un escenario de diseño, no una predicción. Maximizar años de servicio, maximizar energía acumulada y minimizar coste son objetivos distintos. Una futura optimización deberá imponer un servicio mínimo y evaluar degradación por calendario y ciclado; el algoritmo actual es heurístico, no un óptimo demostrado.

## Guía de uso (Android)

1. Comprueba ubicación, fecha local, número de módulos y energía nominal en Ajustes.
2. En Batería introduce la temperatura interior representativa del recinto (no la previsión exterior) y el SOC mínimo configurado en el inversor, en porcentaje.
3. Introduce, si lo conoces, el SOC real al amanecer; si no, se supone igual al mínimo. El cálculo presupone una jornada completa desde el amanecer, no las horas restantes desde el momento de consulta.
4. Consulta Max A Charge y Max A Discharge (amperios DC totales del banco), la curva diaria de SOC y las corrientes anuales. Traslada manualmente los límites al inversor si son compatibles con su firmware, BMS y necesidades de respaldo. No confundas estos límites con la corriente AC ni con consignas de corriente constante.
5. Comprueba al atardecer el SOC real y ajusta la descarga si es necesario. Revisa la temperatura durante el día; una sola lectura no garantiza protección térmica.

El SOC máximo es únicamente un objetivo teórico: 30–70 % o 35–75 %, por ejemplo. Si el inversor no admite limitar la carga solar por SOC, no existe garantía de respetar ese máximo. La descarga diurna nula es una hipótesis del modelo, no una orden que la aplicación ejecute. No desactives protecciones ni comprometas el respaldo ante cortes. Consulta al fabricante sobre equilibrado y calibración del BMS.

## Modelo reproducible

Para N módulos de energía E (kWh) y tensión nominal V (51,2 V en la implementación Android), la capacidad nominal es Q = 1000 N E / V, en Ah. Para dos módulos de 5,12 kWh, Q = 200 Ah. Una ventana de 40 puntos porcentuales equivale a 80 Ah o 4,096 kWh nominales DC.

Con latitud φ, declinación solar δ y día del año n, la duración astronómica ideal es:

```math
H_d=\frac{24}{\pi}\arccos[\operatorname{clip}(-\tan\varphi\tan\delta,-1,1)],\qquad H_n=24-H_d
```

La implementación Android utiliza una aproximación armónica de declinación y ecuación del tiempo, con longitud y desfase horario del teléfono para situar amanecer y ocaso. No incluye horizonte local, refracción, sombras ni disponibilidad efectiva de excedentes FV. La zona horaria del teléfono debe corresponder al emplazamiento.

Sean s₀, s_min y s_obj porcentajes de SOC. El objetivo es s_obj = s_min + 40. Con límite absoluto de 10 A para todo el banco:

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

Si la duración de una etapa es cero, su corriente es cero. El redondeo hacia abajo evita exceder los límites calculados. Si el SOC inicial supera el objetivo, no se recomienda carga; si está por debajo del mínimo, no se garantiza recuperarlo. La curva representa una trayectoria ideal a los límites calculados, sin pérdidas ni variaciones de tensión, con suficiente excedente y demanda. La gráfica anual no es una previsión meteorológica.

## Corrección térmica

Interpolación lineal entre los siguientes nodos; fuera de ellos se mantiene el extremo correspondiente. Valores en amperios para el banco completo:

| T (°C) | Carga | Descarga |
|---:|---:|---:|
| -20 | 0 | 0 |
| -10 | 0 | 2,5 |
| 0 | 0 | 5 |
| 5 | 2,5 | 7,5 |
| 10 | 5 | 10 |
| 15–30 | 10 | 10 |
| 35 | 5 | 7,5 |
| 40 | 0 | 5 |
| 45 | 0 | 0 |

Son límites heurísticos de conservación, no especificaciones Deye. La temperatura ambiente no equivale a la de las celdas. Los límites reales del BMS y fabricante prevalecen siempre. A 40 °C se recomienda carga cero, pero puede quedar energía previamente almacenada para descargar. No se fuerza un ciclo completo en condiciones adversas.

## Ejemplo y validación

Para 200 Ah, SOC inicial y mínimo 35 %, 20 °C y 10 h de luz: carga 8 A, SOC al ocaso 75 %, descarga 5 A durante 14 h y SOC final 40 %. Con 40 °C y el mismo SOC inicial, ambas recomendaciones son cero porque no se almacena energía adicional. Si el SOC inicial es 65 %, puede recomendarse descarga aunque no haya carga.

Registrar SOC, corriente, tensión, temperatura interna BMS, ambiente y generación real; comparar curvas previstas y medidas, energía útil, ciclos equivalentes y evolución del SOH. Evaluar primero en modo asesor, sin escritura automática. El control predictivo futuro puede acoplar previsión meteorológica, modelo térmico del recinto y batería, y modelos de degradación; no está implementado aquí.

## Bibliografía de partida

- Naumann et al. (2018), envejecimiento por calendario LFP/grafito: https://doi.org/10.1016/j.est.2018.01.019
- Schimpe et al. (2018), mecanismos de degradación dependientes de temperatura: https://doi.org/10.1149/2.1181714jes
- Naumann et al. (2020), envejecimiento por ciclado: https://doi.org/10.1016/j.jpowsour.2019.227666
- Zsoldos et al. (2024), ventanas de operación LFP/grafito: https://doi.org/10.1149/1945-7111/ad6cbd
- Estrategias de operación con previsión para almacenamiento residencial (2016): https://doi.org/10.1016/j.egypro.2016.10.100
- Aging-aware predictive control of PV-battery assets in buildings (2019): https://doi.org/10.1016/j.apenergy.2018.12.003

Referencias procedentes de la revisión previa del proyecto; no se han reverificado individualmente en esta edición. No demuestran que 30–70 % sea el óptimo de las celdas Deye concretas.
