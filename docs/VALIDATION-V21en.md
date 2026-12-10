# V2.1 validation — 10 December 2026

Source: user-provided validacion_.zip, eight static cached runs (13:00–24:00) and one legacy 24-hour integrated run. Companion CSV transcribes rounded outputs. No tests.txt was included. Development host rerun: 24/24 unit tests (6 static), 66/66 dynamic weight cases, 36/36 dynamic thermal cases, 102/102 dynamic balances, simulated cache OK (7.86 s). These are not exhaustive static tests.

Weekly service plan: 10–16 December, solar indices 1,1,1,1,1,0.60,0.52; confidence high, high, medium, medium, low, low, low. Tasks and DHW advice generated. Electric DHW appears both as a task and conditional backup; not an unconditional command. Joint task feasibility and coupling to demand are unverified.

Legacy dispatch: demand 21.38 kWh, charge 4.31 kWh, discharge 5.35 kWh, import 12.88 kWh, export 12.36 kWh, net cost EUR 1.762, final/minimum SOC 40%, maximum 80%. Initial SOC refers to midnight; this is not static dispatch and cannot be directly compared with a partial horizon.

Static conservation 8/10 A, peak 75%, final 50.1%; economy 52/45 A, peak 100%, final 35%; self-consumption 20/0 A, peak/final 100%; balanced 11/10 A, peak 82.4%, final 57.5%. Conservation proxy is 87.9% lower than economy, not measured aging. Self-consumption illustrates residual credit. Initial SOC 35,55,75,95% yields charge limits 10,8,0,0 A and discharge 10 A throughout. This verifies response in these cases, not universal monotonicity.

Pending: expanded static weight/thermal validation, 0.05 C scaling, partial initial interval, Deye telemetry comparison, self-consumption criterion review, Android testing and full network isolation (auxiliary PVGIS/geolocation). No definitive physical or weather accuracy claim.
