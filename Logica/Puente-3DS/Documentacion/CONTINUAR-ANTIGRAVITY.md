# Continuar el HOME con Antigravity

Lee primero GUIA-HOME-ZAKURO.md y ESTADO-ACTUAL.json de esta carpeta. Después revisa los archivos de código indicados y las capturas de las pruebas. Las instrucciones siguientes resumen el alcance que pidió el usuario.

## Objetivo actual

Mejorar únicamente la calidad 2D del HOME original ejecutado en el puente Zakuro. Mantener diseño, posiciones, funcionamiento, español, audio, mando PS5, selección de juegos y animaciones originales. Usar imágenes PNG recreadas para los dibujos nuevos, no trazado automático ni redibujado con SVG. Los archivos editables de la etapa anterior siguen guardados, pero no deben confundirse con el pack activo.

Dejar los iconos de los juegos, banners, modelos 3D y motores/configuraciones de juegos fuera del cambio. La tipografía nítida aproximada ya fue elegida por el usuario; no sustituirla sin motivo. No presentar esta compatibilidad AOT/Vulkan como un port independiente de todos los juegos ni como Minecraft/Java funcionando en 3DS.

## Estado que ya funciona

- Entrada: F:\Seagate\3ds\Puente.exe.
- HOME original + DLL limpia + motor HOME v15 con servicios corregidos.
- Catálogo con cinco juegos y BBS; seleccionar un juego entrega un ID validado al lanzador y se vuelve al HOME al cerrar.
- Paquete raster con seis iconos de barra generados como imágenes, fuentes PNG y símbolos PS5. 89 mapeos. Los atlas del catálogo están excluidos.
- Calidad HOME 6× con Vulkan sobre i7-7700K/RTX 3070 Ti a 1080p. La imagen nueva de un icono se empaqueta a 8× su región nativa.
- Pruebas aisladas de HOME y ajustes PS5: 1.200 fotogramas cada una, con operaciones de dibujo y capturas no monocromáticas. Las estadísticas headless no son una garantía de FPS de una partida.

## Siguiente forma de trabajar

1. Inspecciona el pack realmente instalado, no uno histórico.
2. Comprueba qué textura y región UV usa el elemento que falta. Recuerda mitades, cuartos, alpha y luminancia independientes.
3. Prepara el PNG nuevo, empaquétalo y usa HOME-HD-PC/pruebas para verificarlo sin abrir/cerrar la sesión del usuario.
4. Revisa los dos framebuffers, estados seleccionados y recursos PS5. No basta que el proceso complete fotogramas.
5. Haz copia del pack anterior e instala de manera acotada. Conserva las imágenes originales generadas y los prompts.
6. Reinicia el HOME una vez al final si estaba abierto. No pedir cierres repetidos durante cada prueba.

Para una textura no hace falta compilar Rust ni la DLL. Para un fallo de servicios, conserva una copia de código y perfiles, identifica la causa y ejecuta regresiones y capturas reales. No agregar escrituras fijas en RAM, reinicios en bucle o respuestas ficticias de éxito para ocultar errores.

## Archivos que debes revisar

- GUIA-HOME-ZAKURO.md: arquitectura, rutas, compilación, servicios, límites y pruebas.
- ESTADO-ACTUAL.json: huellas y evidencias concretas de esta entrega.
- HOME-HD-PC/raster/prompts.json y manifest.json: procedencia y encaje de cada PNG.
- HOME-HD-PC/registros/instalacion-controles-6x.json: instalación y respaldo.
- HOME-HD-PC/codigo/empaquetar_controles_v2.cjs: empaquetado sin dibujo SVG.
- HOME-HD-PC/codigo/probar_calidad.py: usar HD_VARIANT=controles-v2.
- codigo/iniciar_home.py, preparar_home.py, mando_home.py y calidad_pc.py.

Importante: el Git diff no incluye algunos fuentes locales sin seguimiento. El ZIP de código adjunto también contiene am.rs, mic.rs y los ejemplos de pruebas. No borrarlos al restaurar una revisión base. No restaurar un perfil vacío: la inicialización desde cero sigue pendiente.


