# Revisión de los cambios de Antigravity — 19 de octubre de 2026

La versión recibida del HOME completaba 300 fotogramas sin dibujar nada. Su registro contenía 6.534 llamadas para reiniciar el propio HOME y mensajes de éxito escritos por parches en la DLL. Un contador de ejecución nativa, por sí solo, no confirmaba que el menú funcionara.

Se conservó una copia del motor, el lanzador, la configuración y el código anterior en `respaldos\revision-antigravity-20261019-140652`.

## Correcciones

- Se restauró la salida real de los procesos y el comportamiento de creación y cambio de nombre de archivos: un archivo existente no se trunca ni se elimina para forzar éxito.
- Se quitaron las escrituras en direcciones fijas de la RAM y las notificaciones ficticias del botón HOME.
- Se corrigió la lectura y escritura de configuración, incluido el orden de los parámetros, su tamaño máximo y su persistencia local.
- Se retiró una tabla de títulos ficticia que respondía a los comandos equivocados. Los servicios no implementados vuelven a identificarse en los registros.
- Se conservaron las lecturas de recursos reales de NAND y se eliminaron los iconos vacíos inventados como respuesta a archivos ausentes.
- Se añadió la creación del archivo de guardado del sistema que el HOME solicita al iniciar.
- Se comprueba la presencia real del cartucho y el contenido que el propio motor tiene cargado.
- El puente de juegos usa de nuevo el motor original cuya huella coincidía con la versión ya validada. Las pruebas del HOME usan otro perfil.
- La prueba del puente ya no considera correcto completar muchos fotogramas sin operaciones de dibujo y detecta los errores fatales de la sesión.

## Comprobaciones

Super Mario 3D Land volvió a completar 600 fotogramas con AOT y Vulkan, usando 0,01 % de instrucciones interpretadas. Registro: `HOME\registros\revision-regresion-Mario.log`.

El HOME original sin la DLL alterada llegó a dibujar; permitió identificar una operación de guardado del sistema ausente y posteriormente una comprobación de contenido que también necesita soporte. Los resultados finales se añadirán después de probar el motor y la DLL limpia.

El trabajo nuevo se guarda en F:. El archivo original del HOME y las partidas de Citra no se modifican.

Las cuatro regresiones de configuración, memoria, archivos y salida del proceso ya pasaron. Registro: `HOME/registros/revision-regresiones.log`. Se identificó además que el supervisor del acceso citra.exe abría Citra y podía lanzar el proyector de Minecraft desde BBS; esa ruta se está revisando por separado.

## Integración del HOME original

Se regeneró la DLL desde el archivo original, sin modificar el C generado para suprimir errores. El HOME básico pasó 600 fotogramas; la integración de catálogo pasó 1.200 fotogramas con 169.611 operaciones de dibujo y 0,04 % de instrucciones interpretadas, sin errores fatales (`revision-HOME-catalogo-v6.log`). Se exportaron sus dos framebuffers para comprobar que el menú realmente se dibuja.

La biblioteca usa IDs, versiones, iconos y banners leídos de los archivos locales. La respuesta de AM respeta el orden de los parámetros y el tamaño de sus estructuras. Se corrigió la consulta de permisos de contenido y se añadió la disponibilidad de la base virtual de títulos. Se mantienen los errores reales para archivos o títulos ausentes.

La selección se comunica mediante las llamadas APT del propio HOME y un archivo de intercambio con un ID validado. El lanzador solo acepta IDs de su catálogo y espera a que termine el juego antes de reabrir HOME. La prueba aislada confirmó tanto la selección válida como el rechazo de un ID desconocido, además de las cuatro regresiones anteriores: seis comprobaciones correctas (`revision-regresiones-v7.log`).

El detector de PS5 solo consulta dispositivos y trabaja sobre copias privadas de los recursos aprobados. Se verificó la aplicación y retirada de los símbolos; la detección real del 19 de octubre no encontró un DualSense conectado. Los recursos originales de Citra permanecen sin cambios.

La prueba visual final del catálogo y la instalación de accesos se documentan en `HOME/registros/validacion-final.json` e `instalacion-home.json` cuando terminan correctamente.

