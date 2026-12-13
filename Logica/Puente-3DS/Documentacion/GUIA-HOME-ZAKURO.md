> Actualización de carga y suspensión: ver [CARGA-AUTOMATICA-HOME.md](CARGA-AUTOMATICA-HOME.md). El motor de la próxima apertura es `motor/zakuro-sesion-carga.exe`; el anterior queda conservado.

> Versión vigente: controles y HOME 6×, con 89 mapeos. Leer primero [CONTROLES-HOME-6X.md](CONTROLES-HOME-6X.md). Los apartados de 84 imágenes/4× describen la etapa anterior; la arquitectura y los procedimientos de servicios siguen vigentes. Usar HD_VARIANT=controles-v2 para probar el paquete actual.

# HOME original en Zakuro: guía para continuar el proyecto

Fecha: 19 de octubre de 2026. Entrada habitual: `F:\Seagate\3ds\Puente.exe`.
Raíz del proyecto: `F:\Seagate\3ds\Logica\Puente-3DS`.

Esta guía describe la implementación local que funciona. Está pensada para el usuario y para continuar con Antigravity u otro asistente. No basta con instalar un Zakuro oficial vacío y copiar un PNG: esta versión tiene cambios de servicios y depende de los recursos y del perfil local existente.

## 1. Qué se está ejecutando

Se ejecuta el programa HOME original de 3DS, no una captura de Citra ni una página que imita sus pantallas. El ejecutable original ARM se recompila anticipadamente con 3dsrecomp y se carga como una DLL de Windows. Zakuro proporciona memoria, hilos, servicios del sistema y compatibilidad gráfica. Vulkan dibuja con la GPU del PC.

Esto usa la CPU y la GPU del PC, pero conserva las reglas y servicios que espera un programa de 3DS. No convierte automáticamente todos los juegos en ports independientes de PC ni elimina toda interpretación de instrucciones. Los registros de AOT, por sí solos, tampoco demuestran que haya una imagen útil.

El diseño y las animaciones son los del HOME original. Las imágenes HD sustituyen texturas; no reemplazan la pantalla por una imagen estática. Los modelos y banners 3D se mantienen originales.

Equipo medido: i7-7700K, RTX 3070 Ti, aproximadamente 24 GiB de RAM y pantalla 1920×1080. Punto de partida de calidad: Vulkan, rasterizador por hardware y resolución interna 4×. Los recursos recreados tienen 8× sus dimensiones nativas. No son la misma operación.

## 2. Inicio y recorrido hasta un juego

1. `Puente.exe` utiliza el lanzador de `codigo\Puente.cs` y ejecuta Python con `codigo\puente.py --home`.
2. `iniciar_home.py` obtiene un bloqueo para que no haya dos sesiones HOME escribiendo el mismo perfil.
3. `preparar_home.prepare()` exporta los recursos locales necesarios, prepara el catálogo y conserva los guardados privados. Aplica el perfil de calidad del HOME.
4. `mando_home.apply()` detecta DualSense y aplica o retira los símbolos PS5 aprobados en las copias privadas.
5. Se abre `motor\zakuro-home.exe`, con el HOME original, la DLL limpia y `HOME\datos`.
6. AM presenta los títulos locales. El HOME obtiene sus iconos y banners reales.
7. Al abrir un juego, APT escribe un ID en `HOME\datos\puente-launch.txt` y el motor entrega el control al lanzador.
8. El lanzador valida el ID contra el catálogo. Inicia `Puente.exe --jugar <ruta>`; el backend usa `motor\zakuro-juegos.exe` y `datos`.
9. Al cerrar el juego, el lanzador vuelve a abrir el HOME, conservando su perfil. BBS es actualmente un programa de presentación y muestra su aviso, no ejecuta Minecraft.

El alias raíz `citra.exe` también conduce al puente. El Citra original sigue en `F:\Seagate\3ds\Logica\HOME-original\Citra`.

