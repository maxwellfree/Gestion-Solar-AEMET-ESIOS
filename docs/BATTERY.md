> V2.1: véase [modelo estático](STATIC-V21.md), [uso](OPERATION-V21.md) y [validación](VALIDATION-V21.md). Este capítulo describe comportamiento anterior o histórico.

# Motor de baterías V2: modelo, algoritmo y operación

[English](BATTERYen.md) · [Validación V2](VALIDATION-V2.md) · [Operación y caché](OPERATION-V2.md)

**Estado: 10 de diciembre de 2026.** Especificación del código Python consolidado, no del futuro Android V2. El motor `battery/` es asesor: no escribe registros del inversor ni estima años de vida. El despacho histórico `dispatch.py` sigue disponible cuando no se selecciona `--bateria-modo`.

## 1. Objetivo y variables

Preservar la disponibilidad funcional del almacenamiento es distinto de maximizar el rendimiento económico o la energía acumulada durante la vida. El modelo permite ponderar autoconsumo, economía y conservación mediante pesos no negativos normalizados $w_A+w_E+w_B=1$. Los modos puros son los vértices del triángulo; equilibrado usa exactamente 1/3 en cada eje (la presentación redondea a 33 %). Los pesos también modifican restricciones, por lo que no se trata de una frontera de Pareto de un único conjunto factible fijo.

Banco de referencia: dos módulos de 5,12 kWh, 51,2 V, 200 Ah. $Q$ en Ah, $V$ en V, $E=QV/1000$ en kWh, SOC $s$ como fracción, $\Delta t$ en horas. El paso CLI es una hora y la malla SOC es 0,005. La temperatura introducida es una aproximación a la temperatura de batería, no necesariamente la de las celdas.

## 2. Balance y restricciones

Para transición $x\to y$:

```math
P_c=E\max(y-x,0)/\Delta t,\quad P_d=E\max(x-y,0)/\Delta t
```
```math
I_c=1000P_c/V,\quad I_d=1000P_d/V,\quad y=x+(I_c-I_d)\Delta t/Q
```

Con generación $G$, demanda $L$ (kW AC), déficit $a=\max(L-G,0)$ y excedente $b=\max(G-L,0)$, se exige $P_c/\eta_c\le b$ y $\eta_d P_d\le a$. Así no se carga desde red ni se exporta energía de batería. La transición excluye carga y descarga simultáneas. El adaptador usa $\eta_c=\eta_d=\sqrt{\eta_{ciclo}}$.

```math
M=a-\eta_dP_d,\quad X=b-P_c/\eta_c,\quad G+M+\eta_dP_d=L+X+P_c/\eta_c
```

Importación $M$ y exportación $X$ se truncan a cero ante errores de redondeo. Coste del intervalo $C=\Delta t(Mp_{compra}-Xp_{venta})$ en euros. No es una factura completa ni incluye todos los términos contractuales.

Con límites configurados $c_0,d_0$ (mínimo entre preferencia de batería y máximo del inversor), el código aplica:

```math
s_h=s_{max}-w_B\max(0,s_{max}-s_{min}-0.4)
```
```math
c=g_c(T)[c_0-w_B\max(0,c_0-10)],\quad d=g_d(T)[d_0-w_B\max(0,d_0-10)]
```

El límite de 10 A corresponde al banco completo, no a cada módulo. El SOC final debe alcanzar al menos la reserva indicada (por defecto $s_{min}$); si es inviable se informa de error. El SOC inicial medido no se recorta: si está fuera de ventana, se permiten transiciones que no agraven esa desviación. El techo es de planificación, no una consigna física garantizada. En conservación pura se prohíbe descargar cuando $G>0$.

### Factores térmicos

Interpolación lineal, saturada en los extremos; factores adimensionales, no límites certificados del fabricante.

| T (°C) | $g_c$ | $g_d$ |
|---:|---:|---:|
| -20 | 0 | 0 |
| -10 | 0 | 0,25 |
| 0 | 0 | 0,5 |
| 5 | 0,25 | 0,75 |
| 10 | 0,5 | 1 |
| 15–30 | 1 | 1 |
| 35 | 0,5 | 0,75 |
| 40 | 0 | 0,5 |
| 45 | 0 | 0 |

BMS, fabricante, temperatura real de celda y reserva de emergencia prevalecen. No se garantiza seguridad por usar esta tabla.

## 3. Función objetivo implementada

Sea $m=(x+y)/2$, $I=I_c-I_d$ y $z=\max(0,m-0.6)$. El proxy de estrés de `degradation.py` es:

```math
D=\Delta t[z^2+(|I|/Q)^2][1+\max(0,T-25)/15]+|y-x|(0.1+z)
```

