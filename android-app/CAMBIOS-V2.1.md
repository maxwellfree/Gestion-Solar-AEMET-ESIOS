# Android V2.1

Motor Python V2.1 intacto; modo estático predeterminado en UI, dinámico opcional, autónomo preservado. El adaptador pasa capacidad total, SOC, temperatura y previsiones del día. Gráficas SVG sin librería adicional; referencia anual calculada en Python para el día 15 de cada mes, ventana 40%, límite 10 A absoluto, sin corrección térmica. El mapa muestra J para la malla de corrientes. El modo dinámico no ofrece mapa ni comparación estática. Se invalidan resultados al editar parámetros. Ajustes de contraste y margen superior; pendientes de verificar en teléfono.

## Compilar
Desde android-app: `make test`, `make vendor-pyodide`, `make android`. APK: `installation/app-solerV2.1.apk`. Requiere SDK/JDK y acceso npm/Gradle. No se incluye APK ni credenciales. En entorno de desarrollo: 42 pruebas Python, smoke, 29 JS previas, 5 V2 y 14 comprobaciones de gráficas. Manifest Python generado; descarga npm bloqueada en entorno, compilación APK no realizada.

## Limitaciones
Sin control directo del inversor; no garantiza SOC objetivo. Mismo motor validado: fracción de hora inicial, escalado 0.05 C y criterio autoconsumo pendientes. Plan semanal no acoplado. Referencia anual ideal no es previsión meteorológica. No se ha medido rendimiento en Pyodide móvil. La app conserva el identificador de paquete; actualización sobre APK previo depende de firma. No desinstalar sin guardar ajustes.
