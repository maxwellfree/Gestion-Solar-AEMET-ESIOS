> V2.1: see [static model](STATIC-V21en.md), [operation](OPERATION-V21.md) and [validation](VALIDATION-V21en.md). This chapter describes earlier or legacy behavior.

# Battery engine V2: model, algorithm and operation

[Español](BATTERY.md) · [V2 validation](VALIDATION-V2en.md) · [Operation and cache](OPERATION-V2en.md)

**Status: 10 December 2026.** Specification of the consolidated Python implementation, not the future Android V2. `battery/` is advisory only: it neither writes inverter registers nor predicts service life. The legacy `dispatch.py` remains available when `--bateria-modo` is not selected.

## 1. Objectives and variables

Preserving functional storage availability differs from maximizing economic return or lifetime energy throughput. Nonnegative normalized weights $w_A+w_E+w_B=1$ represent self-consumption, economy and preservation. Pure modes are triangle vertices; balanced uses exactly one third each (display rounds to 33%). Weights also change constraints, so this is not a Pareto frontier over a single fixed feasible set.

Reference bank: two 5.12 kWh modules, 51.2 V, 200 Ah. $Q$ in Ah, $V$ in V, $E=QV/1000$ in kWh, fractional SOC $s$, time step $\Delta t$ in hours. CLI uses one-hour steps and SOC spacing 0.005. Entered temperature is a battery-temperature approximation, not necessarily cell temperature.

## 2. Balance and constraints

For transition $x\to y$:

```math
P_c=E\max(y-x,0)/\Delta t,\quad P_d=E\max(x-y,0)/\Delta t
```
```math
I_c=1000P_c/V,\quad I_d=1000P_d/V,\quad y=x+(I_c-I_d)\Delta t/Q
```

For AC PV generation $G$, demand $L$, deficit $a=\max(L-G,0)$ and surplus $b=\max(G-L,0)$, require $P_c/\eta_c\le b$ and $\eta_dP_d\le a$. No grid charging, battery export or simultaneous charging/discharging. Adapter uses $\eta_c=\eta_d=\sqrt{\eta_{cycle}}$.

```math
M=a-\eta_dP_d,\quad X=b-P_c/\eta_c,\quad G+M+\eta_dP_d=L+X+P_c/\eta_c
```

Import $M$ and export $X$ are clipped at zero for rounding errors. Interval cost $C=\Delta t(Mp_{buy}-Xp_{sell})$ in euros is not a complete electricity bill.

Configured current ceilings $c_0,d_0$ are the minimum of battery preferences and inverter maxima. The code applies:

```math
s_h=s_{max}-w_B\max(0,s_{max}-s_{min}-0.4)
```
```math
c=g_c(T)[c_0-w_B\max(0,c_0-10)],\quad d=g_d(T)[d_0-w_B\max(0,d_0-10)]
```

10 A refers to the whole bank. Final SOC must meet the specified minimum reserve (default $s_{min}$); infeasibility raises an error. Initial measured SOC is not clipped: transitions outside the window must not worsen the deviation. The upper target is not an enforced inverter setting. Pure preservation forbids discharge when $G>0$.

### Thermal factors

Piecewise linear interpolation with constant endpoints; dimensionless heuristic factors, not certified manufacturer limits.

| T (°C) | $g_c$ | $g_d$ |
|---:|---:|---:|
| -20 | 0 | 0 |
| -10 | 0 | 0.25 |
| 0 | 0 | 0.5 |
| 5 | 0.25 | 0.75 |
| 10 | 0.5 | 1 |
| 15–30 | 1 | 1 |
| 35 | 0.5 | 0.75 |
| 40 | 0 | 0.5 |
| 45 | 0 | 0 |

BMS, manufacturer, actual cell temperature and emergency reserve take precedence. The table does not guarantee safety.

## 3. Implemented objective

Let $m=(x+y)/2$, $I=I_c-I_d$ and $z=\max(0,m-0.6)$. The `degradation.py` stress proxy is:

```math
D=\Delta t[z^2+(|I|/Q)^2][1+\max(0,T-25)/15]+|y-x|(0.1+z)
```

