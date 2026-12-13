# Calidad visual del HOME: medidas y decisiones (13-dic-2026)

## Filtro de reduccion (cambiado a `smooth`)
El HOME se dibuja a 6x y se reduce a la pantalla (a 1080p lado a lado, la superior queda en 1067x640, factor 2,25). Con `pixels` (vecino mas cercano) las diagonales salen escalonadas.
Simulacion sobre la captura `capturas-hud-v5-1200`: error medio contra la reduccion ideal (promedio de area) `pixels` 6,26 -> `smooth` 3,47. Mejora sutil pero real, sobre todo en bordes del logo y formas redondeadas. El texto queda un poco menos "duro".
Cambiar o volver: `3ds.bat filtro smooth|sharp|pixels` (se aplica al abrir el HOME). Respaldo del perfil: `respaldos/perfil-pc.json.antes-filtro`. Los juegos siguen en `pixels`.
Limitacion: es una simulacion; no se midio la ventana real.

## Resolucion 8x (descartada por ahora)
Las texturas HD estan hechas a 8x y el HOME se dibuja a 6x. Prueba aislada a 8x: funciona y pasa las comprobaciones, pero bajo de ~60 a ~33 fotogramas/s sin limite (con el HOME real abierto compitiendo por la GPU, asi que no es concluyente). No se cambia sin medirlo con el equipo libre.

## Puntos debiles vistos en la captura
- Iconos de juegos (48x48 de cada SMDH): borrosos al ampliarse; uno sale pixelado. Estan fuera del alcance por decision del usuario (no tocar iconos ni banners de juegos).
- Fondo de baldosas y sombras: suaves por diseno original.
- Icono de bateria (parte superior derecha): se ve con borde escalonado; candidato a recrear como PNG.