"""Compara capturas del HOME contra una referencia aprobada (SSIM por pantalla).

Uso:
  python -B comparar_capturas.py --fijar NOMBRE CARPETA      guarda superior.png/inferior.png como referencia
  python -B comparar_capturas.py --comparar NOMBRE CARPETA   compara; sale con codigo 1 si hay diferencias
  python -B comparar_capturas.py --lista                      muestra las referencias

Detecta lo que "completo N fotogramas" no detecta: un icono movido, un color distinto, una pantalla en blanco.
Las diferencias se guardan como imagen en <CARPETA>/diferencias-<NOMBRE>/ para revisarlas a ojo.
"""
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

REFERENCIAS = Path(__file__).resolve().parents[1] / 'referencia'
PANTALLAS = ('superior', 'inferior')
UMBRAL = 0.985


def cargar(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.uint8)


def comparar_imagenes(a, b):
    """Devuelve (ssim, diferencia_maxima, mapa_de_diferencia) o None si los tamaños no coinciden."""
    if a.shape != b.shape:
        return None
    score, mapa = structural_similarity(a, b, channel_axis=2, data_range=255, full=True)
    maximo = int(np.abs(a.astype(np.int16) - b.astype(np.int16)).max())
    return float(score), maximo, mapa


def comparar_carpetas(nombre, carpeta, umbral=UMBRAL, guardar_diferencias=True):
    carpeta = Path(carpeta)
    base = REFERENCIAS / nombre
    if not base.is_dir():
        raise SystemExit('No existe la referencia "%s". Usa --fijar primero.' % nombre)
    ok = True
    for pantalla in PANTALLAS:
        ref, act = base / (pantalla + '.png'), carpeta / (pantalla + '.png')
        if not ref.is_file() or not act.is_file():
            print('%-9s FALTA archivo (%s)' % (pantalla, ref if not ref.is_file() else act))
            ok = False
            continue
        a, b = cargar(ref), cargar(act)
        resultado = comparar_imagenes(a, b)
        if resultado is None:
            print('%-9s TAMAÑO distinto: referencia %s, actual %s' % (pantalla, a.shape[:2][::-1], b.shape[:2][::-1]))
            ok = False
            continue
        score, maximo, mapa = resultado
        bien = score >= umbral
        ok &= bien
        print('%-9s SSIM %.4f  dif. máx. %3d  %s' % (pantalla, score, maximo, 'OK' if bien else 'DIFERENTE'))
        if not bien and guardar_diferencias:
            destino = carpeta / ('diferencias-' + nombre)
            destino.mkdir(exist_ok=True)
            calor = (255 * (1 - np.clip(mapa.mean(axis=2), 0, 1))).astype(np.uint8)
            Image.fromarray(calor).save(destino / (pantalla + '-diferencia.png'))
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument('--fijar', nargs=2, metavar=('NOMBRE', 'CARPETA'))
    grupo.add_argument('--comparar', nargs=2, metavar=('NOMBRE', 'CARPETA'))
    grupo.add_argument('--lista', action='store_true')
    parser.add_argument('--umbral', type=float, default=UMBRAL)
    args = parser.parse_args()
    if args.lista:
        for item in sorted(REFERENCIAS.glob('*')) if REFERENCIAS.exists() else []:
            print(item.name)
        return 0
    if args.fijar:
        nombre, carpeta = args.fijar
        destino = REFERENCIAS / nombre
        destino.mkdir(parents=True, exist_ok=True)
        for pantalla in PANTALLAS:
            origen = Path(carpeta) / (pantalla + '.png')
            if not origen.is_file():
                raise SystemExit('Falta ' + str(origen))
            shutil.copy2(origen, destino / (pantalla + '.png'))
        print('Referencia "%s" guardada en %s' % (nombre, destino))
        return 0
    nombre, carpeta = args.comparar
    return 0 if comparar_carpetas(nombre, carpeta, args.umbral) else 1


if __name__ == '__main__':
    sys.exit(main())
