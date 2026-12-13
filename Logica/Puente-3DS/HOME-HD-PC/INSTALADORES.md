# Instaladores del HOME HD para PC: orden y estado

Cada instalador se ejecuto una sola vez y deja su informe en `registros/instalacion-*.json` y un respaldo en `Logica/Puente-3DS/respaldos`.

| Orden | Script | Estado | Informe |
| --- | --- | --- | --- |
| 1 | `instalar.py` | Historico (etapa anterior) | `registros/instalacion.json` |
| 2 | `instalar_raster.py` | Historico | `registros/instalacion-raster.json` |
| 3 | `instalar_controles_v2.py` | Historico | `registros/instalacion-controles-6x.json` |
| 4 | `instalar_hud_v5.py` | Base del pack activo | `registros/instalacion-hud-v5.json` |
| 5 | `mejorar_iconos_ia.py` + `instalar_iconos_ia.py` | **ACTIVO**: iconos de los atlas ampliados con IA (formas limpias). Retirar: `instalar_iconos_ia.py --restaurar` | `registros/instalacion-iconos-ia.json` |

Los tres historicos se niegan a ejecutarse sin `--forzar-historico`, para no pisar el pack activo por accidente. `instalar_hud_v5.py` ademas comprueba el hash del pack base antes de tocar nada.
Los empaquetadores `empaquetar_hud_v4.cjs` (v4 fue rechazada y nunca se instalo) y `*-svg-v1` son historicos: no usar.

Para un cambio nuevo: crear `instalar_hud_v6.py` partiendo del v5 (respaldo + comprobacion del hash base + pruebas de 1200 fotogramas), anadirlo a esta tabla y no editar los anteriores.