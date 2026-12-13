"""Punto de entrada unico del proyecto 3DS. Agrupa las herramientas sin mover ningun archivo.

  python 3ds.py estado                       resumen: menu abierto, espacio, git, pack HD, simbolos
  python 3ds.py pruebas                      corre todas las pruebas automaticas
  python 3ds.py hd comprobar                 comprueba el pack HD de HOME-HD (solo lee)
  python 3ds.py hd activar | retirar         instala o retira ese pack (pide confirmacion)
  python 3ds.py capturas fijar NOMBRE CARPETA      guarda una referencia aprobada del HOME
  python 3ds.py capturas comparar NOMBRE CARPETA   compara contra la referencia (SSIM)
  python 3ds.py capturas lista               referencias guardadas
  python 3ds.py filtro [smooth|sharp|pixels] muestra o cambia el filtro de reduccion del HOME
  python 3ds.py limpiar-c                    libera espacio en C: (temporales y caches)
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PUENTE = RAIZ / 'Logica' / 'Puente-3DS'
PY = sys.executable
ENTORNO = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')


def correr(args, cwd=None):
    return subprocess.call([PY, '-B', *map(str, args)], cwd=cwd, env=ENTORNO)


def confirmar(texto):
    return input(texto + ' [s/N] ').strip().lower() in ('s', 'si', 'sí', 'y')


def proceso_abierto(nombre):
    salida = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ' + nombre, '/NH'], capture_output=True, text=True).stdout
    return nombre.lower() in salida.lower()


def estado():
    print('== Proyecto 3DS')
    print('Menu (Puente.exe) abierto :', 'si' if proceso_abierto('Puente.exe') else 'no')
    for letra in ('C', 'F'):
        try:
            libre = shutil.disk_usage(letra + ':\\').free / 2**30
            aviso = '   <-- poco espacio' if libre < 5 else ''
            print('Espacio libre en %s:       %.1f GB%s' % (letra, libre, aviso))
        except OSError:
            print('Espacio libre en %s:       (no disponible)' % letra)
    git = subprocess.run(['git', '-C', str(RAIZ), 'status', '-sb', '--porcelain=v1'], capture_output=True, text=True)
    lineas = git.stdout.splitlines()
    if lineas:
        cambios = len([x for x in lineas[1:] if not x.startswith('??')])  # las carpetas excluidas a proposito no cuentan
        print('GitHub                    : %s | %s' % (lineas[0][3:], '%d cambio(s) sin guardar' % cambios if cambios else 'todo guardado'))
    else:
        print('GitHub                    : sin repositorio')
    pack = PUENTE / 'HOME' / 'datos' / 'mods' / '0004003000008F02' / 'textures' / 'pack.json'
    if pack.is_file():
        try:
            datos = json.loads(pack.read_text(encoding='utf-8'))
            print('Pack HD del HOME (Zakuro) : "%s", %d texturas' % (datos.get('name'), len(datos.get('textures', {}))))
        except ValueError:
            print('Pack HD del HOME (Zakuro) : pack.json ilegible')
    else:
        print('Pack HD del HOME (Zakuro) : no instalado')
    print('Pack HD de Citra (HOME-HD):', 'instalado' if (RAIZ / 'HOME-HD' / 'instalacion.json').is_file() else 'no instalado')
    simbolos = PUENTE / 'HOME' / 'configuracion' / 'simbolos.txt'
    print('Simbolos de botones       :', simbolos.read_text(encoding='utf-8-sig').strip() if simbolos.is_file() else 'auto (segun el mando)')
    parche = PUENTE / 'parches' / 'zakuro-d03127d-cambios-HOME.patch'
    print('Parche de Zakuro guardado :', 'si' if parche.is_file() else 'NO')
    ultima = PUENTE / 'registros' / 'ultima-prueba.json'
    if ultima.is_file():
        try:
            u = json.loads(ultima.read_text(encoding='utf-8'))
            print('Ultima prueba de juego    : %s | correcta: %s' % (Path(u.get('juego', '?')).name, u.get('prueba_correcta')))
        except ValueError:
            pass
    return 0


def pruebas():
    fallos = 0
    for carpeta, script in ((PUENTE / 'codigo', 'pruebas_puente.py'), (PUENTE / 'HOME-HD-PC' / 'codigo', 'pruebas_comparador.py')):
        print('== ' + script)
        fallos += correr([script], cwd=carpeta) != 0
    print('\nRESULTADO:', 'todo correcto' if not fallos else '%d grupo(s) con fallos' % fallos)
    return 1 if fallos else 0


def hd(accion):
    instalador = RAIZ / 'HOME-HD' / 'codigo' / 'instalar.py'
    if accion == 'comprobar':
        return correr([instalador, '--comprobar'])
    if accion in ('activar', 'retirar'):
        if proceso_abierto('Puente.exe') or proceso_abierto('citra-real.exe'):
            print('Cierra el menu/emulador antes de cambiar el pack HD.')
            return 1
        if not confirmar('Esto %s el pack HD de HOME-HD. Continuar?' % ('instala' if accion == 'activar' else 'retira')):
            print('Cancelado.')
            return 0
        return correr([instalador] + (['--restaurar'] if accion == 'retirar' else []))
    print(__doc__)
    return 2


def filtro(valor=None):
    """Filtro con que Zakuro reduce el HOME (dibujado a 6x) a tu pantalla. Se aplica al abrir el HOME."""
    perfil = PUENTE / 'HOME-HD-PC' / 'perfil-pc.json'
    datos = json.loads(perfil.read_text(encoding='utf-8'))
    actual = datos['home'].get('filter')
    if valor is None:
        print('Filtro del HOME: %s   (opciones: smooth, sharp, pixels)' % actual)
        return 0
    if valor not in ('smooth', 'sharp', 'pixels'):
        print('Valor no valido. Usa: smooth, sharp o pixels.')
        return 2
    if valor == actual:
        print('Ya estaba en %s.' % valor)
        return 0
    copia = PUENTE / 'respaldos' / 'perfil-pc.json.antes-filtro'
    if not copia.exists():
        shutil.copy2(perfil, copia)
    datos['home']['filter'] = valor
    perfil.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('Filtro del HOME: %s -> %s. Se aplica la proxima vez que abras el HOME.' % (actual, valor))
    return 0


def capturas(argumentos):
    herramienta = PUENTE / 'HOME-HD-PC' / 'codigo' / 'comparar_capturas.py'
    if argumentos[:1] == ['lista']:
        return correr([herramienta, '--lista'])
    if len(argumentos) == 3 and argumentos[0] in ('fijar', 'comparar'):
        return correr([herramienta, '--' + argumentos[0], argumentos[1], argumentos[2]])
    print(__doc__)
    return 2


def main(argv):
    if not argv or argv[0] in ('-h', '--help', 'ayuda'):
        print(__doc__)
        return 0
    comando, resto = argv[0], argv[1:]
    if comando == 'estado':
        return estado()
    if comando == 'pruebas':
        return pruebas()
    if comando == 'hd' and len(resto) == 1:
        return hd(resto[0])
    if comando == 'filtro':
        return filtro(resto[0] if resto else None)
    if comando == 'capturas' and resto:
        return capturas(resto)
    if comando == 'limpiar-c':
        return subprocess.call(['cmd', '/c', str(RAIZ / 'Limpiar-C.bat')])
    print('Comando no reconocido.\n' + __doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
