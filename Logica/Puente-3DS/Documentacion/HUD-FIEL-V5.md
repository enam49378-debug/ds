# Iconos HOME fieles v5

Se instalaron los PNG aprobados por el usuario: moneda plana, pisadas oscuras con contorno claro, flechas cortas y discos laterales sin bisel.

Fuentes: HOME-HD-PC/raster/originales-v5-fiel; prompts.json conserva referencias e instrucciones. Empaquetador: HOME-HD-PC/codigo/empaquetar_hud_v5.cjs. Son conversiones de canales y recortes de regiones, no SVG ni filtro de pantalla.

Mapas nativos: moneda 10F7CE85EA7CF826 (mitad izquierda); pisada D971336DA5F66EC8 (una sola, reflejada); flecha 9724B95254495FAC (mitad superior); circulo C5C967243657BD4B (cuarto superior izquierdo); degradado 3BB08B02032E5EAD. Texturas a 8x, render HOME existente a 6x. LA4 del HUD invierte luminancia, por eso hay que convertir el interior oscuro y el contorno claro; preservar alpha y origen UV.

No ejecutar instaladores v2/v4: son historicos. v4 fue rechazada y nunca instalada. Partir del pack activo conservando todos los mapas ajenos a estos cinco. No modificar atlas de juegos, firmware, partidas ni configuracion de juegos.

Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\HOME-HUD-fiel-v5-20261020-004314

Pruebas: 1200 y 900 frames HOME en Vulkan 6x, sin errores fatales; informes en HOME-HD-PC/registros/prueba-hud-v5-*.json.
