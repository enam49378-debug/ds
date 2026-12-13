# Estado actual: recreación de recursos y búsqueda del puente

17 de octubre de 2026.

El usuario pidió imágenes nuevas de alta resolución, conservando el diseño, y rechazó continuar con trazado automático o escalado de los mapas originales. No instalar la etapa 2 de contornos como si fueran recursos recreados.

Se generó un nuevo icono de ajustes con imagegen. Archivo: `Recreados/icono-ajustes-recreado.png`. Sus dimensiones y referencia están en `Recreados/manifest.json`. Es un candidato nuevo de imagen; todavía no está integrado en el puente.

La etapa 2 se conservó en `etapa2/paquete-seleccionado-no-instalado` y `etapa2/paquete-manifiesto-no-instalado.json`. El paquete de activación vuelve a la versión 1 que ya estaba instalada, evitando activar por error los trazados rechazados. La instalación habitual de Citra sigue con sus 40 recursos previos; se comprobaron sus hashes y no se ha reiniciado el programa.

El ejecutable `F:\Seagate\3ds\citra.exe` contiene una llamada a `Logica\HOME-original\Iniciar-Citra-PC.ps1`. Ese script arranca `Citra\citra-real.exe`, pasa el contenido HOME instalado y selecciona resolución interna 4 en el perfil Calidad. No se verificó un ejecutable de puente nativo independiente en esa ruta.

La ruta de proyecto reciente de Antigravity era `F:\Seagate\3ds\Laboratorio-capacidad\Java\Entrega-paso10`; actualmente no se encuentra en esa ubicación. Continúa pendiente identificar el proyecto del puente. No cambiar el arranque a una ruta inexistente ni presentar Citra como ejecución nativa.
