> Actualización 21-10-2026: la ruta habitual ya conserva el HOME residente y usa su animación nativa. Ver [TRANSICION-HOME-NATIVA.md](TRANSICION-HOME-NATIVA.md). Las limitaciones de reinicio descritas abajo corresponden a la versión anterior.

# Preparación automática y transición estable del HOME

## Funcionamiento

Al abrir un título desde el HOME original, el supervisor comprueba su DLL AOT. Si falta en el plan, inicia `codigo/preparar_sesion.py` con el ID, la ruta del plan de esa sesión y una carpeta exclusiva de tarea. El juego se analiza y compila en F:. Al terminar, el supervisor valida ID, ruta y SHA-256 antes de cargar la biblioteca en la misma ventana. La caché válida se reutiliza en aperturas posteriores.

Cada tarea escribe en `temporal/session-jobs/<pid>-<tiempo>/`: `prepare.log`, `status.toml`, `error.txt`, `ready.toml` y, si corresponde, `cancel`. Ya no depende de un único resultado/cancelación global ni de un plan de producción fijo para las pruebas. Si otro proceso ocupa el compilador, espera con un estado visible y se puede cancelar. Una DLL ya validada en caché no necesita esperar ese bloqueo. Los errores del trabajador se muestran con la ruta de su registro.

El panel de preparación usa el icono SMDH original y el nombre del juego seleccionado. Anima el icono y una órbita de puntos, sin sustituir el icono instalado. Durante análisis y enlace muestra actividad; durante compilación muestra el número real de archivos completados y su porcentaje. No inventa una estimación de tiempo ni un porcentaje para el análisis. Cancelar desde el panel o con Círculo detiene solo la tarea correspondiente. Después de haber aceptado el cierre nativo del juego anterior, cancelarla no recupera ese juego.

## Suspensión e iconos

PS conserva el `Running` del juego: CPU, RAM y recursos de GPU no avanzan durante la pausa. El HOME original sigue usando la tarjeta nativa «Programa suspendido», su icono y sus botones Salir/Reanudar. El HOME todavía arranca de nuevo: NO se ha instalado la variante residente, porque falló la prueba de reactivación.

Durante los primeros 180 fotogramas de preparación del HOME se sigue presentando el último fotograma real del juego, sin ejecutarlo. No es un vídeo ni un proyector: el frontend presenta los framebuffers que conserva su `Running`. En esa transición se bloquean toques, entradas del juego y audio del HOME aún incompleto. Cuando está preparado se revela su interfaz con un fundido breve. Esto evita mostrar la recarga parcial de los iconos. El juego permanece suspendido hasta que el propio HOME ordena reanudarlo.

## Código y mantenimiento

- `fuentes/zakuro/crates/zakuro/src/session.rs`: solicitudes, tarea, carga, progreso, cancelación, suspensión y preparación visual del HOME.
- `fuentes/zakuro/crates/zakuro/src/lib.rs`: presentación del fotograma retenido y bloqueo de entrada/audio durante la transición.
- `codigo/preparar_sesion.py`: trabajador, bloqueo de compilación, estado y resultado por tarea.
- `codigo/puente.py`: compilación real con 3dsrecomp/Clang y caché existente.
- `codigo/probar_home_nativo.py`: recorridos del HOME original, suspensión repetida y selección de título pendiente.
- `codigo/probar_trabajos_sesion.py`: errores, cancelación y separación de tareas.

Construcción: `codigo/Construir-HOME.ps1`, offline y locked con herramientas en F:. No cambiar el perfil de juegos para arreglar el HOME. Los gráficos del HOME y su pack HD siguen separados de los juegos.

## Límites reales

La primera compilación puede durar bastante y usar CPU/disco: se está generando código para PC, no solo preparando shaders. Haber compilado una DLL no garantiza que todos los servicios de un juego estén implementados. Esta entrega no convierte las ROMs en juegos independientes de la compatibilidad de 3DS ni sustituye sus motores. El juego suspendido solo existe mientras Zakuro está abierto: guardar la partida antes de cerrar.

El informe de instalación y las pruebas están en `HOME/registros/instalacion-carga-home.json`. Allí figuran el motor utilizado en la siguiente apertura, su huella, las pruebas y el respaldo. La ruta para el usuario continúa siendo `F:\Seagate\3ds\Puente.exe`.