## 3. Archivos que conviene conocer

Todas las rutas siguientes son relativas a la raíz del proyecto, salvo indicación contraria.

| Ruta | Función |
|---|---|
| `codigo\Puente.cs` | Lanzador de Windows, biblioteca y acciones HOME/juegos/BBS |
| `codigo\puente.py` | Preparación AOT, caché de DLL, ejecución y validación de juegos |
| `codigo\iniciar_home.py` | Bucle HOME → juego → HOME y bloqueo de sesión |
| `codigo\preparar_home.py` | Exportación local de recursos, catálogo y perfil inicial |
| `codigo\mando_home.py` | Detección DualSense y recursos originales/PS5 |
| `codigo\calidad_pc.py` | Aplica únicamente los campos de calidad elegidos |
| `HOME\datos` | Perfil privado del HOME, recursos NAND, caché, guardados y mods |
| `HOME\configuracion\zakuro\settings.toml` | Idioma, audio, distribución, entrada y calidad del HOME |
| `datos` y `configuracion\zakuro\settings.toml` | Perfil y ajustes separados de los juegos |
| `biblioteca.json` | Índice de recompilados y sus huellas; no equivale al catálogo AM |
| `HOME\datos\installed-titles.tsv` | Catálogo que lee el servicio AM local |
| `HOME\datos\catalogo.json` | Mapa de IDs que usa el lanzador al seleccionar un título |
| `HOME-HD-PC\perfil-pc.json` | Preferencias de calidad persistentes, HOME y juegos por separado |
| `HOME-HD-PC\raster` | Imágenes generadas, prompts, empaquetado y sus metadatos |
| `HOME-HD-PC\registros\pack-raster.json` | Mapeo del paquete raster preparado y probado |
| `HOME\datos\mods\0004003000008F02\textures\pack.json` | Mapeo de texturas realmente instalado |
| `HOME\datos\mods\0004003000008F02\romfs` | Recursos compatibles con la variante de mando |
| `HOME\registros` y `HOME-HD-PC\registros` | Evidencias de funcionamiento y de instalación |

Programa original: `F:\Seagate\3ds\Logica\HOME-original\Citra\user\nand\00000000000000000000000000000000\title\00040030\00008f02\content\0000008a.app`.
Título HOME: `0004003000008F02`.
DLL validada: `compilados\HOME-limpio-O1-20261019\0004003000008F02.dll`.
Juegos locales: `F:\Seagate\Juegos 3ds`.

## 4. Qué se corrigió para que el HOME funcionara

El estado anterior podía completar fotogramas sin producir una imagen útil y contenía parches que ocultaban errores. Se reconstruyó una DLL limpia y se reparó el motor, en vez de forzar supuestos éxitos dentro del C generado.

| Área | Archivo en `fuentes\zakuro\crates` | Cambio relevante |
|---|---|---|
| Configuración | `zakuro-core\src\services\cfg.rs` | Orden y tamaños de parámetros, límites y persistencia de bloques |
| Archivos | `zakuro-core\src\services\fs.rs`, `host_archive.rs` | Guardados del sistema y recursos de NAND; no truncar ni renombrar para fingir éxito |
| Catálogo | `zakuro-core\src\services\am.rs` | Títulos, versiones, medios y recursos locales reales; consultas IPC coherentes |
| Aplicaciones | `zakuro-core\src\services\apt.rs` | Estado del applet y transición validada HOME → título local |
| Estado de consola | `zakuro-core\src\services\misc.rs` | Tapa abierta en PTMSYSM 0x0811; inicialización de 0x080F y 0x0810 |
| Micrófono | `zakuro-core\src\services\mic.rs` | Memoria compartida validada, estado, cursor acotado y muestras silenciosas |
| Registro de servicios | `zakuro-core\src\services\mod.rs`, `srv.rs` | Integración de los servicios anteriores |
| Ejecución y capturas | `zakuro\src\lib.rs` | Salida por handoff, capturas de framebuffer y comprobaciones de la sesión |
| Paquetes HD | `zakuro-gpu\src\pack.rs` | Carga, orientación, dimensiones y hashes de texturas; base para sustituir PNG |