This is a heuristic index with fixed numerical units (hours, amperes, Ah and °C), not a calibrated capacity-fade model. Reference tracking prevents preservation from simply leaving the battery unused. With $H_+=\Delta t\#\{G>0\}$ and $H_0=\Delta t\#\{G\le0\}$:

```math
r_c=\min(c,0.4Q/\max(H_+,\Delta t)),\quad r_d=\min(d,0.4Q/\max(H_0,\Delta t))
```

Local references are $R_c=\min(r_c,1000b\eta_c/V,Q\max(0,s_h-x)/\Delta t)$ and $R_d=\min(r_d,1000a/(V\eta_d),Q\max(0,x-s_{min})/\Delta t)$ when $G\le0$; otherwise $R_d=0$.

```math
F=\Delta t[(I_c-R_c)^2+(I_d-R_d)^2]/\max(10,r_c,r_d)^2
```

Normalizers ($\epsilon=10^{-9}$): $N_A=\max(E,\sum a\Delta t,\epsilon)$; $N_E=\max(\epsilon,\sum(a|p_{buy}|+b|p_{sell}|)\Delta t,E\max|p|)$, maximum over both price arrays; $N_B=\max(1,n\Delta t)$.

```math
J=\sum_k[w_A M_k\Delta t/N_A+w_E C_k/N_E+w_B(D_k+F_k)/N_B]
```

`stress_index` sums $D$ only, not $D+F$. Self-consumption mode minimizes imports, not explicitly a PV self-consumption ratio. Objectives do not share a monetary interpretation.

## 4. Dynamic programming

The SOC grid includes exact initial SOC, reserve and bounds in addition to regularly spaced states. Each reachable state is tested against every destination, rejecting infeasible transitions. Bellman recurrence: $B_{k+1}(y)=\min_x[B_k(x)+\ell_k(x,y)]$, initialized with $B_0(s_0)=0$ and infinity elsewhere. The minimum feasible terminal cost is selected and predecessors reconstruct the schedule. Upper time complexity $O(nm^2)$ for $m$ states; predecessor storage $O(nm)$. Ties follow traversal order and tolerance $10^{-12}$, not a secondary current penalty.

For 200 Ah and one hour, regular spacing 0.005 corresponds to 1 A; added states may yield fractional currents. At five minutes it would be 12 A, requiring reconsideration before high-frequency control. Discrete optimality under model assumptions is not continuous optimality or a lifetime guarantee. Terminal reserve is an inequality, not equality or a residual energy value.

## 5. Autonomous mode

`astronomy.py` uses harmonic approximations for declination and equation of time. Ideal day length $H_d=24\arccos(\operatorname{clip}(-\tan\varphi\tan\delta,-1,1))/\pi$, night $24-H_d$. Longitude and local UTC offset locate solar noon. Refraction, shadows and topographic horizon are excluded.

`autonomous.py` uses current SOC, temperature, date, coordinates and remaining phase duration $h$. Pure preservation ceilings apply. Day: $I_c=\lfloor\min(c,Q\max(0,s_h-s)/h)\rfloor$, zero discharge. Night: $I_d=\lfloor\min(d,Q\max(0,s-\max(s_{min},s_{reserve}))/h)\rfloor$, zero charge. Division by zero is guarded. These are instantaneous advisory ceilings, not an energy forecast or guaranteed daily trajectory. Across midnight the next sunrise is approximated using today's geometry. The separate `conservation_reference` retains the ideal dawn-to-dawn reference.

## 6. Scope and future work

No automatic control, calibrated electrochemical aging model, SOH estimation, robust uncertainty optimization or enforced physical SOC ceiling. Experimental validation requires current, voltage, SOC, BMS temperature, energy and SOH measurements. Compare strategies with common terminal SOC or value residual energy. Future Android must reuse the engine and distinguish predictive schedules from autonomous ceilings. MicroPython and RS485 control remain pending.

Starting references inherited from the earlier review (not individually reverified here): Naumann et al., https://doi.org/10.1016/j.est.2018.01.019 and https://doi.org/10.1016/j.jpowsour.2019.227666; Schimpe et al., https://doi.org/10.1149/2.1181714jes; Zsoldos et al., https://doi.org/10.1149/1945-7111/ad6cbd. They do not establish the proxy coefficients or an optimal Deye SOC window.
