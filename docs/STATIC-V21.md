# Motor estático V2.1 — especificación implementada

## Alcance

`battery/static.py` añade una búsqueda discreta de dos límites constantes de corriente DC para configuración manual del inversor. No modifica el optimizador dinámico V2 ni controla el equipo. La simulación supone prioridad FV, ausencia de carga desde red y de exportación desde batería. No es un modelo validado del firmware Deye.

## Modelo físico

Para N módulos idénticos en paralelo, Q=N Q_unit (Ah), V nominal (V), E=QV/1000 (kWh). En cada intervalo de duración h (horas), P y L son potencias medias FV y demanda (kW); B=max(P−L,0), A=max(L−P,0). Con SOC x en fracción, eficiencias ec, ed y límites constantes C,D (A):

```
c = min(C, 1000 B ec/V, max(0,M−x) Q/h)
d = min(D, 1000 A/(V ed), max(0,x−m) Q/h)
y = x + h(c−d)/Q
G = max(0,A−d V ed/1000)
X = max(0,B−c V/(1000 ec))
```

M es el máximo físico supuesto (1 por defecto), m el mínimo; el objetivo de conservación g no es un corte físico. El balance es P+G+d V ed/1000=L+X+c V/(1000 ec). La reserva terminal exige x_final >= reserve. El SOC introducido se refiere al comienzo de la siguiente hora completa; `--desde-medianoche` cambia esa referencia. No se simula la fracción inicial ni el cambio de hora estacional.

## Restricciones y objetivo

Pesos no negativos normalizados a suma uno: autoconsumo, economía, conservación. Sea w el peso de conservación, H el SOC máximo de configuración. g=H−w max(0,H−m−0.4). Los máximos de búsqueda son f_c(T)[C_hw−w max(0,C_hw−10)] y análogamente para descarga. Los 10 A son absolutos, no escalados por Q; pendiente generalizar a 0.05 C. Las curvas térmicas son políticas heurísticas, no límites certificados.

Para cada pareja se calculan importación U=sum(G h), exportación X_E=sum(X h), coste K=sum(h(G p_compra−X p_venta)). El valor residual v=max(0,media(p_compra)) ed por defecto (EUR/kWh almacenado). Delta E=E(x_final−x_inicial). K_adj=K−v Delta E. No es un flujo monetario real.

Estrés por intervalo: z=max(0,(x+y)/2−0.6); S=h[z²+((c−d)/Q)²][1+max(0,T−25)/15]+abs(y−x)(0.1+z). Se suma S; no predice SOH ni años de vida.

Referencia de servicio: H_luz=sum(h para P>0), H_osc=n h−H_luz. r_c0=min(10,0.4 Q/max(H_luz,h)) f_c(T); r_d0 análogo con H_osc. r_c=min(r_c0,1000 B ec/V,max(0,g−x)Q/h); r_d=min(r_d0,1000 A/(V ed),max(0,x−m)Q/h) si P<=0, cero si no. R=sum(h[(c−r_c)²+(d−r_d)²]/100); O=sum(h max(0,(x+y)/2−g)²).

Normalizadores: N_A=max(E,sum(A h)); N_E=max(1e−9,E max(abs(precios),v),sum(h[A abs(p_compra)+B abs(p_venta)])); N_B=max(1,n h). Componentes: (U−ed Delta E)/N_A, K_adj/N_E, (sum(S)+R+O)/N_B. J es su suma ponderada. La primera componente acredita energía residual: no equivale a autoconsumo efectivo; puede preferir cargar sin descargar. La referencia de servicio evita que conservación sea simplemente minimizar uso. Las escalas son heurísticas.

## Algoritmo y contrato

Malla entera desde cero hasta floor(límite), paso configurable (1 A por defecto), incluyendo extremo entero. Se descartan parejas que incumplen reserva. Orden de selección: J redondeado a 12 decimales, menor suma C+D, menor C, menor D. Óptimo de la malla, no del continuo. Coste O(n N_C N_D), más cuatro búsquedas de comparación por defecto.

`optimize_static` devuelve schema_version=2, mode=estatico, advisory_only, schedule, charge_limit_a, discharge_limit_a, soc_peak/final/target, physical_soc_max, grid_import_kwh, export_kwh, cost_eur, adjusted_cost_eur, stress_index, tracking_index, soc_excess_index, components, normalization, objective_map (tripletas C,D,J; null si inviable), comparisons, baseline, thermal_curve, explanations. Cada fila incluye SOC inicial/final, corrientes, potencias, precios, coste, estrés y motivo genérico. Baseline conserva el SOC inicial sin intercambio; puede incumplir reserva. Comparaciones pueden terminar con SOC distintos y sus J usan objetivos distintos. No comparar J entre pesos como si fueran una métrica común.

## Android: especificación pendiente de implementar

Mostrar primero los dos límites constantes, después SOC, FV/demanda, precios, corrientes efectivas frente a límites, red, costes netos/ajustados, estrés, mapa de J y alternativas. Curva térmica contiene factores, no amperios; convertir con el límite base correspondiente. No inventar horas fuera del horizonte. Referencia anual astronómica pendiente de integración. Explicaciones deben distinguir cero por ausencia de excedente/déficit, límite o SOC; los motivos actuales son genéricos. El plan semanal y despacho histórico no están acoplados a esta optimización. No hay optimización semanal de corrientes.
