# HOME HD: primera versión fiel al original

17 de octubre de 2026. Instalado en `F:\Seagate\3ds\Logica\HOME-original\Citra\user\load\textures\0004003000008F02`.

Esta versión sustituye **40 recursos por PNG de mayor resolución**, dibujados desde fuentes SVG: 30 recursos de interfaz y 10 hojas de la fuente con los 28 símbolos del mando PS5. Cada imagen tiene cuatro veces el ancho y cuatro veces el alto de la textura que sustituye. Citra conserva el tamaño lógico, las coordenadas y las posiciones originales. No se habilita un filtro de mejora: el filtro de texturas del HOME queda en 0.

Los recursos incluyen controles, cámara/captura, batería, señal, máscaras e iconos de la interfaz. El manifiesto `paquete-manifiesto.json` enumera exactamente los archivos activos, su correspondencia con los originales y sus hashes. Los símbolos PS5 se renderizan desde la misma geometría vectorial que ya utilizaba el componente del mando. Para los iconos monocromos se reconstruyen contornos SVG; se descartaron 16 candidatos cuya forma no quedó suficientemente próxima al original.

**La tipografía del sistema conserva sus letras originales.** Se descartó el ensayo de reconstruir las letras porque alteraba algunas formas. En las diez hojas compartidas que contienen símbolos PS5, los demás glifos conservan los valores originales con una diferencia máxima comprobada de un nivel por canal. Las otras hojas no se sustituyen. Las animaciones, sus duraciones, los diseños de pantalla, los colores del tema, los iconos de juegos y sus banners conservan los recursos originales.

## Uso

El paquete se cargará al volver a abrir el HOME desde el acceso habitual. No cerré ni reinicié tu emulador habitual. La detección del mando sigue usando el componente existente; las sustituciones se reconocen por el contenido de cada textura.

`Comparacion-HD.png` muestra originales ampliados únicamente para inspección y los recursos nuevos aceptados. No es una captura del HOME ya ejecutándose en tu ventana habitual.

## Qué se modificó

- 40 PNG y `pack.json` en la carpeta de texturas del HOME.
- Solo las claves de carga de texturas personalizadas, precarga, carga asíncrona y filtro 0 en el archivo de ajustes propio del título `0004003000008F02.ini`.
- El instalador guarda las claves anteriores, las copias de respaldo necesarias y los hashes en `instalacion.json`.

Se verificaron los hashes de los ejecutables, lanzadores, detector PS5, modificaciones previas y contenido instalado del HOME. El ejecutable del puente en `F:\Seagate\3ds\citra.exe` conserva su hash. No se cambia la configuración global de los juegos ni el trabajo del puente de Antigravity.

## Comprobaciones y límites

La copia aislada arrancó 24 segundos con el paquete y sin errores críticos. En el arranque de referencia se observaron diez texturas incluidas en este paquete; con HD activo esas diez pasaron a tratarse como superficies personalizadas. Se conservan ambos registros y los hashes en `validacion`. Los 40 PNG se decodificaron y se comprobaron sus dimensiones y hashes. Los iconos exclusivos de pantallas secundarias aún requieren recorrer esas pantallas para comprobarlos visualmente en la ventana habitual.

Esta primera versión mejora recursos gráficos. Los tiempos de animación siguen siendo los originales y no se han añadido movimientos nuevos. Las curvas SVG reconstruyen contornos del material de baja resolución; no equivalen a recuperar fuentes vectoriales originales de Nintendo.

## Retirar o volver a activar

Con el emulador cerrado cuando tú termines de usarlo, ejecuta `Retirar-HD.cmd`. Se retiran únicamente los archivos propiedad de este paquete y se recuperan sus claves anteriores. Si un archivo o una clave se ha modificado después, se conserva y se comunica en `ultima-restauracion.json`. `Activar-HD.cmd` vuelve a instalar los recursos verificados.

El respaldo inicial está en la carpeta `respaldo-20261017-145547`. No se borran partidas, títulos, archivos del puente ni modificaciones ajenas al paquete.

## Fuentes editables

`vectores` contiene los 40 SVG instalados. `codigo` contiene la extracción, reconstrucción, renderizado, empaquetado e instalación. `ensayos-no-instalados` separa los dibujos descartados. Todo el material nuevo, pruebas y temporales está en F:. Los SVG se renderizan con Sharp; Potrace se usa para el trazado geométrico de algunos contornos. Las licencias de las dependencias están en sus carpetas `dist-info`.
