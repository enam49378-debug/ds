# Proyecto 3DS - mapa rapido

| Carpeta / archivo | Que es |
| --- | --- |
| `INICIAR-HOME-ZAKURO.bat`, `Puente.exe`, `citra.exe` | Lanzador del menu HOME actual (no modificar). |
| `Logica\` | Emuladores (Azahar 2126.2, Citra), HOME-original, Puente-3DS y accesos directos. |
| `Logica\Laboratorio-capacidad\` | Compilador (`tools`) que usan los scripts de `Puente-3DS`. No mover. |
| `HOME-HD\` | Paquete de texturas HD del HOME. `Activar-HD.cmd` / `Retirar-HD.cmd`. Estado en `ESTADO.md`. |
| `Respaldo_Modelos_Originales_3DS\` | Modelos originales; `Restaurar_Modelos_Originales.bat` quita los mods (pide confirmacion). |

| `Limpiar-C.bat` | Libera espacio en C: (solo temporales y caches). |

Guia de perfiles graficos: `Logica\Guia-3DS-mejorado.md`.
Pendiente conocido: localizar el codigo fuente del puente (ver `HOME-HD\ESTADO.md`).

## Novedades (diciembre 2026)

- `Logica\Puente-3DS\parches\zakuro-d03127d-cambios-HOME.patch`: todos los cambios locales a Zakuro (APT, DSP, captura, sesion) como parche sobre la revision `d03127d` de fearkov. Para reconstruir: clonar fearkov/zakuro, `git checkout d03127d` y `git apply` el parche.
- `HOME-HD-PC\INSTALADORES.md`: orden de los instaladores del HOME HD; los historicos piden `--forzar-historico`.
- `HOME-HD-PC\codigo\comparar_capturas.py`: compara capturas del HOME contra una referencia aprobada (SSIM). Referencia actual: `hud-v5-6x`.
- Simbolos de botones: `Logica\Puente-3DS\HOME\configuracion\simbolos.txt` con `auto` (por mando, por defecto), `ps5` u `original`.
- Pruebas: `python -B Logica\Puente-3DS\codigo\pruebas_puente.py` y `python -B Logica\Puente-3DS\HOME-HD-PC\codigo\pruebas_comparador.py`.
- **Punto de entrada unico:** `3ds.bat estado` (resumen), `3ds.bat pruebas`, `3ds.bat hd comprobar|activar|retirar`, `3ds.bat capturas fijar|comparar|lista`, `3ds.bat limpiar-c`. Agrupa las herramientas sin moverlas.
- **Calidad visual:** ver `Logica\Puente-3DS\HOME-HD-PC\CALIDAD-VISUAL.md`. Filtro del HOME: `3ds.bat filtro [smooth|sharp|pixels]`.