El proceso de compilación se inicia con prioridad BelowNormal; la ejecución del juego conserva su prioridad normal. Así la preparación no debe acaparar la CPU que necesita la animación del puente.

## Corrección de acceso a recursos del título

La prueba real de abrir Tomodachi desde el HOME detectó un error «tarjeta retirada» anterior a la compilación: el acceso SD no resolvía una sección ExeFS por su nombre si faltaba el archivo exportado. `fs.rs` ahora lee la sección solicitada desde el título real del catálogo y, para `logo`, contempla su región NCCH con límites comprobados. No se inventan datos ni se altera la ROM. La distinción por nombre de las secciones se contrastó con [la implementación de archivos NCCH de Azahar](https://github.com/azahar-emu/azahar/blob/master/src/core/file_sys/archive_ncch.cpp).

`codigo/probar_gui_carga.py` fuerza que el plan de pruebas no incluya la DLL de Mario, aunque esté en caché: así abre el panel de preparación en la ventana Vulkan real, recibe el resultado del trabajador, suspende y reanuda. `codigo/probar_compilado_real.py` valida la biblioteca que se compiló completamente para Tomodachi y ejecuta 300 fotogramas con datos de prueba.

### Arranque comprobado de Tomodachi

La compilación completa produjo 660/660 archivos y una biblioteca validada. El recorrido integrado recibió la biblioteca y ejecutó los primeros 300 fotogramas sin fallos, aunque todavía no había imagen. Una prueba adicional con la misma biblioteca y el mismo motor ejecutó 1200 fotogramas y llegó a la configuración inicial de fecha y hora en español. No se ha probado una partida completa. Los registros y capturas reales están en `HOME/revision-pruebas/sesion-integrada/compiled-title/startup-1200/` y `resultado-compilado.json`.

### Caché y cambios futuros del ABI

`puente.identity()` conserva la identidad basada en el compilador y el motor de juegos de referencia para reutilizar las bibliotecas existentes: este cambio de interfaz/FS no modifica el ABI del código generado. Si se cambia `recomp.h`, la disposición de Context o sus callbacks, actualizar la versión de ABI y la identidad de compilación y reconstruir las DLL necesarias. Una huella SHA-256 correcta comprueba la integridad del archivo, no vuelve compatibles dos ABI distintos.


## Informe de esta instalación

```json
{
  "installed": true,
  "date": "2026-10-21T12:09:09",
  "engine": "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-sesion-carga.exe",
  "engine_sha256": "d07b3ad01cefc1d8e4a638605cbbb01abb11e63d4c4d240ff6c2f4af58393515",
  "activation": "Próxima apertura de Puente.exe; la ventana existente conserva su versión y su partida",
  "backup": "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\respaldos\\compilacion-residente-20261020-020359",
  "tests": [
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-gui.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-gui-carga.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-resume\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-ps\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-close\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-cancel\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-switch\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-cycles\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\native-uncached\\resultado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-trabajos.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-compilado.json",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\revision-pruebas\\sesion-integrada\\resultado-regresiones.json"
  ],
  "regressions": "7/7",
  "unchanged": {
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-sesion.exe": "5357590ea33f041cec3257c958537beb4b1f02aedea264eb5bea91b0256d7ad8",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-home.exe": "123d7c895ad99bdf13e9607c1e94b76d60b0c0628be00c6bc957ef1389a82d06",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\motor\\zakuro-juegos.exe": "c2ac08ac40272284c25e2b15d0877d08718c89daf1ec6127e6eb181a2eb51f97",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\configuracion\\zakuro\\settings.toml": "6753402a02264472038d5d4f8b8fb3d13715bfb2986de1bce15c1876a5338fa2",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\configuracion\\zakuro\\settings.toml": "b10ab26ddf41a6bd1579f85437bb22bbd96a35432c39f8fa3aa1d5814368f5b5",
    "F:\\Seagate\\3ds\\Logica\\Puente-3DS\\HOME\\datos\\mods\\0004003000008F02\\textures\\pack.json": "df8dd224be691252fe9458f8d7535ab5ccd8afa7ccc5c980e76068324a8906eb"
  },
  "home": "HOME original con preparación visual de 180 fotogramas; se descartó HOME residente por fallo de reactivación",
  "compilation": "Tarea independiente, plan explícito, progreso real, cancelación por tarea y validación de DLL"
}
```
