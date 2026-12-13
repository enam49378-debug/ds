# Puente 3DS para PC

## Abrir y jugar

Abre `F:\Seagate\3ds\Puente.exe`. El acceso inicia el HOME original con su código recompilado para Windows, renderizado Vulkan y perfil propio en `HOME`. `citra.exe` en esa misma carpeta es un alias del puente; el Citra original permanece en `Logica\HOME-original\Citra`.

La biblioteca se obtiene de tus archivos locales de `F:\Seagate\Juegos 3ds` al abrir el HOME. Los iconos y banners se leen de esos archivos. Selecciona un título y pulsa Abrir. La primera preparación de cada juego puede tardar varios minutos; las siguientes reutilizan su DLL verificada. Al cerrar el juego, el HOME vuelve a abrirse. Cerrar el HOME termina la sesión completa.

BBS conserva su icono y banner: al abrirlo muestra un aviso porque todavía no tiene un juego asignado.

Para acceder directamente a la lista de archivos y herramientas, ejecuta `Puente.exe --biblioteca`. También admite `Puente.exe --jugar "ruta del juego.3ds"`. La biblioteca permite preparar, probar AOT durante 300 fotogramas y cancelar los procesos de esa sesión.

## Qué ejecuta el PC

La CPU ejecuta funciones recompiladas de ARM a x64. La GPU del PC dibuja mediante Vulkan. Se conservan servicios de compatibilidad de 3DS, traducción de gráficos/audio y un intérprete para instrucciones pendientes. Esto sigue siendo una implementación experimental del entorno de 3DS, no un port independiente de cada juego.

El HOME se lee del archivo local existente bajo `HOME-original`; quien lo ejecuta es `motor\zakuro-home.exe` con la DLL limpia `compilados\HOME-limpio-O1-20261019\0004003000008F02.dll`. Los juegos usan `motor\zakuro-juegos.exe`, la versión oficial cuya ejecución con Mario ya estaba comprobada. Ninguna de estas rutas captura otra ventana.

## Datos y controles

Todo el trabajo nuevo se guarda en F:, dentro de `Logica\Puente-3DS`. HOME usa `HOME\datos`, `HOME\configuracion` y `HOME\registros`; los juegos usan `datos`, `configuracion` y `registros`. Las partidas originales de Citra se mantienen separadas. La biblioteca virtual no altera las ROM originales.

Idioma: español. Renderizado 3D: Vulkan con resolución interna 3×. La presentación conserva los recursos originales del HOME; esta reparación no crea un paquete nuevo de imágenes o fuentes HD.

DualSense: ✕=A, ○=B, △=X, □=Y, L1=L y R1=R. El detector aplica los símbolos PS5 existentes al iniciar si detecta un mando compatible. Se validan sus huellas antes de copiarlos al perfil privado. Las pruebas de recursos no sustituyen una comprobación física del mando.

Teclado: X=A, Z=B, S=X, A=Y, Q=L, W=R, Enter=Start y flechas=cruceta. La pantalla inferior también recibe entrada táctil con el ratón. Esc abre las opciones del motor.

## Límites y diagnóstico

El HOME usa entrada de micrófono silenciosa; esta versión no captura audio del micrófono del PC. Su perfil inicial se importa de la copia local válida del HOME; configurar una consola totalmente vacía aún requiere trabajo.

La validación se centra en el arranque del HOME, sus iconos y Super Mario 3D Land. Otras aplicaciones del sistema, funciones de red y juegos pueden requerir servicios adicionales. Un arranque correcto no garantiza completar todos los niveles. No se inician automáticamente Citra ni el proyector de Minecraft para ocultar fallos.

Consulta `REVISION-ANTIGRAVITY.md` y `HOME\registros` para las pruebas, respaldos y errores. El lanzador guarda un registro propio incluso si falla antes de abrir la ventana. Las comprobaciones no aceptan completar fotogramas sin dibujo ni con errores fatales.

## Código y procedencia

Lanzador: `codigo\Puente.cs`, `codigo\puente.py`, `codigo\iniciar_home.py`. Preparación del perfil y mando: `codigo\preparar_home.py`, `codigo\mando_home.py`. Verificación visual: `codigo\verificar_home.py`; construcción del motor: `codigo\Construir-HOME.ps1`.

Zakuro v0.2.27: revisión `d03127d03eb489eb1cebb0ef48bbc68bf4877dd8`. 3dsrecomp: revisión compatible `c3f21f94ba50d688025febc8974ff348d471b587`. Fuentes y licencias incluidas en `fuentes`. Proyectos originales: https://github.com/fearkov/zakuro y https://github.com/fearkov/3dsrecomp.
