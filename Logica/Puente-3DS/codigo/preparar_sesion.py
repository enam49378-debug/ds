"""Prepare one catalogued title; each request owns its result/cancel/log files."""
import sys, os, time, json, re, msvcrt, contextlib, traceback, tomllib
from pathlib import Path
import puente, sesion_integrada
R=puente.ROOT

def main():
    tid=sys.argv[1]
    plan=Path(sys.argv[2]) if len(sys.argv)>2 else R/'HOME/temporal/session-plan.toml'
    job=Path(sys.argv[3]) if len(sys.argv)>3 else None
    if job:
        job.resolve().relative_to((R/'temporal').resolve())
        job.mkdir(parents=True,exist_ok=True)
    logpath=job/'prepare.log' if job else R/'registros/session-prepare.log'
    error=job/'error.txt' if job else R/'registros/session-prepare-error.log'
    cancel=job/'cancel' if job else R/'temporal/session-prepare.cancel'
    ready=job/'ready.toml' if job else R/'temporal/session-ready.toml'
    def status(label,done=None,total=None):
        if not job:return
        text='label = '+json.dumps(label,ensure_ascii=False)+'\n'
        if total:text+=f'progress = {done/total}\n'
        tmp=job/'status.tmp';tmp.write_text(text,encoding='utf-8');tmp.replace(job/'status.toml')
    class Output:
        def __init__(self,file):self.file=file
        def write(self,text):
            self.file.write(text);self.file.flush()
            match=re.search(r'compiled (\d+) of (\d+)',text)
            if match:
                done,total=map(int,match.groups())
                if done==total:status('Enlazando la biblioteca del juego')
                else:status(f'Compilando archivos: {done} de {total}',done,total)
            elif 'wrote ' in text and 'files' in text:status('Compilando el código para tu PC')
            elif 'built ' in text:status('Verificando la biblioteca del juego')
            return len(text)
        def flush(self):self.file.flush()
    try:
        error.unlink(missing_ok=True);ready.unlink(missing_ok=True)
        rows=tomllib.loads(plan.read_text(encoding='utf-8'))['titles']
        row=next((t for t in rows if t['id']==tid),None)
        if row is None:raise RuntimeError('El juego no figura en el catálogo de esta sesión: '+tid)
        if not Path(row['path']).is_file():raise RuntimeError('No se encuentra el archivo del juego: '+row['path'])
        with logpath.open('w',encoding='utf-8') as log, contextlib.redirect_stdout(Output(log)), contextlib.redirect_stderr(log):
            with (R/'temporal/sesion.lock').open('a+b') as lock:
                lock.seek(0);lock.write(b'0');lock.flush()
                entry=puente.find_cached(puente.identity(Path(row['path'])))
                status('Verificando el juego ya preparado' if entry else 'Esperando al otro proceso de compilación')
                while entry is None:
                    if cancel.exists():raise RuntimeError('Operación detenida por el usuario.')
                    try:lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1);break
                    except OSError:time.sleep(.2)
                status('Analizando el juego y generando su código')
                if entry is None:entry=puente.prepare(Path(row['path']),puente.env_for_child(),cancel)
                if cancel.exists():raise RuntimeError('Operación detenida por el usuario.')
                if entry['titulo_id']!=tid:raise RuntimeError('El ID compilado no corresponde al solicitado')
                row.update(dll=entry['biblioteca'],sha=entry['biblioteca_sha256'])
                tmp=ready.with_suffix('.tmp');tmp.write_text(sesion_integrada.title_text(row),encoding='utf-8');tmp.replace(ready)
                status('Listo: abriendo el juego')
        return 0
    except Exception as exc:
        error.write_text(str(exc)+'\nRegistro: '+str(logpath),encoding='utf-8')
        status('Preparación cancelada' if cancel.exists() else 'No se pudo compilar el juego')
        return 1

if __name__=='__main__':raise SystemExit(main())
