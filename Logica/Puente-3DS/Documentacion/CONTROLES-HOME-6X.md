# Controles del HOME y resolución 6× — 19 de octubre de 2026

Esta actualización conserva la reparación funcional de Zakuro v15 y cambia recursos visuales del HOME. No modifica el motor ni los ajustes de los juegos. La entrada sigue siendo `F:\Seagate\3ds\Puente.exe`.

## Qué se corrigió

- Notas: el dibujo anterior parecía una hoja; se sustituyó por un lápiz con punta triangular y dos ranuras, como el símbolo original.
- Selección: la esquina del marco tiene un PNG nuevo de mayor resolución. El HOME refleja una sola esquina para dibujar las cuatro. Se conserva la sombra original; la sombra experimental que produjo líneas no está activa.
- Aviso de la casa: se localizó el recurso exacto `RL_03.bclim`, en launcher/receivelamp. Su textura nativa es `FB4E881C7F3C20D9`, LA4, 16×16. La nueva imagen reconstruye el borde de la lámpara, conservando el alpha y las coordenadas nativas y el tono central original. No es un cursor táctil.
- Vistas: se conserva la separación de los cuatro cuadrados. El recurso nativo contiene una subregión que se refleja; rellenar todos sus píxeles blancos unía los cuatro cuadrados en uno. La versión instalada conserva los huecos.
- Bordes del panel de vistas: nuevo PNG empaquetado en el cuarto inferior derecho que espera el control, sin cambiar su región lógica.
- Máscara circular de controles: nueva imagen de mayor resolución dentro de la región nativa, con RGB y alpha adecuados al formato.

Los dibujos nuevos se generaron con image_gen. Los PNG originales están en `HOME-HD-PC\raster\originales-v2`; los prompts en `prompts-v2.json`, `prompt-panel-v2.json` y `prompt-aviso-v2.json`, dentro de raster. `empaquetar_controles_v2.cjs` adapta imágenes a regiones/canales; no dibuja con SVG.

## Resolución y proporciones

Se aplica resolución interna 6× únicamente al HOME:

| Pantalla | Tamaño de renderizado | Proporción |
|---|---|---|
| Superior | 2400×1440 | 5:3 |
| Inferior/táctil | 1920×1440 | 4:3 |

Los píxeles siguen siendo cuadrados. No se fuerza cada pantalla a formato 1:1 ni se estira para llenar la ventana. Zakuro conserva su distribución elegida y adapta el tamaño visible al espacio disponible. El escritorio de 1080p recibe una imagen calculada a mayor resolución; no cambia la resolución física del monitor.

Las imágenes nuevas se empaquetan a 8× la dimensión nativa del recurso. Subir el renderizado y sustituir la imagen son dos cambios distintos. Los iconos de los juegos mantienen sus imágenes originales y pueden seguir mostrando su resolución original. No se añaden filtros de ampliación ni interpolación de fotogramas a la pantalla completa.

El cambio persistente está en `HOME-HD-PC\perfil-pc.json`, sección home, resolution=6. La sección juegos permanece como estaba. `codigo\calidad_pc.py` conserva idioma, audio, controles, distribución y otros valores del TOML al aplicar la calidad.

## Evidencias

Las pruebas aisladas son `controles-validado-6x` y `ps5-controles-validado-6x`, con 1.200 fotogramas y capturas útiles de ambas pantallas. Sus estadísticas están en `HOME-HD-PC\registros` y sus imágenes en `HOME-HD-PC\pruebas\capturas-<nombre>`.

En el equipo i7-7700K/RTX 3070 Ti, las pruebas sin límite de velocidad quedaron aproximadamente entre 87 y 95 FPS en las últimas ejecuciones. Esto verifica margen para este menú; no garantiza la velocidad de todos los juegos ni mide una sesión interactiva con audio/mando físico.

Se revisaron el lápiz, el marco, la transparencia del aviso y las separaciones de los botones. También se conserva la variante de símbolos PS5. Las imágenes de diagnóstico, que mostraban círculos/patrones en muchos controles, solo se usaron en QA y no están incluidas en el pack instalado.

## Continuar sin reintroducir fallos

1. El pack activo está en `HOME\datos\mods\0004003000008F02\textures\pack.json`.
2. La receta preparada está en `HOME-HD-PC\registros\pack-controles-v2.json`. No confundirla con pack-raster.json, de la etapa anterior.
3. Para probar esta receta con `probar_calidad.py`, usar `HD_VARIANT=controles-v2` y escala 6.
4. Para PS5, usar `validar_controles_v2.py` con esa misma variable. Prueba en copias privadas y restaura su fuente al terminar.
5. No ejecutar `sonda_recursos.py` o `localizar_aviso.py` sobre el perfil real. Esos scripts deliberadamente sustituyen texturas por una imagen de diagnóstico, solo en HOME-HD-PC/pruebas.
6. No usar los instaladores históricos como actualizadores automáticos. El instalador de esta entrega verifica el estado anterior esperado y guarda respaldo. Preparar un instalador nuevo si el pack ya cambió.
7. Conservar los atlas de catálogo `06C2E55646C15308` y `2F39A19E8F4113A4` fuera del mapeo. Los modelos 3D, ROMs y partidas no forman parte de esta modificación.

Detalles importantes de formatos: en RL_03 el centro no es luminancia cero: el original usa 51/255. Llevarlo a negro saturaba de más el rosa. Conservar su máscara alpha y espacios de transparencia evita recuadros. El formato LA4 requiere tratar luminancia y alpha por separado, aunque la entrada generada sea una imagen en blanco y negro.

El informe `HOME-HD-PC\registros\instalacion-controles-6x.json` contiene la carpeta exacta del respaldo, las huellas y la comprobación de que los archivos de juegos no cambiaron. Para revertir, con el HOME cerrado, restaurar pack.json, perfil-pc.json y settings-home.toml de ese respaldo. Los PNG de la etapa anterior permanecen disponibles.

Quedan recursos secundarios del HOME de resolución original. El propósito de esta entrega es completar los controles señalados y mejorar el renderizado del HOME; no se presenta todo el sistema como reconstruido en HD.
