# Cambios de Puente 3DS — 17 de octubre de 2026

1. Se inspeccionó el Puente.exe anterior: solo abría JUGAR-MINECRAFT-3DS.bat. Se mantuvo mientras se preparaba y comprobaba el reemplazo.
2. Se incorporaron Zakuro v0.2.27 y su revisión exacta de 3dsrecomp, con sus fuentes y licencias. Se verificó el ZIP oficial por SHA-256.
3. Se preparó un compilador Rust portátil en F: y se construyó 3dsrecomp. Se reutiliza LLVM-MinGW del laboratorio para compilar el C generado.
4. Se añadió una biblioteca de archivos .3ds/.cia/.cxi/.app con preparación automática, reutilización de compilados y verificación de huellas. No se modifica el archivo de juego.
5. Se añadió comprobación de instrucciones AOT y de Vulkan. Si la DLL no se utiliza realmente, la prueba falla.
6. Se separaron los datos nuevos de las partidas y la configuración de Citra. Idioma español y controles de mando, sin proyección de otras ventanas.
7. Se añadieron registros, un botón para detener solo los procesos de la propia sesión y un bloqueo contra sesiones simultáneas.

La validación del primer juego y la instalación se registran al terminar en `registros\ultima-prueba.json` y `registros\instalacion.json`. Una prueba de arranque no garantiza la compatibilidad de un juego completo.

8. Validación completada: 50 pruebas del recompilador correctas; Super Mario 3D Land EUR Rev 2 completó 600 fotogramas y 21.740 llamadas de dibujo. El runtime confirmó la RTX 3070 Ti mediante Vulkan y 0,01 % de instrucciones interpretadas (aproximadamente 99,99 % recompiladas en esta prueba). Estas cifras no equivalen a FPS jugables ni a completar el juego.
9. Se instaló el nuevo F:\Seagate\3ds\Puente.exe, con respaldo verificado del anterior en respaldos\Puente-proyector-20261017-160712.
10. Sesión interactiva abierta desde el nuevo ejecutable: el registro confirmó PS5 Controller y renderizado directo de GPU. El usuario confirmó que el juego se ve y se escucha. Resultado en registros\resultado-validado.json. Los demás títulos aún no han sido compilados ni probados.


## 2026-10-19: revisión del HOME de Antigravity

- Respaldo de los cambios recibidos antes de reparar el motor.
- Restauración de ExitProcess y operaciones de archivos; retirada de escrituras fijas en RAM y bucles de reinicio del HOME.
- Configuración persistente con parámetros y límites correctos; creación real de guardados del sistema.
- HOME recompilado nuevamente desde su archivo original, sin parches en el C generado para ocultar fallos.
- Recursos reales de NAND, iconos y banners extraídos a un perfil independiente en F:.
- Catálogo local de cinco juegos y BBS, con corrección de región solo sobre las copias de iconos y lectura correcta de campos IPC de uno y dos bytes.
- Ruta de selección APT hacia el juego del catálogo, validación de IDs y retorno al HOME al cerrar el juego.
- Detección de mando al iniciar y reutilización de los símbolos PS5 aprobados sobre copias verificadas.
- Registros del lanzador, pruebas con operaciones de dibujo y capturas del framebuffer. Una ejecución sin imagen o con errores fatales no se considera correcta.
- Instalación condicionada a la validación final, con respaldo y restauración de los accesos.

Detalles y resultados: `REVISION-ANTIGRAVITY.md` y `HOME/registros`.

### Cierre de la revisión del HOME — 19 de octubre de 2026
- Se corrigió PTMSYSM 0x0811 y la inicialización del estado de cierre para que el HOME acepte los botones.
- Se implementó MIC con memoria compartida y muestras silenciosas acotadas; se evita el bucle que dejaba el HOME negro. No se abre el micrófono del PC.
- Se comprobaron A sin ratón, Mario AOT/Vulkan y regreso al HOME con el mismo perfil. Siete regresiones correctas.
- Se instalaron los accesos con respaldo y comprobación de huellas. Puente.exe inicia el HOME original; no se ejecutan Citra ni el proyector de Minecraft desde estos accesos.
- Detalles y limitaciones en REVISION-ANTIGRAVITY.md y HOME/registros/validacion-final.json.


