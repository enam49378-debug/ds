"""Instala (o retira con --restaurar) los dos atlas de iconos ampliados con IA sobre el pack activo.

Parte del pack 'HOME raster fiel HUD v5'. Hace respaldo de pack.json, copia solo 2 PNG y agrega 2 claves.
Retirar: python -B instalar_iconos_ia.py --restaurar   (devuelve pack.json y borra los 2 PNG)
No toca juegos, firmware, partidas ni los demas mapas del pack.
"""
import datetime
import hashlib
import json
import shutil
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
H = R / 'HOME-HD-PC'
D = R / 'HOME/datos/mods/0004003000008F02/textures'
INFORME = H / 'registros/instalacion-iconos-ia.json'
BASE = 'HOME raster fiel HUD v5'
NOMBRE = 'HOME raster fiel HUD v5 + iconos IA'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def instalar():
    pack = D / 'pack.json'
    actual = json.loads(pack.read_text(encoding='utf-8'))
    if actual.get('name') != BASE:
        raise SystemExit('El pack activo es "%s", no "%s". Revisalo antes de instalar.' % (actual.get('name'), BASE))
    nuevo = json.loads((H / 'registros/pack-iconos-ia.json').read_text(encoding='utf-8'))['textures']
    for archivo in nuevo.values():
        if not (H / 'recursos' / archivo).is_file():
            raise SystemExit('Falta el recurso ' + archivo)
    respaldo = R / 'respaldos' / ('HOME-iconos-ia-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    respaldo.mkdir(parents=True)
    shutil.copy2(pack, respaldo / 'pack.json')
    for archivo in nuevo.values():
        shutil.copy2(H / 'recursos' / archivo, D / archivo)
        assert sha(D / archivo) == sha(H / 'recursos' / archivo)
    actual['name'] = NOMBRE
    actual['textures'].update(nuevo)
    texto = json.dumps(actual, indent=2, ensure_ascii=False)
    json.loads(texto)
    pack.write_text(texto, encoding='utf-8')          # el pack.json se escribe al final
    INFORME.write_text(json.dumps({'fecha': datetime.datetime.now().isoformat(timespec='seconds'), 'respaldo': str(respaldo),
                                   'archivos': {a: sha(D / a) for a in nuevo.values()}, 'claves': list(nuevo)}, indent=2), encoding='utf-8')
    print('Instalado. Respaldo en', respaldo, '\nSe ve al abrir el HOME de nuevo.')


def restaurar():
    if not INFORME.is_file():
        raise SystemExit('No hay una instalacion registrada.')
    info = json.loads(INFORME.read_text(encoding='utf-8'))
    respaldo = Path(info['respaldo'])
    shutil.copy2(respaldo / 'pack.json', D / 'pack.json')
    for archivo in info['archivos']:
        (D / archivo).unlink(missing_ok=True)
    INFORME.rename(INFORME.with_name('instalacion-iconos-ia-retirada-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '.json'))
    print('Iconos IA retirados; pack.json restaurado desde', respaldo)


if __name__ == '__main__':
    restaurar() if '--restaurar' in sys.argv else instalar()