El MIC silencioso evita un bloqueo real del hilo principal que esperaba datos de un anillo de memoria. No captura el micrófono del PC. Las funciones de red no implementadas deben seguir informando su estado real; no deben convertirse todas en respuestas de éxito.

En AM se respetan campos pequeños y estructuras del protocolo; no se deben intercambiar posiciones de parámetros ni escribir más bytes que los que admite la respuesta. El catálogo usa archivos realmente presentes. La corrección de región de los iconos solo afecta copias exportadas; no genera tickets ni claves.

## 5. Perfil, caché y datos que no conviene perder

`preparar_home.py` extrae recursos desde los archivos locales. El perfil inicial necesita una caché válida procedente de la instalación existente. Borrar todo `HOME\datos` para «reiniciar» no es un procedimiento soportado.

La caché del HOME en `HOME\datos\user\extdata\000000000000008F` contiene `Cache.dat`, `CacheD.dat` y `SaveData.dat`. Existe además un guardado de sistema en `HOME\datos\user\nand\system-save\000000000002008F`. Los archivos `.format` asociados también importan.

La exportación inicial registra su estado en `HOME\cache-recursos.json`; la importación inicial de caché tiene su marcador. No copiar de nuevo el perfil de Citra en cada arranque: eso perdería la selección y el estado nuevos del puente.

El HOME y los juegos utilizan perfiles separados. Tampoco se deben borrar las partidas o sustituir un perfil por otro para ocultar un fallo de servicios.

## 6. Editar el aspecto con imágenes PNG

El trabajo actual de la barra usa imágenes generadas con la herramienta integrada image_gen. Los PNG originales se conservan en `HOME-HD-PC\raster\originales`. Los prompts exactos están en `raster\prompts.json`. El resultado empaquetado está en `raster\texturas`. No hay que dibujar esos iconos con SVG para modificarlos.

`codigo\empaquetar_raster.cjs`, dentro de HOME-HD-PC, no crea los dibujos: adapta tamaño, canales y posición a las texturas existentes. Sus entradas son PNG. Conserva las máscaras de compatibilidad necesarias para los iconos LA8 y evita que un dibujo completo se coloque por error donde el HOME espera una mitad.

Procedimiento para una imagen nueva:

1. Trabajar con una copia de prueba, no con el perfil que tiene abierto el usuario.
2. Obtener la textura nativa y su hash del volcado real de Zakuro. No asumir que coincide con el hash de un archivo BCLIM extraído de RomFS.
3. Revisar la imagen, su formato, dimensiones, orientación, zona usada y posible simetría. Localizar su uso dentro del HOME.
4. Generar o preparar el PNG respetando proporciones y espacios originales. Dejar margen suficiente; no rellenar la textura entera porque parezca vacía.
5. Empaquetar el dibujo en la misma región UV que el recurso nativo, multiplicando todas las coordenadas por el mismo factor.
6. Añadir el hash a `registros\pack-raster.json`, probarlo y revisar capturas normales y PS5.
7. Instalar el PNG y después el mapeo de forma atómica, con copia del pack anterior. Reiniciar el HOME una sola vez para cargar el paquete nuevo.

Ejemplo de entrada en el mapeo:

```json
{
  "name": "HOME raster para PC",
  "options": {"use_new_hash": true, "flip_png_files": true},
  "textures": {
    "4CEB99251F0AF2C4": "raster-ajustes.png"
  }
}
```

Este ejemplo solo sustituye el símbolo de ajustes. No es un pack completo. No reemplazar el pack instalado por este ejemplo porque se perderían los demás mapeos.