## 2026-10-19: recursos HOME HD para PC

- Instaladas fuentes vectoriales elegidas por el usuario, símbolos PS5 y varios recursos 2D recreados a 8×. No se usa el antiguo trazado automático.
- Calidad Vulkan 4× persistente para HOME y juegos, adecuada como punto de partida para i7-7700K/RTX 3070 Ti a 1080p.
- Animaciones, temporización, audio, controles, catálogo y modelos 3D conservados. Quedan ilustraciones y paneles pendientes; cobertura detallada en HOME-HD-PC/LEEME.md.
- Comprobados HOME normal, ajustes PS5, selección con A y arranque de Mario AOT/Vulkan a 4×.
- Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-HD-PC-20261019-200746


## 2026-10-19: barra HOME raster y guía de continuidad

- Sustituidos seis símbolos de barra por PNG generados con image_gen; originales, prompts y encaje guardados en HOME-HD-PC/raster.
- Excluidos del pack los atlas del catálogo y los botones/máscaras genéricos de la etapa SVG; iconos de juegos originales y símbolos PS5 aprobados conservados.
- Se mantiene la fuente nítida aprobada. No se modifican motores, partidas, animaciones 3D ni ajustes de juegos en esta entrega.
- Verificados HOME normal y ajustes PS5 con capturas de 1.200 fotogramas.
- Guía detallada, documento de continuidad para Antigravity, estado con huellas y ZIP de código en Documentacion.
- Respaldo raster: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-raster-20261019-202326


## 2026-10-19: punta del lápiz, bordes, aviso y HOME 6×

- Nuevos PNG para lápiz con punta, esquina de selección, luz de recepción RL_03, máscaras y bordes de los controles de vista.
- RL_03 se identificó mediante sondas aisladas; se conservan alpha y tono originales para evitar recuadros y sobresaturación.
- Se mantiene la separación de los cuatro cuadrados y la sombra original del marco. Las imágenes de diagnóstico y la sombra experimental no se instalan.
- Resolución interna 6× solo en el HOME: superior 2400×1440 (5:3), inferior 1920×1440 (4:3), sin estirar.
- Comprobadas capturas de 1.200 fotogramas normal y PS5. Motores, iconos y ajustes de juegos sin cambios; huellas verificadas.
- Pack activo de 89 mapeos. Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-controles-6x-20261019-205054
- Guía técnica actualizada en Documentacion/CONTROLES-HOME-6X.md.


## HOME HUD fiel v5
Instalados cinco recursos PNG aprobados para moneda, pisadas y controles laterales. Ver Documentacion/HUD-FIEL-V5.md. Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-HUD-fiel-v5-20261020-004314


## Sesión integrada HOME y juego
Motor dedicado zakuro-sesion.exe; PS suspende conservando Running en RAM/GPU y vuelve al HOME en la misma ventana. Confirmación para cambiar, cancelación y preparación AOT asíncrona con icono. Ver Documentacion/SESION-INTEGRADA.md. Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\sesion-integrada-20261020-005112


## Suspensión con HOME original
Eliminada la tarjeta externa. APT comunica el juego real suspendido y el propio HOME muestra Reanudar/Salir y su confirmación. PS pasa por notificación nativa; las órdenes del menú restauran/liberan el juego. Pruebas: resume, ps, dialog, close, cancel, switch, ventana única y siete regresiones. Ver Documentacion/HOME-SUSPENSION-ORIGINAL.md.


## Preparación automática y suspensión estable
Preparación por título con plan explícito y archivos aislados; espera/cancelación y errores visibles. Animación del icono y nombre reales con progreso de archivos y fase de enlace. Durante la preparación del HOME se retiene el fotograma real del juego y se bloquea la entrada para evitar iconos parciales. La tarjeta nativa se conserva. Instalado junto al motor anterior para activar al volver a abrir Puente.exe sin cerrar una partida en curso. Pruebas y límites en Documentacion/CARGA-AUTOMATICA-HOME.md.


## 21-10-2026 — PS y animación original del HOME

HOME residente, captura real mediante APT/GetCaptureInfo y presentación continua en la misma ventana. Reparados DSP dormir/despertar y eventos cerrados al reabrir servicios. Preparación automática y partidas conservadas. Ver Documentacion/TRANSICION-HOME-NATIVA.md.
