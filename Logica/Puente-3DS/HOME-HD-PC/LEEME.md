> Versión actual: HOME raster controles 6×, 89 mapeos. Documentación vigente: ../Documentacion/CONTROLES-HOME-6X.md. Receta: registros/pack-controles-v2.json; instalación y respaldo: registros/instalacion-controles-6x.json. Los textos posteriores son históricos.

> Actualización raster del 19 de octubre: el pack activo es ahora HOME raster para PC, con 84 mapeos y seis imágenes nuevas de barra. Los atlas del catálogo y las sustituciones genéricas SVG se excluyeron. Se conservan las fuentes y los símbolos PS5. El texto histórico que sigue describe la instalación anterior de 115 PNG, no el pack actualmente activo. Consultar ../Documentacion/GUIA-HOME-ZAKURO.md y registros/instalacion-raster.json.

# HOME HD para este PC — 19 de octubre de 2026

Se abre desde F:\Seagate\3ds\Puente.exe.

## Cambios instalados

- Tipografía latina y del HUD recreada desde contornos vectoriales a 8 veces la resolución de sus atlas. Incluye acentos del español. Se conservan las posiciones, anchos y avances originales; no se modifica el binario de la fuente de Nintendo. La forma procede de Arial y es una aproximación expresamente elegida por el usuario.
- Paquete de 115 PNG con imágenes recreadas, variantes de fuente y símbolos PS5. Los dibujos se sustituyen al cargar sus texturas. No se aplica un filtro de ampliación a la pantalla completa.
- Geometría nueva para varios botones, flechas, cámaras, símbolos de control y máscaras de los iconos, respetando el uso de mitades y cuartos de textura del HOME.
- Nueve ilustraciones del catálogo sustituidas: ajustes, descarga, registro, salud, cámara, sonido, tienda, conexión y BBS. Los fondos, colores y posiciones siguen a los recursos originales.
- Los símbolos de PS5 siguen dependiendo de la detección del mando al iniciar. La prueba automatizada fuerza únicamente los recursos PS5; no certifica por sí misma la pulsación física del mando.
- Renderizado Vulkan a 4×, recursos recreados a 8× y animación original a su ritmo original, sin interpolación de fotogramas. Las animaciones y el diseño no se reprogramaron.
- Perfil persistente en perfil-pc.json para i7-7700K, RTX 3070 Ti, 24 GiB y pantalla 1920×1080. Se aplica al arrancar HOME o juegos y conserva idioma, audio, botones y distribución. Puede bajarse resolution a 3 si un juego concreto necesita más margen.

## Recursos que todavía conservan su imagen original

No se han recreado todas las texturas. Las ilustraciones de Mario, Animal Crossing, Tomodachi, Atrapacaras, Miiverse y parte de los paneles/temas mantienen su fuente original. Cuatro candidatos de la barra se excluyeron porque alteraban las sombras; no están activos. Los textos no latinos permanecen originales. Los modelos y banners 3D no se modificaron. Estos elementos pueden seguir viéndose menos definidos que los recursos nuevos.

## Validación

- HOME normal: 1.200 fotogramas, 237.131 operaciones de dibujo y capturas reales de ambas pantallas.
- HOME con ajustes y símbolos PS5: 1.200 fotogramas, 321.770 operaciones de dibujo. Se revisaron el triángulo de cerrar y los símbolos PS.
- Selección de Super Mario 3D Land mediante A sin toque: solicitud real del título 0004000000053F00.
- Super Mario 3D Land: 600 fotogramas a 4× con AOT, Vulkan y 21.740 operaciones de dibujo; 0,01 % de instrucciones interpretadas.
- Las pruebas headless se ejecutan sin límite de velocidad. No representan una garantía de FPS durante todos los juegos. La sesión normal conserva su temporización original.

Las fuentes editables están en vectores; el código de generación y de pruebas, en codigo. Los resultados y huellas están en registros. El motor sigue usando compatibilidad con servicios y gráficos de 3DS, con CPU recompilada y Vulkan en el PC. Este paquete no transforma los juegos en versiones independientes de PC.

## Respaldo

F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-HD-PC-20261019-200746

manifest.json contiene las rutas y huellas instaladas y las copias anteriores. El archivo original HOME.app, los archivos de juegos y el perfil de Citra no se alteran. No se instala el antiguo paquete de contornos automáticos HOME-HD/etapa2.