El catálogo ya se ve con los cinco juegos y BBS; se comprobaron los banners de New Super Mario Bros. 2 y Super Mario 3D Land a partir del framebuffer del HOME original (`revision-HOME-catalogo-v11.log`). La selección táctil también se confirmó visualmente. Se corrigió además GetAppletInfo/IsRegistered para dejar de anunciar una aplicación suspendida inexistente.

Se probó retirar la caché del perfil: el proceso no produjo una imagen útil. Por eso esta versión inicializa y repara sus archivos de caché a partir del perfil local válido, sobre copias. La configuración inicial de una consola totalmente vacía todavía no está resuelta; no se presenta esa prueba como correcta. El verificador ahora rechaza explícitamente las capturas monocromáticas.

Los registros de títulos del puente corresponden a archivos locales realmente presentes. La lista de registros para HOME no genera tickets, firmas ni claves de Nintendo.

La ruta táctil HOME → Super Mario 3D Land produjo el ID exacto `0004000000053F00` (`revision-HOME-mario-confirmacion-v12.log`). Se ejecutó ese mismo archivo mediante el backend real: 300 fotogramas, 11.642 operaciones de dibujo, Vulkan y 0,01 % de instrucciones interpretadas (`recorrido-Mario.log`).

Se corrigió también PTM: GetShellState usa el comando 0x0006; 0x0005 consulta alimentación. El servicio devuelve tapa abierta, batería llena y estado de carga coherente en las consultas correspondientes.

Se comprobó en las trazas que el HOME consulta PTMSYSM 0x0811, no solo 0x0006. Se implementó su respuesta de tapa abierta y las respuestas inicializadas de GetSoftwareClosedFlag/ClearSoftwareClosedFlag (0x080F/0x0810), según la tabla y el comportamiento documentados en el [módulo PTM de Azahar](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/ptm/ptm_sysm.cpp). La comprobación funcional se realiza con pulsaciones A sin entrada táctil.

La prueba sin entrada tras la transición detectó otro bloqueo real: el hilo principal recorría un anillo de muestras de micrófono cuyo estado no existía, porque MIC devolvía éxito sin mapear la memoria. Se añadió un servicio MIC con validación del bloque compartido, estado de muestreo, cursor acotado y entrada silenciosa. No se abre el micrófono del PC. Referencias del protocolo: [Azahar MIC](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/mic/mic_u.cpp) y [libctru MIC](https://github.com/devkitPro/libctru/blob/master/libctru/source/services/mic.c). Se añadió una regresión con una página contigua de control para detectar escrituras fuera del búfer.

## Resultado instalado

La versión v15 pasó las siete regresiones (`revision-regresiones-v15.log`). El HOME sin entrada completó 1.200 fotogramas, 239.319 dibujos y 0,03 % de instrucciones interpretadas. Se revisaron las capturas de sus dos pantallas: aparecen los cinco juegos y BBS, con los banners originales.

La prueba de A, sin ratón, solicitó el ID correcto de Super Mario 3D Land en el fotograma 391. Ese archivo completó 300 fotogramas con el backend de juegos, Vulkan y 0,01 % de instrucciones interpretadas. El HOME volvió a dibujar otros 1.200 fotogramas usando el mismo perfil, sin restaurar archivos de prueba entre ambas aperturas (`revision-HOME-reabrir-v15.log`).

Se instalaron el nuevo Puente.exe, el alias citra.exe, los dos accesos BAT y el supervisor de compatibilidad. El supervisor ahora solo inicia el puente; BBS muestra su aviso de programa sin juego. El original de Citra permanece en su carpeta. La instalación verificó las huellas de las entradas anteriores y guardó copias antes de escribir.

Respaldo de la instalación: `F:\Seagate\3ds\Logica\Puente-3DS\respaldos\instalacion-HOME-20261019-192747`. Informe con huellas, capturas y límites: `HOME/registros/validacion-final.json`. El mando físico y la escucha del audio requieren confirmación del usuario; el detector no encontró un DualSense durante esta revisión.
