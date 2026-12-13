# Transición nativa del HOME — 21 de octubre de 2026

Esta actualización sustituye el regreso en frío y el fundido del supervisor por la animación que dibuja el HOME original. Se conserva el mismo `App`, la ventana, su tamaño y el dispositivo Vulkan. La pantalla de «Programa suspendido» sigue perteneciendo al HOME de Nintendo.

## Instalación y activación

- Entrada habitual: `F:\Seagate\3ds\Puente.exe`.
- Motor: `F:\Seagate\3ds\Logica\Puente-3DS\motor\zakuro-sesion-transicion.exe`.
- SHA-256: `73b08511109c6cd58dd64468562bff6309239461ef10289366f1bad8f9eef1b3`.
- Copia de seguridad: `F:\Seagate\3ds\Logica\Puente-3DS\respaldos\transicion-home-20261021-122657`.
- Informe: `HOME/registros/instalacion-transicion-home.json`.

Se activa al volver a abrir Puente. El instalador no cierra la sesión que el usuario mantiene abierta. No cambia ROM, partidas, DLL de juegos compiladas, iconos ni el pack de texturas del HOME. HOME mantiene 6× y los juegos 4×; no se ha ajustado Tomodachi Life en esta tarea.

## Flujo real

1. El HOME recibe la selección del juego mediante su propio código y APT. `StartApplication` valida el catálogo y deja una solicitud local.
2. El supervisor deja que el HOME termine su animación de salida, `WakeupApplication` y `NotifyToWait`. Solo entonces guarda ese `Running` en `Session.resident_home`. No lo destruye ni lo marca como un proceso terminado.
3. El juego se abre en el mismo `App`. La preparación automática y su panel con icono/progreso siguen usando `preparar_sesion.py`, un trabajo independiente y la verificación de SHA.
4. Al pulsar PS (o la tecla HOME), el `Running` real del juego pasa a `Session.suspended`. CPU, RAM, GPU y contador de fotogramas se conservan; ese juego no se ejecuta mientras el usuario navega por HOME.
5. Se lee la imagen real de Vulkan para cada LCD. APT requiere esas capturas a dimensiones de LCD: 400×240 y 320×240. Se convierten a RGB8 en mosaicos Morton, con la orientación de LCD, en el área estándar de captura de VRAM. Son una vista previa, no el estado usado para reanudar.
6. APT registra el ID real del juego y entrega `WakeupByPause` al HOME que ya estaba inicializado. El HOME obtiene la descripción de captura por `GetCaptureInfo` (`0x004A`) y dibuja su propia transición, tarjeta e iconos. El presentador evita saltarse fotogramas durante esa animación.
7. Al volver a pulsar PS dentro del HOME, se notifica a su hilo APT. El propio menú ejecuta `LeaveHomeMenu`, y el supervisor devuelve exactamente el `Running` suspendido. El HOME vuelve a quedar guardado para el siguiente regreso.

La ruta excepcional sin un HOME residente aún puede iniciar una copia en frío. Conserva la espera de seguridad para ese caso. La ruta habitual desde Puente utiliza la instancia residente y no oculta sus primeros 180 fotogramas.

## Correcciones que hicieron posible la reactivación

### DSP: respuesta de dormir/despertar

Antes, `STATE_SLEEP` y `STATE_WAKEUP` solo cambiaban un booleano. El SDK del HOME espera también la tabla de 15 estructuras del firmware. Sin ella, restauraba estructuras de audio usando palabras antiguas de la pila: aparecían escrituras inválidas y un error fatal. Ahora ambas respuestas restablecen la cola y publican la tabla. Cada `System` ya conserva su propio estado DSP. `LoadComponent` también devuelve el descriptor y la dirección del buffer que recibió.