La versión local de `Pack::find` intenta ambos esquemas, Bytes y Rows. El mapa actual contiene claves verificadas del volcado. El hash corresponde a la textura original; cambiar el PNG no exige calcular otro hash de sustitución. Para comprobar integridad del PNG se usa SHA-256 por separado.

### Canales y recortes: errores que ya ocurrieron

| Formato nativo | Regla práctica para el PNG |
|---|---|
| A4/A8, índices 11/8 | La forma se lleva en alpha; RGB debe ser cero cuando así lo espera el shader |
| LA4/LA8, índices 9/5 | Luminancia y alpha son independientes; no destruir los detalles negros internos |
| RGB565 del catálogo | Un atlas contiene varios iconos; cambiarlo afecta también imágenes que no se pretendía editar |

En los iconos LA8 de esta barra, el color exterior transparente debe conservar RGB blanco. Poner RGB negro o confundir luminancia con alpha produjo sombras oscuras y recuadros incorrectos. El empaquetador actual conserva la máscara alpha nativa para mantener su encaje y pinta los detalles desde el PNG generado. Esto no es un filtro aplicado a la pantalla completa.

La textura de una flecha puede contener solo media flecha; el HOME la refleja. Una esquina de máscara puede ser solo un cuarto del borde. El cierre original es un brazo diagonal reutilizado por simetría: dibujar una X completa en ese recurso produjo cuatro X. La variante PS5 tiene recursos propios; no aplicarles sin comprobar la geometría de la variante original.

La casa con llave ya se empaqueta dentro de la caja nativa, no ocupando todo el lienzo. Los iconos parcialmente visibles en los extremos del carrusel, en cambio, son parte del desplazamiento original. No agrandar todo el menú para intentar «arreglarlos».

## 7. Alcance visual de esta entrega

Se han recreado como PNG seis símbolos de la barra: ajustes, notas, amigos, notificaciones, Internet y Miiverse. Son recreaciones de mayor resolución y pueden tener pequeñas diferencias de forma respecto a los píxeles originales; no se presenta una generación como una extracción exacta.

Se conserva la tipografía nítida elegida previamente por el usuario y los símbolos PS5 aprobados. La tipografía parte de Arial ajustada a las métricas originales y sus atlas también se cargan como PNG. Sus SVG de construcción anteriores quedan como fuente histórica; no se genera la nueva barra con ellos. Los símbolos PS5 conservados tampoco son las nuevas imágenes generadas de esta entrega.

El pack actual excluye los atlas `06C2E55646C15308` y `2F39A19E8F4113A4`. Por ello, las imágenes del catálogo vuelven a provenir de su recurso original: no se mantienen las sustituciones planas de la etapa SVG. No se modifican archivos de juegos, banners ni modelos 3D. Algunos paneles, marcos y pictogramas secundarios siguen siendo de resolución original.

No ejecutar el antiguo `crear_atlas.py` o `instalar.py` como una actualización del pack raster: pertenecen a la etapa anterior y activarían recursos que ahora están excluidos. El comando de instalación de esta etapa es `instalar_raster.py`.

## 8. Calidad, audio y mando

`HOME-HD-PC\perfil-pc.json` tiene secciones independientes `home` y `juegos`. Cambiar solo `home` para este trabajo. `calidad_pc.py` aplica resolución, Vulkan, rasterizador, paquetes, filtro y la opción de interpolación; conserva los demás valores del TOML.

Resolución 4× proporciona 1600×960 para la pantalla superior y 1280×960 para la inferior antes de distribuirlas en la ventana. Una textura nueva 8× puede verse mejor aunque el renderizado sea 4×. Subir a 6× no reconstruye detalles de una imagen que permanece original y reduce el margen de GPU.

Conservar `frame_interpolation=false`: las animaciones siguen su ritmo original. No acelerar el reloj emulado para hacerlas parecer más fluidas.

