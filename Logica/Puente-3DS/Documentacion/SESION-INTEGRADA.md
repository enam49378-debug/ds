> Actualización: la suspensión ahora usa la UI original del HOME. Leer HOME-SUSPENSION-ORIGINAL.md; la descripción del recuadro del supervisor que sigue es histórica y fue reemplazada.

# Sesión integrada: HOME y juegos en una ventana

Estado: implementación en pruebas; consultar registros antes de instalar.

La aplicación mantiene un solo App, Backend Vulkan y Window. El juego suspendido permanece como Running (System, CPU/RAM, servicios y GPU) dentro de Session.suspended; no recibe run_frame mientras el HOME está activo. No se utiliza vídeo proyectado ni una captura para simular la pausa. PS o la tecla Inicio alternan entre el juego y HOME; el botón Reanudar también lo permite. La cola de audio se vacía en las transiciones.

El HOME se vuelve a cargar desde su DLL local dentro de la misma ventana al suspender. La tarjeta «Programa suspendido» es una interfaz del supervisor de PC, no una implementación completa de APT de Nintendo. La animación inicial es un fundido de 300 ms, no la animación exacta de reducción de la consola. El juego reanuda sin volver a cargarse. No es suspensión persistente: cerrar Zakuro libera la memoria; guardar normalmente la partida antes de salir.

Elegir el mismo juego reanuda. Elegir otro exige confirmar el cierre; cancelar conserva el suspendido. No se descarta el suspendido antes de cargar correctamente el nuevo. La preparación AOT corre en segundo plano, conserva el HOME en pantalla y muestra nombre/icono SMDH original y animación. No se inventan porcentajes. La cancelación se transmite al compilador y sus hijos mediante el mecanismo ya existente del puente. Al cerrar la sesión también se solicita cancelación.

Archivos: fuentes/zakuro/crates/zakuro/src/session.rs y los hooks en lib.rs; codigo/sesion_integrada.py genera un manifiesto TOML de títulos permitidos; codigo/preparar_sesion.py valida el ID y prepara únicamente su ROM. DLL: ruta canónica dentro de compilados y SHA-256 obligatoria antes de cargar. Datos de HOME y juegos separados. La compilación usa la caché verificada del puente; no modifica ROMs ni Citra.

La prueba integrada usa un perfil aislado, ejecuta Mario, suspende, ejecuta HOME, comprueba el fotograma congelado, reanuda y comprueba el contador exacto, después cancela un cambio de título y reanuda de nuevo. PUENTE_SESSION_TEST no debe activarse en el acceso habitual.

Los binarios oficiales de juegos se conservan para volver al sistema anterior. El respaldo de inicio está indicado en temporal/respaldo-sesion.txt. No instalar un motor sin haber pasado las pruebas de sesión, HOME y regresiones.


## Instalación verificada

Motor: F:\Seagate\3ds\Logica\Puente-3DS\motor\zakuro-sesion.exe

SHA-256: d7a45b15b8553dc995c016c383686ad8c0f52406996c416b56b0350d44c750df

Respaldo: F:\Seagate\3ds\Logica\Puente-3DS\respaldos\sesion-integrada-20261020-005112

Evidencias: HOME/revision-pruebas/sesion-integrada/resultado.json y resultado-gui.json. La prueba de ventana selecciona Mario mediante entrada táctil reproducida en el HOME original, conserva el juego durante el HOME y reanuda en la misma ventana Vulkan. Se verifican ambas imágenes de cada etapa y sus colores. El botón PS usa el mismo cambio interno; también existe la tecla Inicio.

Restaurar: cerrar Zakuro, quitar HOME/sesion-integrada para volver al recorrido anterior (el motor original sigue intacto). codigo/iniciar_home.py conserva ambos recorridos. La compilación en segundo plano usa el icono SMDH, animación pulsante e indicador de actividad, sin porcentajes ficticios.

El acceso SD de HOME acepta ExeFS icon sin nombre explícito y lee RomFS/code de títulos registrados desde sus archivos reales. No devuelve éxito para contenido inexistente ni inventa archivos.
