> Actualización 21-10-2026: la ruta habitual ya conserva el HOME residente y usa su animación nativa. Ver [TRANSICION-HOME-NATIVA.md](TRANSICION-HOME-NATIVA.md). Las limitaciones de reinicio descritas abajo corresponden a la versión anterior.

> Actualización de carga y suspensión: ver [CARGA-AUTOMATICA-HOME.md](CARGA-AUTOMATICA-HOME.md). El motor de la próxima apertura es `motor/zakuro-sesion-carga.exe`; el anterior queda conservado.

# Suspensión con la interfaz original del HOME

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

Construir con codigo/Construir-HOME.ps1 (offline/locked, herramientas portátiles en F). Las variables PUENTE_NATIVE_HOME_PROBE, PUENTE_NATIVE_HOME_ACTION y PUENTE_NATIVE_HOME_REPLAY son exclusivamente de pruebas. No activarlas en el acceso normal. La ruta habitual sigue siendo F:\Seagate\3ds\Puente.exe y el motor activo es motor/zakuro-sesion.exe. Los motores anteriores y la configuración de juegos se conservaron.

## Límites

El HOME todavía vuelve a arrancar dentro de la misma ventana al suspender. No es todavía un HOME caliente residente permanentemente ni un APT/kernel completo para todos los applets. El juego sí permanece intacto en RAM/GPU. Cerrar Zakuro elimina la suspensión; guardar normalmente antes de salir. Esta corrección no cambia juegos, iconos de juegos, firmware ni ROMs.

## Referencias de protocolo

Las identificaciones de los comandos y señales se contrastaron con las implementaciones públicas, sin copiar una interfaz visual:

- [libctru APT](https://github.com/devkitPro/libctru/blob/master/libctru/source/services/apt.c)
- [Azahar: tabla APT](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/apt/apt_a.cpp)
- [Azahar: estados/señales](https://github.com/azahar-emu/azahar/blob/master/src/core/hle/service/apt/applet_manager.h)

## Evidencias de esta instalación

{
  "installed": true,
  "date": "2026-10-20T01:55:05",
  "engine": "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-sesion.exe",
  "engine_sha256": "5357590ea33f041cec3257c958537beb4b1f02aedea264eb5bea91b0256d7ad8",
  "backup": "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\respaldos\\home-nativo-20261020-013705",
  "tests": [
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-resume\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-ps\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-dialog\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-close\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-cancel\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-switch\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-gui.json"
  ],
  "regressions": "7/7 passed",
  "ui": "Original HOME renders suspended title, resume and close confirmation; separate suspended-program overlay removed",
  "unchanged": {
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-home.exe": "123d7c895ad99bdf13e9607c1e94b76d60b0c0628be00c6bc957ef1389a82d06",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-juegos.exe": "c2ac08ac40272284c25e2b15d0877d08718c89daf1ec6127e6eb181a2eb51f97",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\configuracion\\zakuro\\settings.toml": "6753402a02264472038d5d4f8b8fb3d13715bfb2986de1bce15c1876a5338fa2",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\configuracion\\zakuro\\settings.toml": "b8ff028cc433f60e62859110226d77971d188b2988a3b8de7a808696b434ec24",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\datos\\mods\\0004003000008F02\\textures\\pack.json": "df8dd224be691252fe9458f8d7535ab5ccd8afa7ccc5c980e76068324a8906eb"
  },
  "limits": "HOME still cold-boots inside same window; game remains in RAM. Suspension is not persistent across app exit."
}
