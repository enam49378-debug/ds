from pathlib import Path
import json, hashlib, shutil, datetime, zipfile
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada'
engine=R/'construccion/home/release/zakuro.exe'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
digest=sha(engine)
reports=[Q/'transicion-nativa-final/resultado.json',Q/'resultado-gui-carga.json',Q/'native-cycles/resultado.json',Q/'native-close/resultado.json',Q/'native-switch/resultado.json']
for p in reports:
    report=json.loads(p.read_text(encoding='utf-8'))
    assert report.get('passed'),f'No pasó {p}'
    assert report.get('engine_sha256')==digest,f'Otro motor en {p}'
reg=R/'HOME/registros/regresiones-transicion-home-final.log'
assert 'All ten regression checks passed.' in reg.read_text(encoding='utf-8',errors='replace')
assert 'PUENTE_HOME_INTERPRETER_WAKE' not in (R/'fuentes/zakuro/crates/zakuro/src/session.rs').read_text(encoding='utf-8')
baseline={
    'motor/zakuro-sesion-carga.exe':'d07b3ad01cefc1d8e4a638605cbbb01abb11e63d4c4d240ff6c2f4af58393515',
    'motor/zakuro-juegos.exe':'c2ac08ac40272284c25e2b15d0877d08718c89daf1ec6127e6eb181a2eb51f97',
    'HOME/datos/mods/0004003000008F02/textures/pack.json':'df8dd224be691252fe9458f8d7535ab5ccd8afa7ccc5c980e76068324a8906eb',
    'configuracion/zakuro/settings.toml':'6753402a02264472038d5d4f8b8fb3d13715bfb2986de1bce15c1876a5338fa2',
}
for name,expected in baseline.items():assert sha(R/name)==expected,f'Cambió {name}; revisar antes de instalar'
backup=Path((R/'temporal/respaldo-transicion-home.txt').read_text(encoding='utf-8'))
launcher=R/'codigo/iniciar_home.py'
text=launcher.read_text(encoding='utf-8')
assert 'motor/zakuro-sesion-carga.exe' in text
target=R/'motor/zakuro-sesion-transicion.exe'
assert not target.exists() or sha(target)==digest,'Ya existe otro motor de transición; conservarlo antes de instalar'
shutil.copy2(engine,target);assert sha(target)==digest
launcher.write_text(text.replace('motor/zakuro-sesion-carga.exe','motor/zakuro-sesion-transicion.exe',1),encoding='utf-8')
for name,expected in baseline.items():assert sha(R/name)==expected
report={'installed':True,'date':datetime.datetime.now().isoformat(timespec='seconds'),'entry':r'F:\Seagate\3ds\Puente.exe',
    'engine':str(target),'engine_sha256':digest,'backup':str(backup),'tests':[str(p) for p in reports],
    'core_regressions':str(reg),'original_home_animation':True,'resident_home':True,'same_window':True,
    'activation':'Next opening of Puente.exe; existing user session not interrupted','preserved':baseline}
