# Conservación de baterías — 0.2.0
Nueva pestaña de recomendaciones manuales, independiente del motor Python. Temperatura interior, SOC mínimo (35% inicial), SOC real opcional, ventana de 40 puntos, fecha y coordenadas de instalación, gráficos diario y anual. Techo conjunto de 10 A, reducción térmica heurística, redondeo hacia abajo. No controla el inversor. No garantiza SOC máximo. Las coordenadas explícitas de Ajustes tienen prioridad; se reutilizan las resueltas por PVGIS cuando estén disponibles. La zona horaria del teléfono debe coincidir con la instalación. 

## Compilación
Sustituir la carpeta android-app del repositorio original por esta versión (conservar el motor Python de la carpeta superior y, si existe, el proyecto Android y sus claves de firma). Ejecutar `npm test` y `make android` con Android SDK, JDK compatible y dependencias disponibles. El script original produce un APK debug; para actualizar una instalación existente se requiere la misma identidad y firma, y versionCode adecuado. No se ha modificado la configuración de firma.

## Verificación
24 pruebas JS originales correctas (fixture real ausente), más 4260 escenarios de batería y casos específicos. Compilación intentada: falta config.py del motor externo, además no se dispone del SDK Android. No se ha probado en dispositivo ni generado APK. No se ha cambiado el motor ni las funcionalidades existentes intencionadamente.
