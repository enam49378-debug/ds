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
## Iconos con IA (instalado 13-dic-2026)
Modelo: Real-ESRGAN anime x4 (ONNX, 18.688.425 bytes, SHA-256 0aa233a2a6089db996ceabcfe217d728fdc14e021253f9480390893b28d493bc, de Hugging Face baker76/upscale-models; no se versiona, vive en herramientas/modelos-ia). Se aplica solo a 15 iconos de formas limpias de los dos atlas del HOME (06C2E556... y 2F39A19E...); caras Mii, isla y BBS se amplian con Lanczos. Salvaguarda: si la IA cambia el color medio de una celda mas de 14 niveles, esa celda vuelve a Lanczos (en la corrida real el maximo fue 7,75).
Los atlas dependen de los juegos de la biblioteca: si cambia el catalogo, el hash del atlas cambia y la mejora deja de aplicarse (se ve el icono original) hasta regenerarla con mejorar_iconos_ia.py.
Pendiente: banners (texturas 512x256 y 128x128 del modelo 3D) sin tocar.