(R/'HOME/registros/instalacion-transicion-home.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
D=R/'Documentacion';doc=D/'TRANSICION-HOME-NATIVA.md'
doc.write_text(f'''# Transición nativa del HOME — 21 de octubre de 2026

Esta actualización sustituye el regreso en frío y el fundido del supervisor por la animación que dibuja el HOME original. Se conserva el mismo `App`, la ventana, su tamaño y el dispositivo Vulkan. La pantalla de «Programa suspendido» sigue perteneciendo al HOME de Nintendo.

## Instalación y activación

- Entrada habitual: `F:\\Seagate\\3ds\\Puente.exe`.
- Motor: `{target}`.
- SHA-256: `{digest}`.
- Copia de seguridad: `{backup}`.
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

'''+'\n'.join(f'- `{p.relative_to(R)}`' for p in reports)+f'''
- `{reg.relative_to(R)}`: diez regresiones, incluido audio, cierre/reapertura de eventos y límites/formato de captura.

La prueba visual selecciona Mario con un replay del HOME original, suspende por la misma función de PS y reanuda mediante la notificación física APT. Comprueba que el juego queda congelado y que identificador, tamaño, maximización y modo de pantalla de la ventana no cambian. Guarda la secuencia de fotogramas para revisión. Las pruebas usan copias aisladas de datos y configuración en F:, no las partidas del usuario.

No equivale a una prueba completa de todos los juegos. Los avisos de servicios de red sin conexión siguen siendo esperables.

## Construcción y reversión

Construir con `codigo/Construir-HOME.ps1`, sin red, y ejecutar las pruebas antes de instalar. El enlazador de este disco puede tardar varios minutos aunque tenga poco uso de CPU; no confundirlo con un bloqueo.

Para revertir el motor, cambiar en `codigo/iniciar_home.py` únicamente `motor/zakuro-sesion-transicion.exe` por `motor/zakuro-sesion-carga.exe`, cerrar Puente normalmente y volverlo a abrir. El motor anterior se conserva y no hace falta restaurar partidas.

La ABI de las DLL AOT no se cambió: se reutilizan las compilaciones verificadas. Si se cambia `recomp_abi::Context` o sus callbacks en otra tarea, habrá que revisar la identidad de caché y recompilar; un hash de archivo por sí solo no garantiza compatibilidad ABI.
''',encoding='utf-8')
state_path=D/'ESTADO-ACTUAL.json';state=json.loads(state_path.read_text(encoding='utf-8'))
state['date']='2026-10-21';state['transicion_home_nativa']=report
state['current_engine']=str(target);state['current_engine_sha256']=digest
for key in ['sesion_integrada','suspension_original_home','carga_automatica_home']:
    if isinstance(state.get(key),dict):state[key]['current_engine']=str(target);state[key]['current_engine_sha256']=digest;state[key]['latest_document']='TRANSICION-HOME-NATIVA.md'
state_path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
handoff=D/'CONTINUAR-ANTIGRAVITY.md'
with handoff.open('a',encoding='utf-8') as f:f.write(f'\n\n## 21-10-2026: transición del HOME residente\n\nLeer primero [TRANSICION-HOME-NATIVA.md](TRANSICION-HOME-NATIVA.md). Motor actual: `motor/zakuro-sesion-transicion.exe`, SHA-256 `{digest}`. Se repararon DSP sleep/wakeup, copias de handles y GetCaptureInfo. La animación es del HOME original y mantiene ventana/contexto. Tomodachi no se ha ajustado todavía.\n')
for name in ['CARGA-AUTOMATICA-HOME.md','HOME-SUSPENSION-ORIGINAL.md']:
    p=D/name;s=p.read_text(encoding='utf-8');p.write_text('> Actualización 21-10-2026: la ruta habitual ya conserva el HOME residente y usa su animación nativa. Ver [TRANSICION-HOME-NATIVA.md](TRANSICION-HOME-NATIVA.md). Las limitaciones de reinicio descritas abajo corresponden a la versión anterior.\n\n'+s,encoding='utf-8')
with (R/'CAMBIOS.md').open('a',encoding='utf-8') as f:f.write('\n\n## 21-10-2026 — PS y animación original del HOME\n\nHOME residente, captura real mediante APT/GetCaptureInfo y presentación continua en la misma ventana. Reparados DSP dormir/despertar y eventos cerrados al reabrir servicios. Preparación automática y partidas conservadas. Ver Documentacion/TRANSICION-HOME-NATIVA.md.\n')
sources=[
    'fuentes/zakuro/crates/zakuro/src/session.rs','fuentes/zakuro/crates/zakuro/src/lib.rs',
    'fuentes/zakuro/crates/zakuro-core/src/lib.rs','fuentes/zakuro/crates/zakuro-core/src/kernel/mod.rs',
    'fuentes/zakuro/crates/zakuro-core/src/kernel/object.rs','fuentes/zakuro/crates/zakuro-core/src/kernel/svc.rs',
    *['fuentes/zakuro/crates/zakuro-core/src/services/'+n+'.rs' for n in ['apt','dsp','nim','hid','gsp','srv']],
    'fuentes/zakuro/crates/zakuro-core/examples/revision_regresiones.rs',
    'fuentes/zakuro/Cargo.toml','fuentes/zakuro/Cargo.lock',
    'codigo/iniciar_home.py','codigo/Construir-HOME.ps1','codigo/Verificar-regresiones.ps1',
    'codigo/probar_transicion_home.py','codigo/probar_home_nativo.py','codigo/probar_gui_carga.py',
    'codigo/instalar_transicion_home.py','codigo/validar_transicion_home.py',
    'Documentacion/TRANSICION-HOME-NATIVA.md','Documentacion/CONTINUAR-ANTIGRAVITY.md',
]
package=D/'CODIGO-TRANSICION-HOME-20261021.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
    for name in sources:z.write(R/name,name)
with zipfile.ZipFile(package) as z:assert z.testzip() is None
print(json.dumps({'installed':True,'engine':str(target),'sha256':digest,'documentation':str(doc),'backup':str(backup)},ensure_ascii=False),flush=True)