En `mando_home.py`, el detector reconoce DualSense por VID Sony 0x054C y PID 0x0CE6/0x0DF2. Usa los recursos verificados de `F:\Seagate\3ds\Logica\HOME-original\Control-PS5`. El mapeo principal es A→South, B→East, X→North, Y→West; de ahí que el X de Nintendo aparezca como triángulo. Los recursos de la fuente se validan antes de aplicar diferencias sobre la copia privada.

La detección se hace al iniciar; no se promete cambiar de símbolos en caliente. No cambiar el idioma, volumen o botones para probar solamente una textura. Un proceso abierto puede volver a guardar su TOML al salir: preparar todo y hacer un único reinicio al final.

## 9. Probar el HOME sin tocar la sesión del usuario

Python utilizado:
`C:\Users\jesul\AppData\Local\Programs\Python\Python312\python.exe`.

QA aislado existente: `HOME-HD-PC\pruebas\datos` y `pruebas\configuracion`. Es una copia del perfil con recursos válidos; no equivale a una consola vacía. Los scripts siguientes modifican solo ese perfil y sus registros, salvo que se indique lo contrario.

```powershell
$taskRoot='F:\Seagate\3ds\Logica\Puente-3DS'
$taskPython='C:\Users\jesul\AppData\Local\Programs\Python\Python312\python.exe'
$env:PYTHONUTF8='1'
$env:HD_VARIANT='raster'
$env:HD_LABEL='mi-prueba-raster'
& $taskPython -B "$taskRoot\HOME-HD-PC\codigo\probar_calidad.py" 4 hd
```

Capturas: `HOME-HD-PC\pruebas\capturas-mi-prueba-raster\superior.png` e `inferior.png`. Registro y estadísticas: `HOME-HD-PC\registros\prueba-mi-prueba-raster.*`.

Para los ajustes con símbolos PS5:

```powershell
& $taskPython -B "$taskRoot\HOME-HD-PC\codigo\validar_raster.py"
```

Esta prueba fuerza los recursos del mando solo en QA y los restaura al terminar. No prueba por sí misma que el mando físico esté pulsando botones ni que se escuche el audio.

El motor permite `ZAKURO_DUMP_TEXTURES=<carpeta>` y `ZAKURO_TEXTURE_HASHES=<archivo>` para inventariar texturas; `PUENTE_CAPTURAS=<carpeta>` exporta los framebuffers al terminar la prueba. Usarlos únicamente en una ejecución aislada y acotada. Las capturas exportadas incluyen PPM, que puede convertirse a PNG sin inventar contenido visual.

`ZAKURO_REPLAY=<archivo>` reproduce entradas por fotograma en vez del teclado/mando. Ejemplo existente: `HOME\revision-pruebas\botones-periodo-variable.txt`. No dejar esa variable heredada en el arranque habitual.

Antes de llamar a `verificar_handoff.py`, ejecutar primero el tester con `HD_VARIANT=raster` para que el paquete aislado sea el actual. El verificador comprueba la selección real del título Mario mediante A, sin ratón. No vuelve a ejecutar el juego.

### Qué debe pasar para considerar válida una prueba

- Salida normal, sin panic, fallo fatal del título ni svcBreak.
- Mensaje de DLL recompilada y de Vulkan en el registro; resolución esperada.
- Cantidad positiva y coherente de operaciones de dibujo.
- Las dos imágenes tienen contenido útil, no una pantalla negra/monocromática.
- Revisión visual de textos, márgenes, transparencia, reflejos UV, estado seleccionado y variante PS5.
- Si cambia APT, comprobar ID válido, ID inválido y HOME → juego → HOME usando el mismo perfil.

Los FPS headless no están limitados a la temporización normal. No usarlos como garantía de velocidad de todos los juegos.

## 10. Compilar el motor cuando se cambian servicios

