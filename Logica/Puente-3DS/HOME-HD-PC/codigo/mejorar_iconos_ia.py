"""Amplia x4 los dos atlas de iconos del HOME: IA (Real-ESRGAN anime) solo en iconos de formas limpias.

Los demas (caras Mii, isla, BBS, celdas vacias) se amplian con Lanczos, que es fiel al original.
Salvaguarda: si la IA cambia el color medio de un icono mas de UMBRAL_COLOR niveles, ese icono vuelve a Lanczos.

Uso: python -B mejorar_iconos_ia.py
Entradas: HOME-HD-PC/originales-iconos/atlas-<hash>.png (volcados del HOME, orientacion normal)
Salidas:  HOME-HD-PC/recursos/iconos-ia-<hash>.png  y  registros/pack-iconos-ia.json
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

H = Path(__file__).resolve().parents[1]
R = H.parent
MODELO = R / 'herramientas/modelos-ia/RealESRGAN_anime_x4.onnx'
MODELO_SHA256 = '0aa233a2a6089db996ceabcfe217d728fdc14e021253f9480390893b28d493bc'
CELDA, K, PAD = 48, 4, 12
UMBRAL_COLOR = 14.0

# celdas (columna, fila) con formas limpias donde la IA es segura; el resto va con Lanczos
LIMPIAS = {
    '06C2E55646C15308': {(1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2), (0, 3), (1, 3), (2, 3)},
    '2F39A19E8F4113A4': {(0, 0), (1, 0)},
}


def sesion():
    import hashlib
    if hashlib.sha256(MODELO.read_bytes()).hexdigest() != MODELO_SHA256:
        raise SystemExit('El modelo no coincide con el hash verificado: ' + str(MODELO))
    return ort.InferenceSession(str(MODELO), providers=['CPUExecutionProvider'])


def ia(s, bgr):
    x = np.transpose(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255, (2, 0, 1))[None]
    y = np.clip(np.transpose(s.run(None, {s.get_inputs()[0].name: x})[0][0], (1, 2, 0)), 0, 1)
    return cv2.cvtColor((y * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)


def lanczos(img, k=K):
    return cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)


def celda_ia(s, cell_bgr):
    padded = cv2.copyMakeBorder(cell_bgr, PAD, PAD, PAD, PAD, cv2.BORDER_REPLICATE)
    big = ia(s, padded)
    return big[PAD * K:(PAD + CELDA) * K, PAD * K:(PAD + CELDA) * K]


def error_color(original_bgr, ampliada_bgr):
    abajo = cv2.resize(ampliada_bgr, (CELDA, CELDA), interpolation=cv2.INTER_AREA).astype(np.float32)
    return float(np.abs(abajo.mean(axis=(0, 1)) - original_bgr.astype(np.float32).mean(axis=(0, 1))).max())


def procesar(s, hash_):
    origen = H / 'originales-iconos' / ('atlas-%s.png' % hash_)
    im = cv2.imread(str(origen), cv2.IMREAD_UNCHANGED)
    if im is None or im.shape[:2] != (256, 256):
        raise SystemExit('Falta o no es 256x256: ' + str(origen))
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    bgr, alfa = im[..., :3], im[..., 3]
    salida = lanczos(im)                                  # base fiel para todo el atlas
    informe = []
    for (c, f) in sorted(LIMPIAS[hash_], key=lambda t: (t[1], t[0])):
        x, y = c * CELDA, f * CELDA
        celda = np.ascontiguousarray(bgr[y:y + CELDA, x:x + CELDA])
        mejor = celda_ia(s, celda)
        err = error_color(celda, mejor)
        usa_ia = err <= UMBRAL_COLOR
        if usa_ia:
            salida[y * K:(y + CELDA) * K, x * K:(x + CELDA) * K, :3] = mejor
        informe.append({'celda': [c, f], 'error_color': round(err, 2), 'metodo': 'ia' if usa_ia else 'lanczos (salvaguarda)'})
    destino = H / 'recursos' / ('iconos-ia-%s.png' % hash_)
    cv2.imwrite(str(destino), salida)
    return destino.name, informe


def main():
    s = sesion()
    texturas, todo = {}, {}
    for h in LIMPIAS:
        nombre, informe = procesar(s, h)
        texturas[h] = nombre
        todo[h] = informe
        for fila in informe:
            print('%s celda %s  error de color %5.2f  -> %s' % (h[:4], fila['celda'], fila['error_color'], fila['metodo']))
    (H / 'registros' / 'pack-iconos-ia.json').write_text(json.dumps({'textures': texturas, 'celdas': todo}, indent=2), encoding='utf-8')
    print('Listo:', texturas)


if __name__ == '__main__':
    sys.exit(main())