## Actualización de controles y pantalla

Leer también CONTROLES-HOME-6X.md. Se añadieron la punta del lápiz, el marco, los bordes de controles, la luz RL_03 de recepción de la casa y las máscaras de vista. El HOME renderiza 2400×1440 y 1920×1440, conservando 5:3 y 4:3 respectivamente. Los juegos mantienen su configuración anterior. El pack actual es pack-controles-v2.json; no instalar los paquetes de las etapas anteriores. Las sondas de texturas solo se ejecutan en QA.


## Sesión integrada instalada (20-10-2026)

Leer SESION-INTEGRADA.md antes de cambiar el lanzamiento. El motor activo para el acceso HOME es motor/zakuro-sesion.exe (se conserva zakuro-home.exe y zakuro-juegos.exe). Puente.exe sigue siendo la entrada. HOME/sesion-integrada activa el recorrido nuevo. PS/Inicio conserva el juego en RAM/GPU y carga HOME en la misma ventana; PS otra vez reanuda. Hay confirmación para cambiar y preparación AOT asíncrona con icono/pulso/cancelación. La tarjeta de suspendido y el fundido son del supervisor, no APT nativo completo. El retorno HOME todavía requiere su arranque. La memoria suspendida no persiste al cerrar.

Pruebas: selección real de Mario en ventana Vulkan, ambos framebuffers HOME visibles, fotograma congelado, reanudación exacta, cambio a New Super Mario Bros. 2, cancelación de compilación sin perder suspendido, carga de resultado AOT asíncrono verificado, y siete regresiones del core. Informes: HOME/revision-pruebas/sesion-integrada. La compilación completa de títulos sin caché no se ejecutó en esta prueba acotada.

El pack vigente de HOME es HUD fiel v5, 100 imágenes; ver HUD-FIEL-V5.md. No restaurar paquetes históricos de 89 imágenes. Las pruebas ya instaladas registran SHA del motor, no basta ejecutar un binario viejo. Los archivos PUENTE_SESSION_TEST/PUENTE_SESSION_GUI_TEST son variables de pruebas y no deben quedar activas en el acceso del usuario.


## Corrección: suspensión del propio HOME
Leer HOME-SUSPENSION-ORIGINAL.md. El usuario rechazó el recuadro externo; ya se eliminó. APT registra el juego real y entrega WakeupByPause; el HOME muestra su tarjeta y diálogos nativos. PS dentro de HOME entrega notificación 1; sus órdenes 0x2E y 0x21 reanudan/cierran. Los seis modos de prueba nativa y la ventana Vulkan pasaron, junto a siete regresiones. Motor SHA-256: 5357590ea33f041cec3257c958537beb4b1f02aedea264eb5bea91b0256d7ad8. Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\home-nativo-20261020-013705. No restaurar la antigua tarjeta egui. El HOME sigue con arranque frío, no fingir que ya reside caliente.


## Carga automática y transición estable
Leer CARGA-AUTOMATICA-HOME.md y HOME/registros/instalacion-carga-home.json. El motor para la próxima apertura es F:\Seagate\3ds\Logica\Puente-3DS\motor\zakuro-sesion-carga.exe, SHA-256 d07b3ad01cefc1d8e4a638605cbbb01abb11e63d4c4d240ff6c2f4af58393515. No volver al único session-ready/cancel global. HOME residente fue descartado: falló; sigue el arranque frío pero se presenta el último fotograma del juego hasta completar 180 fotogramas del HOME. El propio HOME conserva tarjeta y diálogos nativos. Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\compilacion-residente-20261020-020359.


## 21-10-2026: transición del HOME residente

Leer primero [TRANSICION-HOME-NATIVA.md](TRANSICION-HOME-NATIVA.md). Motor actual: `motor/zakuro-sesion-transicion.exe`, SHA-256 `73b08511109c6cd58dd64468562bff6309239461ef10289366f1bad8f9eef1b3`. Se repararon DSP sleep/wakeup, copias de handles y GetCaptureInfo. La animación es del HOME original y mantiene ventana/contexto. Tomodachi no se ha ajustado todavía.
