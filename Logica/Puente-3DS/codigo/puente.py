"""Puente 3DS: recompilación AOT local y ejecución con Zakuro, sin captura de pantalla."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import subprocess
import sys
import threading

ROOT = Path(__file__).resolve().parent.parent
COMPILER = ROOT / 'motor/3dsrecomp.exe'
RUNTIME = ROOT / 'motor/zakuro-juegos.exe'
CC = ROOT.parent / 'Laboratorio-capacidad/tools/llvm-mingw-20240619-ucrt-x86_64/bin/clang.exe'
SUPPORTED = {'.3ds', '.cia', '.cxi', '.app'}
BUILD_ID = 'zakuro-v0.2.27-recomp-c3f21f94'
INDEX = ROOT / 'biblioteca.json'


def say(message):
    print(message, flush=True)


HASH_CACHE = ROOT / 'temporal/huellas.json'
_hash_memory = {}


def digest_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def digest(path):
    """SHA-256 con caché por (ruta, tamaño, fecha de modificación): no relee ejecutables y DLL
    de varios MB en cada arranque desde un disco USB. Si el archivo cambia, se recalcula."""
    path = Path(path)
    stat = path.stat()
    key = str(path.resolve())
    stamp = [stat.st_size, stat.st_mtime_ns]
    if not _hash_memory and HASH_CACHE.exists():
        try:
            _hash_memory.update(json.loads(HASH_CACHE.read_text(encoding='utf-8')))
        except (OSError, ValueError):
            pass
    known = _hash_memory.get(key)
    if known and known.get('sello') == stamp:
        return known['sha256']
    value = digest_file(path)
    _hash_memory[key] = {'sello': stamp, 'sha256': value}
    try:
        atomic_json(HASH_CACHE, _hash_memory)
    except OSError:
        pass
    return value


def prune_logs(folder, pattern, keep=30):
    """Conserva solo los registros más recientes de cada tipo."""
    try:
        old = sorted(Path(folder).glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)[keep:]
    except OSError:
        return
    for item in old:
        try:
            item.unlink()
        except OSError:
            pass


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + '.tmp')
    partial.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    partial.replace(path)


def env_for_child():
    env = os.environ.copy()
    for name in ('TEMP', 'TMP'):
        env[name] = str(ROOT / 'temporal')
    env['APPDATA'] = str(ROOT / 'configuracion')
    env['LOCALAPPDATA'] = str(ROOT / 'configuracion')
    env['CC'] = str(CC)
    # The launcher requires INFO evidence, irrespective of the parent's RUST_LOG.
    env['RUST_LOG'] = 'info'
    env['PYTHONUTF8'] = '1'
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PATH'] = str(CC.parent) + os.pathsep + env.get('PATH', '')
    for folder in ('temporal', 'registros', 'configuracion', 'compilados', 'datos'):
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    return env


def identity(rom):
    stat = rom.stat()
    return {'ruta': str(rom), 'bytes': stat.st_size, 'modificacion_ns': stat.st_mtime_ns,
            'motor': BUILD_ID, 'compilador_sha256': digest(COMPILER), 'runtime_sha256': digest(RUNTIME)}


def cache_key(meta):
    return hashlib.sha256(json.dumps(meta, sort_keys=True).encode('utf-8')).hexdigest()[:24]


def read_index():
    if not INDEX.exists():
        return {}
    return json.loads(INDEX.read_text(encoding='utf-8'))


def find_cached(meta):
    entry = read_index().get(cache_key(meta))
    if not entry or entry.get('origen') != meta:
        return None
    library = Path(entry['biblioteca'])
    try:
        library.resolve().relative_to((ROOT / 'compilados').resolve())
        if library.is_file() and digest(library) == entry['biblioteca_sha256']:
            return entry
    except (ValueError, OSError):
        pass
    return None


def register(rom, folder):
    folder = folder.resolve()
    folder.relative_to((ROOT / 'compilados').resolve())
    libraries = [p for p in folder.glob('*.dll') if re.fullmatch(r'[0-9A-Fa-f]{16}', p.stem)]
    if len(libraries) != 1:
        raise RuntimeError('Se esperaba una DLL recompilada de título y no se encontró una única válida.')
    library = libraries[0]
    meta = identity(rom)
    entry = {'origen': meta, 'biblioteca': str(library), 'biblioteca_sha256': digest(library),
             'titulo_id': library.stem.upper(), 'fecha': dt.datetime.now().isoformat(timespec='seconds')}
    index = read_index()
    index[cache_key(meta)] = entry
    atomic_json(INDEX, index)
    return entry


def run_command(args, log_path, env, timeout=None, cancel_file=None, background=False):
    """All children are our own compiler/runtime; cancellation never touches Citra or Java."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if cancel_file and cancel_file.exists():
        raise RuntimeError('Operación detenida por el usuario.')
    with log_path.open('w', encoding='utf-8') as log:
        process = subprocess.Popen([str(a) for a in args], cwd=ROOT, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, encoding='utf-8', errors='replace',
                                   creationflags=subprocess.CREATE_NO_WINDOW | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if background else 0))
        lines = []
        def forward():
            for line in process.stdout:
                log.write(line)
                log.flush()
                lines.append(line)
                say(line.rstrip())
        reader = threading.Thread(target=forward, daemon=True)
        reader.start()
        started = dt.datetime.now()
        aborted = None
        while process.poll() is None:
            if cancel_file and cancel_file.exists():
                aborted = 'Operación detenida por el usuario.'
            elif timeout and (dt.datetime.now() - started).total_seconds() > timeout:
                aborted = 'La prueba superó su tiempo máximo; revisa el registro.'
            if aborted:
                subprocess.run(['taskkill.exe', '/PID', str(process.pid), '/T', '/F'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW)
                break
            threading.Event().wait(0.2)
        process.wait()
        reader.join(timeout=15)
        if aborted:
            raise RuntimeError(aborted)
        if process.returncode:
            raise RuntimeError('El proceso terminó con código %s. Registro: %s' % (process.returncode, log_path))
        return ''.join(lines)


def prepare(rom, env, cancel_file):
    meta = identity(rom)
    cached = find_cached(meta)
    if cached:
        say('Reutilizando código nativo ya compilado: ' + cached['titulo_id'])
        return cached
    directory = ROOT / 'compilados' / cache_key(meta)
    say('Primera preparación: convertir ARM a C y compilar para Windows. Puede tardar varios minutos.')
    run_command([COMPILER, 'build', rom, directory], ROOT / 'registros' / ('compilar-' + cache_key(meta) + '.log'),
                env, cancel_file=cancel_file, background=True)
    return register(rom, directory)


def execute(rom, entry, env, frames, cancel_file):
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    for pattern in ('prueba-*.log', 'juego-*.log'):
        prune_logs(ROOT / 'registros', pattern)
    output = ROOT / 'registros' / ('prueba-' if frames else 'juego-')
    output = Path(str(output) + stamp + '.log')
    command = [RUNTIME, rom, '--recompiled', entry['biblioteca'], '--data', ROOT / 'datos',
               '--renderer', 'vulkan', '--rasterizer', 'hardware']
    if frames:
        command += ['--headless', str(frames), '--mute']
    say('Ejecución AOT con servicios de compatibilidad y GPU Vulkan; no es captura ni Citra.')
    say('Registro: ' + str(output))
    if frames:
        atomic_json(ROOT / 'registros/ultima-prueba.json', {'juego': str(rom), 'fotogramas_pedidos': frames, 'estado': 'iniciada', 'prueba_correcta': False, 'registro': str(output)})
    text = run_command(command, output, env, timeout=240 if frames else None, cancel_file=cancel_file)
    engine_log = ROOT / 'datos/zakuro.log'
    engine_text = engine_log.read_text(encoding='utf-8', errors='replace') if engine_log.exists() else ''
    combined = text + '\n' + engine_text
    errors = ('fatal errors:', 'PANIC', 'could not load', 'could not open the recompiled', 'the title reported a fatal error', 'guest called svcBreak')
    failed = any(word in combined for word in errors)
    if frames:
        completed = re.search(r'Completed after (\d+) frames', text)
        ratio = re.search(r'interpreted ([\d.]+)%', text)
        # A DLL passed on the command line alone proves nothing: require the runtime's AOT counters.
        native = bool(ratio and float(ratio.group(1)) < 100.0 and 'running recompiled code from ' in combined)
        vulkan = 'through Vulkan' in combined
        draws_match = re.search(r'\| (\d+) draws', text)
        rendered = bool(draws_match and int(draws_match.group(1)) > 0)
        success = bool(completed and int(completed.group(1)) == frames and native and vulkan and not failed and (frames < 60 or rendered))
        report = {'estado': 'terminada', 'fecha': stamp, 'juego': str(rom), 'titulo_id': entry['titulo_id'], 'fotogramas_pedidos': frames,
                  'fotogramas_completados': int(completed.group(1)) if completed else 0,
                  'porcentaje_instrucciones_interpretadas': float(ratio.group(1)) if ratio else None,
                  'aot_confirmado': native, 'vulkan_confirmado': vulkan, 'prueba_correcta': success,
                  'gpu': (re.search(r'drawing on (.+?) through Vulkan', combined).group(1) if vulkan else None),
                  'llamadas_de_dibujo': (int(re.search(r'\| (\d+) draws', text).group(1)) if re.search(r'\| (\d+) draws', text) else 0),
                  'registro': str(output), 'biblioteca_sha256': entry['biblioteca_sha256']}
        atomic_json(ROOT / 'registros/ultima-prueba.json', report)
        if not success:
            raise RuntimeError('No se confirmó un arranque AOT correcto. Consulta ' + str(output))
        say('Prueba AOT completada: %s fotogramas; %s%% de instrucciones interpretadas.' % (frames, ratio.group(1)))
    elif failed or 'running recompiled code from ' not in combined or 'through Vulkan' not in combined:
        raise RuntimeError('El motor registró un error de arranque. Consulta ' + str(engine_log))
    else:
        say('Sesión finalizada. El progreso se guarda en F: dentro de datos; las partidas de Citra no se modifican.')


def self_test():
    for path in (COMPILER, RUNTIME, CC, ROOT / 'datos/sysdata/shared_font.bin'):
        if not path.is_file():
            raise RuntimeError('Falta: ' + str(path))
    assert cache_key({'x': 1}) == cache_key({'x': 1})
    assert cache_key({'x': 1}) != cache_key({'x': 2})
    env = env_for_child()
    assert env['APPDATA'].startswith('F:') and env['TEMP'].startswith('F:')
    result = subprocess.run([str(RUNTIME), '--help'], env=env, cwd=ROOT,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            creationflags=subprocess.CREATE_NO_WINDOW, timeout=20)
    if '--recompiled' not in result.stdout or '--headless' not in result.stdout:
        raise RuntimeError('El motor no reconoce las opciones requeridas.')
    say('Verificación correcta: compilador, motor, C/Vulkan, fuente y datos en F:.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', nargs='?', type=Path)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--test', type=int, metavar='FOTOGRAMAS')
    parser.add_argument('--register', type=Path)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--home', action='store_true')
    parser.add_argument('--cancel-file', type=Path)
    args = parser.parse_args()
    if args.home:
        import iniciar_home
        iniciar_home.run_home()
        return
    if args.self_test:
        self_test()
        return
    if not args.rom:
        parser.error('Selecciona un juego local .3ds/.cia/.cxi/.app.')
    rom = args.rom.resolve(strict=True)
    if rom.suffix.lower() not in SUPPORTED:
        raise RuntimeError('Formato no admitido.')
    if args.test is not None and not 1 <= args.test <= 3600:
        raise RuntimeError('La prueba debe solicitar entre 1 y 3600 fotogramas.')
    env = env_for_child()
    # One bridge session owns the cache index and saves at a time.
    with (ROOT / 'temporal/sesion.lock').open('a+b') as lock:
        lock.seek(0)
        if lock.read(1) == b'':
            lock.write(b'0')
            lock.flush()
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise RuntimeError('Ya hay otra sesión de Puente 3DS. Espera a que termine o detén esa sesión.')
        try:
            import calidad_pc
            calidad_pc.apply('juegos')
            entry = register(rom, args.register) if args.register else prepare(rom, env, args.cancel_file)
            if not args.prepare and not args.register:
                if args.test is None:
                    say('Comprobación previa de AOT y Vulkan (sin abrir otra ventana)…')
                    execute(rom, entry, env, 2, args.cancel_file)
                execute(rom, entry, env, args.test, args.cancel_file)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        say('ERROR: ' + str(error))
        sys.exit(1)
