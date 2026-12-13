from pathlib import Path
import hashlib,json,shutil,datetime,zipfile
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();source=R/'construccion/home/release/zakuro.exe';digest=sha(source)
tests=[]
for mode in ['resume','ps','dialog','close','cancel','switch']:
 p=Q/('native-'+mode)/'resultado.json';row=json.loads(p.read_text());assert row['passed'] and row['engine_sha256']==digest;tests.append(str(p))
gui=json.loads((Q/'resultado-gui.json').read_text());assert gui['passed'] and gui['engine_sha256']==digest;tests.append(str(Q/'resultado-gui.json'))
assert 'else if let Some(game)=&self.suspended{egui::Window::new("Programa suspendido")' not in (R/'fuentes/zakuro/crates/zakuro/src/session.rs').read_text()
B=Path((R/'temporal/respaldo-home-nativo.txt').read_text());preserve=[R/'motor/zakuro-home.exe',R/'motor/zakuro-juegos.exe',R/'configuracion/zakuro/settings.toml',R/'HOME/configuracion/zakuro/settings.toml',R/'HOME/datos/mods/0004003000008F02/textures/pack.json'];hashes={str(p):sha(p) for p in preserve}
target=R/'motor/zakuro-sesion.exe';assert sha(target)==sha(B/'zakuro-sesion.exe'),'El motor instalado cambio durante las pruebas';temp=target.with_suffix('.native.tmp');shutil.copy2(source,temp);temp.replace(target);assert sha(target)==digest;assert all(sha(Path(p))==v for p,v in hashes.items())
report={'installed':True,'date':datetime.datetime.now().isoformat(timespec='seconds'),'engine':str(target),'engine_sha256':digest,'backup':str(B),'tests':tests,'regressions':'7/7 passed','ui':'Original HOME renders suspended title, resume and close confirmation; separate suspended-program overlay removed','unchanged':hashes,'limits':'HOME still cold-boots inside same window; game remains in RAM. Suspension is not persistent across app exit.'}
(R/'HOME/registros/instalacion-home-nativo.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
D=R/'Documentacion';doc=D/'HOME-SUSPENSION-ORIGINAL.md';doc.write_text('''# Suspensión con la interfaz original del HOME

## Resultado actual

La tarjeta «Programa suspendido», el icono, el nombre, los botones «Salir»/«Reanudar», el diálogo «¿Seguro que quieres cerrar este programa?» y sus animaciones los dibuja el HOME original. Se eliminó el recuadro de egui que mostraba el estado por fuera. La pantalla de preparación AOT sigue siendo del puente, porque el HOME de Nintendo no conoce esa compilación para PC.

PS sobre un juego conserva el Running real en Session.suspended y carga HOME en la misma ventana. El registro de APT se sincroniza con el ID del juego que existe en memoria; no se inventa un programa. HOME recibe WakeupByPause (11) del Application (0x300), y consulta IsRegistered/GetAppletInfo para conocer título, medio SD, carga y atributos. La UI original muestra la suspensión por sí misma.

PS dentro del HOME genera una notificación HOME (1), consumida por InquireNotification, y el HOME ejecuta su recorrido de reanudación. También se puede tocar su botón «Reanudar». LeaveHomeMenu (0x002E) solicita al supervisor restaurar el Running conservado; no se reinicia el juego. El contador de fotogramas demuestra que no avanzó durante la pausa. No se escriben direcciones fijas en la RAM para forzar la UI.

«Salir» abre el diálogo original. Cancelar conserva el suspendido. Aceptar provoca OrderToCloseApplication (0x0021): el supervisor libera el System del juego y comunica WakeupByExit (10) al HOME, que vuelve a su estado sin aplicación registrada. Los datos no guardados se pierden, tal como advierte el diálogo nativo. El cierre se realiza por el supervisor, no se ha implementado un kernel de Nintendo compartido entre ambos System.

Al elegir otro juego, el HOME original pide cerrar el anterior y después envía StartApplication con el nuevo ID. El puente recibe ese ID validado y carga su DLL AOT. No aparece la confirmación adicional del puente en este recorrido. Si el nuevo título todavía requiere preparación, se muestra el icono SMDH/nombre y una animación de actividad. Cancelar después de haber aceptado el cierre nativo no recupera el juego cerrado.

## Archivos y mantenimiento

- fuentes/zakuro/crates/zakuro-core/src/services/apt.rs: campos suspended_application y supervisor_action; registro de app y parámetros, notificación HOME y órdenes nativas.
- fuentes/zakuro/crates/zakuro/src/session.rs: conservación de Running, registro en HOME, consumo de órdenes, eliminación del recuadro externo y pruebas nativas.
- fuentes/zakuro/crates/zakuro/src/lib.rs: entrada del modo de prueba y hooks ya existentes de sesión.
- codigo/probar_home_nativo.py: captura antes/después y acciones de toque reproducidas; modos resume, ps, dialog, close, cancel y switch.
- codigo/probar_sesion_gui.py: selección desde HOME, dispositivo Vulkan/ventana compartidos y comprobación de ambos framebuffers.

Construir con codigo/Construir-HOME.ps1 (offline/locked, herramientas portátiles en F). Las variables PUENTE_NATIVE_HOME_PROBE, PUENTE_NATIVE_HOME_ACTION y PUENTE_NATIVE_HOME_REPLAY son exclusivamente de pruebas. No activarlas en el acceso normal. La ruta habitual sigue siendo F:\\Seagate\\3ds\\Puente.exe y el motor activo es motor/zakuro-sesion.exe. Los motores anteriores y la configuración de juegos se conservaron.

## Límites

El HOME todavía vuelve a arrancar dentro de la misma ventana al suspender. No es todavía un HOME caliente residente permanentemente ni un APT/kernel completo para todos los applets. El juego sí permanece intacto en RAM/GPU. Cerrar Zakuro elimina la suspensión; guardar normalmente antes de salir. Esta corrección no cambia juegos, iconos de juegos, firmware ni ROMs.

## Referencias de protocolo

Las identificaciones de los comandos y señales se contrastaron con las implementaciones públicas, sin copiar una interfaz visual:

- [libctru APT](https://github.com/devkitPro/libctru/blob/master/libctru/source/services/apt.c)
- [Azahar: tabla APT](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/apt/apt_a.cpp)
- [Azahar: estados/señales](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/apt/applet_manager.h)

## Evidencias de esta instalación

'''+json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=D/'SESION-INTEGRADA.md';s=p.read_text();p.write_text('> Actualización: la suspensión ahora usa la UI original del HOME. Leer HOME-SUSPENSION-ORIGINAL.md; la descripción del recuadro del supervisor que sigue es histórica y fue reemplazada.\n\n'+s,encoding='utf-8')
p=D/'CONTINUAR-ANTIGRAVITY.md'
with p.open('a',encoding='utf-8') as f:f.write('\n\n## Corrección: suspensión del propio HOME\nLeer HOME-SUSPENSION-ORIGINAL.md. El usuario rechazó el recuadro externo; ya se eliminó. APT registra el juego real y entrega WakeupByPause; el HOME muestra su tarjeta y diálogos nativos. PS dentro de HOME entrega notificación 1; sus órdenes 0x2E y 0x21 reanudan/cierran. Los seis modos de prueba nativa y la ventana Vulkan pasaron, junto a siete regresiones. Motor SHA-256: '+digest+'. Respaldo: '+str(B)+'. No restaurar la antigua tarjeta egui. El HOME sigue con arranque frío, no fingir que ya reside caliente.\n')
p=D/'ESTADO-ACTUAL.json';state=json.loads(p.read_text());state['suspension_original_home']=report;state['sesion_integrada']['engine_sha256']=digest;p.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
with (R/'CAMBIOS.md').open('a',encoding='utf-8') as f:f.write('\n\n## Suspensión con HOME original\nEliminada la tarjeta externa. APT comunica el juego real suspendido y el propio HOME muestra Reanudar/Salir y su confirmación. PS pasa por notificación nativa; las órdenes del menú restauran/liberan el juego. Pruebas: resume, ps, dialog, close, cancel, switch, ventana única y siete regresiones. Ver Documentacion/HOME-SUSPENSION-ORIGINAL.md.\n')
files=list((R/'codigo').glob('*.py'))+list((R/'codigo').glob('*.ps1'))+list((R/'fuentes/zakuro/crates/zakuro/src').glob('*.rs'))
files += [R/'fuentes/zakuro/crates/zakuro-core/src/services'/n for n in ['apt.rs','fs.rs','am.rs','mic.rs']]
files += [R/'fuentes/zakuro/Cargo.toml',R/'fuentes/zakuro/Cargo.lock',R/'fuentes/zakuro/crates/zakuro/Cargo.toml',doc,D/'SESION-INTEGRADA.md',D/'CONTINUAR-ANTIGRAVITY.md',D/'ESTADO-ACTUAL.json',R/'HOME/registros/instalacion-home-nativo.json']+[Path(p) for p in tests]
z=D/'CODIGO-HOME-SUSPENSION-NATIVA-20261020.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as out:
 for p in files:
  if p.is_file():out.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(z) as check:assert check.testzip() is None
print(json.dumps(report,ensure_ascii=False),flush=True)
