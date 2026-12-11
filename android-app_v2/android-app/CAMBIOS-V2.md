# Android V2 — 0.3.0 (código fuente)

- Pestaña Batería: cuatro estrategias, pesos personalizados con triángulo pulsable y entrada numérica, SOC actual/mínimo y temperatura; curva SOC, tabla horaria, coste, importación/exportación e índice de estrés.
- Python V2 se copia sin modificaciones desde `../battery/`; el adaptador invoca `optimize_battery` o `autonomous`. No se usa el antiguo cálculo JS para V2. El modelo de referencia Deye SE-G5.1 Pro-B y SUN-6K-SG05LP1-EU-AM2-P se comprueba explícitamente. No hay control Modbus.
- El balance diario se conserva localmente, asociado a la configuración; cambiar pesos/SOC/temperatura en Batería no llama a las APIs. Datos de demostración se identifican y no se guardan como datos reales. Caché Python AEMET/ESIOS persistida en localStorage (hasta 21 archivos; sujeta a cuota del WebView). PVGIS nativo se reutiliza en memoria durante la sesión; puede consultar de nuevo al reiniciar. No se garantiza aislamiento total de red del plan general.
- Modo autónomo usa hora y zona del teléfono, coordenadas configuradas/cacheadas, sin previsión ni precios. Requiere Pyodide disponible; empaquetar localmente para arranque sin red. No incluye gráfica anual de la versión anterior; queda pendiente reincorporarla usando la referencia Python.
- Separación inferior de 28 px o safe-area si mayor, pendiente comprobación en dispositivo.

## Construcción

Desde `android-app/`:

```bash
chmod +x scripts/*.sh
make test
export ANDROID_HOME="$HOME/Android/Sdk"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export PATH="$PATH:$ANDROID_HOME/platform-tools"
make vendor-pyodide
make android
```

Ajustar ruta SDK si difiere. Requiere JDK, SDK, npm y acceso a dependencias durante construcción. El script copia el APK debug a `android-app/installation/app-solerV2.apk`. No se incluye APK precompilado ni instalador .deb. El identificador de aplicación se conserva; la actualización sobre un APK anterior requiere firma compatible. Verificar versión Gradle/Capacitor y permisos en el dispositivo.

## Validación

41 pruebas Python del adaptador (incluye demo con motor real y cinco ponderaciones, y autónomo), 29 pruebas JS existentes y 5 comprobaciones JS V2. Motor raíz: 18 unitarias, 66 combinaciones, 36 térmicas, 102 balances. Pruebas ejecutadas en host; no equivalen a ejecución en WebView. Pendientes: compilación APK, pruebas Pyodide/Capacitor en dispositivo, persistencia tras reinicio y cuota de almacenamiento, conectividad real, comprobación visual de barra inferior y uso sin red con runtime vendorizado. Las credenciales se guardan en localStorage según arquitectura anterior, no en Keystore. El plan general conserva el despacho histórico; la pestaña Batería muestra la nueva optimización V2. No es una certificación de seguridad ni de vida útil.