Fuentes locales:
- Zakuro: `fuentes\zakuro`, base `d03127d03eb489eb1cebb0ef48bbc68bf4877dd8`.
- 3dsrecomp: `fuentes\3dsrecomp`, base `c3f21f94ba50d688025febc8974ff348d471b587`.
- Orígenes Git: `https://github.com/fearkov/zakuro.git` y `https://github.com/fearkov/3dsrecomp.git`.

La revisión Git base no incluye todos los cambios locales. Hay archivos sin seguimiento importantes, como `am.rs` y `mic.rs`. Conservarlos también; un `git diff` aislado no es un respaldo suficiente. La copia de código adjunta y su inventario incluyen esos archivos.

```powershell
& "$taskRoot\codigo\Construir-HOME.ps1"
if ($LASTEXITCODE -ne 0) { throw 'Compilación fallida' }
& "$taskRoot\codigo\Verificar-regresiones.ps1"
if ($LASTEXITCODE -ne 0) { throw 'Regresiones fallidas' }
```

`Construir-HOME.ps1` usa Rust/LLVM portátiles en F:, Cargo offline/locked, objetivo en `construccion\home`, tres trabajos y optimización O1. El ejecutable resultante queda en `construccion\home\release\zakuro.exe`. No sobrescribe por sí solo el motor de juegos.

`Verificar-regresiones.ps1` construye el ejemplo `revision_regresiones.rs` contra las bibliotecas recién construidas. Las siete regresiones cubren configuración, memoria/archivos/salida, handoff, MIC y estado de consola según el código del ejemplo.

Probar primero el ejecutable nuevo contra una copia de datos con `--headless 1200 --mute --rasterizer hardware`. Mantener el antiguo `motor\zakuro-home.exe` hasta que las capturas y regresiones sean válidas. No sustituir `motor\zakuro-juegos.exe` para una mejora visual del HOME.

Atención: el antiguo `codigo\verificar_home.py` copia el motor recién construido a `motor\zakuro-home.exe` y usa `HOME\datos`, el perfil real. No es el tester aislado de texturas; no ejecutarlo a ciegas durante una sesión del usuario.

## 11. Recompilar la DLL del HOME

Para cambiar solo PNG no se recompila ni el motor ni la DLL. Si cambia el recompilador o el archivo fuente del título, preparar una carpeta nueva en `compilados`, conservando la anterior.

El wrapper `herramientas\clang-home.exe`, cuyo código es `codigo\ClangHome.cs`, cambia únicamente la opción -O2 a -O1 para reducir el coste de compilar el HOME. No parchea el C generado.

```powershell
$env:TEMP="$taskRoot\HOME\temporal"
$env:TMP=$env:TEMP
$env:CC="$taskRoot\herramientas\clang-home.exe"
$taskHome='F:\Seagate\3ds\Logica\HOME-original\Citra\user\nand\00000000000000000000000000000000\title\00040030\00008f02\content\0000008a.app'
$taskOutput="$taskRoot\compilados\HOME-prueba-nueva"
if (Test-Path -LiteralPath $taskOutput) { throw 'Usa una carpeta nueva' }
& "$taskRoot\motor\3dsrecomp.exe" build $taskHome $taskOutput
if ($LASTEXITCODE -ne 0) { throw 'Falló la DLL del HOME' }
```

El `build` genera C y produce la DLL con la herramienta configurada. Conservar los registros. No editar direcciones fijas ni hacer que un bloque ARM devuelva éxito para saltarse un bloqueo. Identificar primero qué servicio, archivo, espera o protocolo falta.

`codigo\Construir-Puente.ps1` reconstruye el recompilador y el lanzador C#; produce `motor\Puente-nuevo.exe`. No instalarlo encima del acceso raíz hasta validar y respaldar. Las rutas de DLL y motor usadas por HOME están en `iniciar_home.py`.

## 12. Instalación y recuperación

