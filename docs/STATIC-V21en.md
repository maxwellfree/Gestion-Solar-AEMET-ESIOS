# V2.1 static engine — implemented specification

`battery/static.py` adds a discrete search for two constant DC current limits for manual inverter configuration. The dynamic V2 solver remains unchanged. This is a PV-first approximation, without grid charging or battery export, not a validated Deye firmware model.

For N identical parallel modules, Q=N Q_unit (Ah), nominal voltage V (V), E=QV/1000 (kWh). For each interval h (hours), PV P and demand L (kW), surplus B=max(P−L,0), deficit A=max(L−P,0), SOC x, efficiencies ec,ed, limits C,D:

```
c=min(C,1000 B ec/V,max(0,M−x)Q/h)
d=min(D,1000 A/(V ed),max(0,x−m)Q/h)
y=x+h(c−d)/Q
G=max(0,A−d V ed/1000)
X=max(0,B−c V/(1000 ec))
```

M is assumed physical maximum (default 1), m minimum. Conservation target g is not a physical cutoff. Terminal reserve requires final SOC >= reserve. SOC is assumed at the next full hour; `--desde-medianoche` instead starts at midnight. Partial initial intervals and DST are not modeled.

Normalize nonnegative weights to sum one. With conservation weight w and configured SOC ceiling H, g=H−w max(0,H−m−0.4). Search caps are thermal factor times [hardware cap−w max(0,hardware cap−10)] for each direction. The 10 A reference is absolute; capacity scaling to 0.05 C is pending. Thermal factors are heuristic policies, not manufacturer-certified limits.

Import U=sum(G h), export=sum(X h), net cost K=sum(h(G buy−X sell)). Residual value v=max(0,mean(buy)) ed by default; Delta E=E(final SOC−initial SOC); adjusted cost K−v Delta E is not actual cash flow.

Per-step stress S=h[z²+((c−d)/Q)²][1+max(0,T−25)/15]+abs(y−x)(0.1+z), z=max(0,(x+y)/2−0.6). This proxy does not predict lifetime or SOH. Reference currents: daylight duration H_l=sum(h where P>0), darkness H_d=n h−H_l; r_c0=min(10,0.4 Q/max(H_l,h)) f_c(T), r_d0 similarly for darkness. r_c=min(r_c0,1000 B ec/V,max(0,g−x)Q/h); r_d=min(r_d0,1000 A/(V ed),max(0,x−m)Q/h) when P<=0, else zero. R=sum(h[(c−r_c)²+(d−r_d)²]/100); O=sum(h max(0,(x+y)/2−g)²).

Normalizers N_A=max(E,sum(A h)), N_E=max(1e−9,E max(abs(prices),v),sum(h[A abs(buy)+B abs(sell)])), N_B=max(1,n h). Objective components: (U−ed Delta E)/N_A, (K−v Delta E)/N_E, (sum(S)+R+O)/N_B. J is their weighted sum. Residual energy credit can favor charging without discharge; this is not strict same-day self-consumption. Service tracking avoids trivial idling; normalization is heuristic.

Integer grid from zero to floor(cap), default step 1 A, including integer endpoint. Reject terminal reserve violations. Tie order: J rounded to 12 decimals, C+D, C, D. Grid optimum only. Complexity O(n N_C N_D), plus four preset searches by default.

JSON schema_version=2, mode=estatico, advisory_only; schedule contains SOC, actual predicted currents, PV/load/grid powers, prices, cost, stress and generic reason. Outputs include constant limits, SOC peak/final/target, physical maximum, import/export, net/adjusted cost, stress/tracking/excess indices, objective components and normalizers, objective_map triples C,D,J (null if infeasible), comparisons, baseline, thermal_curve factors, explanations. Baseline idles and may violate reserve. Presets can end at different SOC; their objective values are not directly comparable across weights.

Android integration pending: display constant settings first; plot SOC, PV/load, prices, actual currents vs limits, grid exchanges, costs and stress, objective map and alternatives. Thermal curve is factors, not amperes. Annual astronomical reference remains pending. Explanations must be grounded in computed results; current reason strings are generic. Weekly service recommendations and legacy dispatch remain separate, not a joint weekly battery optimization.
