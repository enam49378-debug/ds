# Tu emulador 3DS mejorado

Configurado el 13 de octubre de 2026 para tu Intel Core i7-7700K, NVIDIA GeForce RTX 3070 Ti, 24 GB de RAM y pantalla de 1920 × 1080.

Abre `F:\Seagate\3ds` y usa **Jugar 3DS - Calidad 4x.lnk**. La biblioteca apunta a tu carpeta `F:\Seagate\Juegos 3ds`.

| Acceso | Ajustes | Cuándo usarlo |
| --- | --- | --- |
| Jugar 3DS - Calidad 4x | Vulkan, resolución 4×, compilación asíncrona de shaders | Perfil inicial para una imagen más nítida. La pantalla superior se renderiza a 1600 × 960. |
| Jugar 3DS - Fluidez 3x | Vulkan, resolución 3×, compilación asíncrona de shaders | Si un juego baja de velocidad. La pantalla superior se renderiza a 1200 × 720. |
| Jugar 3DS - Compatibilidad OpenGL | OpenGL, resolución 4×, shaders síncronos | Si ves objetos que aparecen tarde, parpadeos o problemas gráficos con Vulkan. |

Cierra Azahar antes de cambiar de perfil. Los tres accesos utilizan las mismas partidas de Azahar. F11 activa la pantalla completa.

Se instaló **Azahar 2126.2 portable** en `F:\Seagate\3ds\Azahar-2126.2`, desde la [publicación oficial](https://github.com/azahar-emu/azahar/releases/tag/2126.2). Se verificó el SHA-256 del paquete y la integridad de los archivos copiados. Citra Nightly 2104 sigue disponible y también quedó ajustado a Vulkan y resolución 4×.

Los ajustes mantienen la velocidad de emulación en 100 %, VSync, caché de shaders en disco y multiplicación precisa de shaders. El 100 % representa la velocidad original del juego; sus FPS dependen de cada título. No se aplicaron trucos para forzar 60 FPS.

Tus partidas y configuración de Citra se respaldaron en `F:\Seagate\3ds\Respaldo-mejora-20261013\Citra-original`. Azahar tiene una copia independiente en `F:\Seagate\3ds\Azahar-2126.2\user`. A partir de ahora, el progreso guardado en Azahar queda en esa carpeta y no se sincroniza automáticamente con Citra. Guarda desde el propio juego para conservar partidas compatibles entre emuladores.

Para volver a los ajustes anteriores de Citra, ciérralo y copia únicamente `config\qt-config.ini` del respaldo a `%APPDATA%\Citra\config\qt-config.ini`. No hace falta restaurar las partidas para deshacer los ajustes gráficos.

Se probó el arranque de Tomodachi Life durante aproximadamente 20 segundos. El registro confirmó Vulkan, la RTX 3070 Ti, resolución 4× y shaders asíncronos. Se comprobó que las partidas de la tarjeta SD virtual permanecían iguales después de la prueba. No se midieron FPS ni se inspeccionó visualmente una partida completa.

La resolución elevada mejora la nitidez de los modelos y bordes. Los modelos, texturas y efectos siguen siendo los originales de cada juego de Nintendo 3DS.