La comparación de contrato se hizo con [el DSP HLE de Azahar](https://github.com/azahar-emu/azahar/blob/master/src/audio_core/hle/hle.cpp) y [LoadComponent](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/dsp/dsp_dsp.cpp).

### Handles: el servicio conserva su referencia

El primer fallo restante era `NIM:background`: el HOME cerraba su handle al abrir el juego y NIM devolvía el mismo número cerrado al regresar. La corrección introduce `Kernel::copy_service_handle`: los handles internos se conservan en el servicio; el título recibe y puede cerrar su propia copia. Se aplica a NIM, SRV, HID, GSP y los handles persistentes de APT, incluida la fuente compartida.

No se fuerza éxito en esperas de handles inválidos ni se parchean direcciones de código del HOME. La regresión cierra y vuelve a pedir las copias tres veces.

### Captura y presentación

No bastaba con escribir los píxeles: faltaba `GetCaptureInfo` (`0x004A`), distinto de `ReceiveCaptureBufferInfo` (`0x0041`). Se devuelve el formato real de 32 bytes al buffer estático del llamante. Sin esa respuesta, la animación interpretaba mal la imagen del juego.

La disposición de captura sigue [libctru APT](https://github.com/devkitPro/libctru/blob/master/libctru/source/services/apt.c) y [APT de Azahar](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/apt/apt.cpp). Se eliminó el velo negro de egui: la transición visible procede del HOME.

## Dónde editar

- `fuentes/zakuro/crates/zakuro/src/session.rs`: supervisor, instancia residente, captura Vulkan, pausa/reanudación, pruebas de transición.
- `fuentes/zakuro/crates/zakuro/src/lib.rs`: bucle de emulación y presentación; respeta todos los fotogramas de la transición.
- `fuentes/zakuro/crates/zakuro-core/src/services/apt.rs`: handoff al terminar la salida, captura, señales y acciones del HOME original.
- `fuentes/zakuro/crates/zakuro-core/src/services/dsp.rs`: tabla de estructuras de audio en dormir/despertar.
- `fuentes/zakuro/crates/zakuro-core/src/kernel/mod.rs`: copia de handles internos; servicios APT, NIM, HID, GSP y SRV usan ese contrato.
- `codigo/iniciar_home.py`: ejecutable que se usa en el próximo arranque.

Las imágenes HD, fuentes e iconos siguen en el pack documentado en `HUD-FIEL-V5.md`. Esta tarea no redibuja su diseño. No reemplazar la tarjeta suspendida original por una ventana de egui, no reiniciar HOME al pulsar PS y no reintroducir un fundido de toda la ventana.

## Verificación

Los informes siguientes corresponden al SHA del ejecutable instalado:

- `HOME\revision-pruebas\sesion-integrada\transicion-nativa-final\resultado.json`
- `HOME\revision-pruebas\sesion-integrada\resultado-gui-carga.json`
- `HOME\revision-pruebas\sesion-integrada\native-cycles\resultado.json`
- `HOME\revision-pruebas\sesion-integrada\native-close\resultado.json`
- `HOME\revision-pruebas\sesion-integrada\native-switch\resultado.json`
- `HOME\registros\regresiones-transicion-home-final.log`: diez regresiones, incluido audio, cierre/reapertura de eventos y límites/formato de captura.

La prueba visual selecciona Mario con un replay del HOME original, suspende por la misma función de PS y reanuda mediante la notificación física APT. Comprueba que el juego queda congelado y que identificador, tamaño, maximización y modo de pantalla de la ventana no cambian. Guarda la secuencia de fotogramas para revisión. Las pruebas usan copias aisladas de datos y configuración en F:, no las partidas del usuario.

No equivale a una prueba completa de todos los juegos. Los avisos de servicios de red sin conexión siguen siendo esperables.

## Construcción y reversión

Construir con `codigo/Construir-HOME.ps1`, sin red, y ejecutar las pruebas antes de instalar. El enlazador de este disco puede tardar varios minutos aunque tenga poco uso de CPU; no confundirlo con un bloqueo.

Para revertir el motor, cambiar en `codigo/iniciar_home.py` únicamente `motor/zakuro-sesion-transicion.exe` por `motor/zakuro-sesion-carga.exe`, cerrar Puente normalmente y volverlo a abrir. El motor anterior se conserva y no hace falta restaurar partidas.

La ABI de las DLL AOT no se cambió: se reutilizan las compilaciones verificadas. Si se cambia `recomp_abi::Context` o sus callbacks en otra tarea, habrá que revisar la identidad de caché y recompilar; un hash de archivo por sí solo no garantiza compatibilidad ABI.

## Arranque habitual verificado

Se abrió la versión instalada desde `F:\Seagate\3ds\Puente.exe` y se confirmó el HOME a 6× en la RTX 3070 Ti. El usuario abrió después Tomodachi Life, sin sustituir la ventana ni ejecutar otro motor.

El lanzador normal descarta las variables de QA y reproducción antes de crear su manifiesto. Esto incluye las variables presentes pero vacías: `ZAKURO_REPLAY=""` hacía que el motor intentara leer una ruta vacía. Para pruebas/replays, usar los scripts de QA que invocan el motor directamente con datos aislados. La verificación de este recorrido está en `HOME/registros/instalacion-transicion-home.json`.
