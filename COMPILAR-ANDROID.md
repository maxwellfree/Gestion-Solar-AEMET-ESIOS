# Gestión Solar Predictiva 0.2.0 — proyecto integrado

Se ha combinado el motor Python del ZIP original con android-app 0.2.0. El módulo cache.py no está presente en el motor suministrado y el adaptador lo trata como opcional; el empaquetador ahora permite omitirlo. No se ha inventado un módulo sustituto.

## Compilar en Linux
Instalar Node.js/npm, JDK compatible con la versión de Capacitor y Android SDK (Android Studio), configurar ANDROID_HOME y disponer de conexión a Internet para npm y Gradle. Desde este directorio:

```sh
cd android-app
make test
make android
```

Consultar scripts/build_android.sh para la ruta del APK. Para funcionamiento sin CDN, consultar también make vendor-pyodide y DEVELOPMENT.md. Si se actualiza una instalación existente, Android exige la misma firma; no desinstalar sin guardar la configuración y credenciales necesarias.

## Validación
39 pruebas Python y 29 JavaScript superadas, además de la prueba de humo sin red. El empaquetado del motor y el manifiesto se generaron correctamente. La compilación APK no pudo completarse: npm no resuelve registry.npmjs.org y no hay Android SDK instalado. No se ha probado en un teléfono ni con servicios externos reales.