Cada instalación debe registrar huellas y guardar el pack anterior. Los PNG se cargan bajo demanda y el mapeo se lee al arrancar. Preparar y probar todo primero. Cambiar los archivos nuevos y el mapeo; pedir como máximo un cierre/reinicio para verlos. No matar Citra, Java ni otras sesiones del usuario.

El paquete raster se instala con `HOME-HD-PC\codigo\instalar_raster.py`. Su informe `registros\instalacion-raster.json` indica el respaldo exacto. No tocar `originales`, el HOME.app ni los archivos de juegos para instalar una imagen HD.

Para volver a la etapa anterior de esta entrega, con el HOME cerrado, restaurar el `pack.json` del respaldo indicado por ese informe. Los PNG de la etapa anterior permanecen en su carpeta, por lo que no hace falta reconstruirlos. Para volver a una versión anterior del motor, restaurar conjuntamente motor, DLL y scripts del respaldo correspondiente; no mezclar al azar sus perfiles.

Respaldo de la reparación funcional: `respaldos\instalacion-HOME-20261019-192747`.
Respaldo anterior a la primera instalación HD: `respaldos\HOME-HD-PC-20261019-200746`.
Los nuevos respaldos raster tienen fecha propia y figuran en su informe.

## 13. Diagnóstico rápido

| Síntoma | Comprobar antes de modificar código |
|---|---|
| Pantalla negra sin dibujos | DLL y ROM correctas, perfil/caché válido, MIC, fallo fatal y framebuffers |
| Dibuja pero A no responde | PTMSYSM 0x0811, estado de tapa, replay heredado y mapeo del mando |
| Faltan juegos | Archivos presentes, catálogo AM, tamaños/orden IPC, región de iconos en copias y caché |
| Vuelve negro después de abrir/cerrar | Anillo MIC y espera del hilo principal; no restaurar datos entre cada prueba |
| PNG no aparece | Hash nativo correcto, pack.json, título, nombres, registro de carga y reinicio |
| Cuatro X o flecha duplicada | Recurso pensado para una mitad/cuarto y reflejo UV del HOME |
| Recuadro blanco o icono invisible | Formato alpha/luminancia y RGB de píxeles transparentes |
| Halos negros | RGB de transparencia incorrecto o máscara alpha incompatible con el dibujo |
| Se revierten los ajustes | Proceso abierto guardó su TOML; revisar también perfil-pc.json |
| Iconos asoman por los extremos | Es normal en el carrusel; comparar captura nativa sin sustituciones |

## 14. Límites y trabajo pendiente

No está resuelto el arranque desde un perfil de consola totalmente vacío. No se garantiza la compatibilidad completa de todos los títulos ni servicios en línea. El micrófono devuelve silencio. BBS sigue sin ser Minecraft. No se ha portado Java/Fabric a 3DS. Las ilustraciones de juegos y el contenido 3D quedan fuera de esta entrega.

Quedan pictogramas secundarios, marcos y paneles por recrear como imágenes. Al ampliar cobertura, incorporar una textura cada vez y probar estados normales, seleccionados y PS5. No afirmar que todo el HOME es HD porque la fuente y seis iconos lo sean.

## 15. Por dónde continuar con Antigravity

Leer primero esta guía, luego `CONTINUAR-ANTIGRAVITY.md`, `ESTADO-ACTUAL.json`, `HOME-HD-PC\registros\instalacion-raster.json` y las capturas de la prueba raster final. El ZIP de código sirve para conservar el estado de los fuentes; no contiene los recursos propietarios de Nintendo ni sustituye los datos locales necesarios para arrancar.

La siguiente mejora recomendada es otro recurso 2D del HOME, con PNG de referencia y prueba aislada. Conservar los iconos de juegos, la temporización de animaciones y los modelos 3D. No recompilar Rust por cambiar una imagen. Ante un fallo real, localizar su causa antes de agregar respuestas ficticias o reinicios automáticos.