Es un índice heurístico con unidades numéricas fijadas (horas, amperios, Ah y °C), no un modelo calibrado de pérdida de capacidad. El término de seguimiento evita que conservación se reduzca simplemente a no utilizar la batería. Con $H_+=\Delta t\#\{G>0\}$, $H_0=\Delta t\#\{G\le0\}$:

```math
r_c=\min(c,0.4Q/\max(H_+,\Delta t)),\quad r_d=\min(d,0.4Q/\max(H_0,\Delta t))
```

Las referencias locales son $R_c=\min(r_c,1000b\eta_c/V,Q\max(0,s_h-x)/\Delta t)$ y $R_d=\min(r_d,1000a/(V\eta_d),Q\max(0,x-s_{min})/\Delta t)$ cuando $G\le0$; en otro caso $R_d=0$.

```math
F=\Delta t[(I_c-R_c)^2+(I_d-R_d)^2]/\max(10,r_c,r_d)^2
```

Normalizadores (con $\epsilon=10^{-9}$): $N_A=\max(E,\sum a\Delta t,\epsilon)$; $N_E=\max(\epsilon,\sum(a|p_{compra}|+b|p_{venta}|)\Delta t,E\max|p|)$, donde el máximo incluye ambos vectores de precios; $N_B=\max(1,n\Delta t)$.

```math
J=\sum_k[w_A M_k\Delta t/N_A+w_E C_k/N_E+w_B(D_k+F_k)/N_B]
```

El campo `stress_index` suma únicamente $D$, no $D+F$. El objetivo de autoconsumo minimiza importación, no maximiza explícitamente una razón de autoconsumo FV. Los objetivos no tienen interpretación monetaria común.

## 4. Programación dinámica

Se construye la malla de SOC entre mínimo y techo, incluyendo exactamente SOC inicial, reserva y extremos. Para cada estado alcanzable se enumeran transiciones a todos los estados, descartando las no factibles. Recurrencia de Bellman: $B_{k+1}(y)=\min_x[B_k(x)+\ell_k(x,y)]$, con $B_0(s_0)=0$ y resto infinito. Se elige el menor coste final entre estados que cumplen la reserva y se reconstruye la trayectoria mediante predecesores. Complejidad superior $O(nm^2)$ para $m$ estados; memoria de predecesores $O(nm)$. Empates se resuelven por orden de recorrido y tolerancia de $10^{-12}$, no por una penalización secundaria de corriente.

Para 200 Ah y una hora, el paso regular de 0,005 corresponde a 1 A; estados añadidos pueden producir corrientes fraccionarias. A cinco minutos serían 12 A, de modo que no debe trasladarse sin revisión a control de alta frecuencia. Optimalidad discreta bajo las hipótesis del modelo, no óptimo continuo ni garantía de vida útil. La reserva terminal es una desigualdad, no igualdad ni valor residual de energía.

## 5. Modo autónomo

`astronomy.py` calcula declinación y ecuación del tiempo mediante aproximaciones armónicas. Duración ideal $H_d=24\arccos(\operatorname{clip}(-\tan\varphi\tan\delta,-1,1))/\pi$, noche $24-H_d$. Longitud y desfase UTC local sitúan el mediodía solar. No se incluyen refracción, sombras ni horizonte topográfico.

`autonomous.py` usa SOC actual, temperatura, fecha, coordenadas y horas restantes $h$ de la fase actual. Aplica límites de conservación pura. De día recomienda $I_c=\lfloor\min(c,Q\max(0,s_h-s)/h)\rfloor$, descarga cero; de noche $I_d=\lfloor\min(d,Q\max(0,s-\max(s_{min},s_{reserva}))/h)\rfloor$, carga cero. Se protege la división por cero. Es una recomendación instantánea de límites, no una previsión de energía ni una trayectoria diaria garantizada. La noche que cruza medianoche aproxima el siguiente amanecer con la geometría del día actual. El modo `conservation_reference` separado conserva la referencia ideal amanecer–amanecer.

## 6. Alcance y trabajo futuro

No hay control automático, modelo electroquímico calibrado, estimación SOH, optimización robusta ante incertidumbre ni garantía de SOC máximo real. Se requiere validación experimental de corriente, tensión, SOC, temperatura BMS, energía y SOH; comparar estrategias con SOC terminal común o valorar la energía residual. La futura interfaz Android debe reutilizar el motor y distinguir claramente los resultados predictivos de los límites autónomos. MicroPython y control RS485 quedan pendientes.

Referencias de partida heredadas de la revisión anterior (no reverificadas aquí): Naumann et al., https://doi.org/10.1016/j.est.2018.01.019 y https://doi.org/10.1016/j.jpowsour.2019.227666; Schimpe et al., https://doi.org/10.1149/2.1181714jes; Zsoldos et al., https://doi.org/10.1149/1945-7111/ad6cbd. No justifican por sí solas los coeficientes del proxy ni una ventana óptima para Deye.
