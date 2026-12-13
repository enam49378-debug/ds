"""Original HOME on the PC bridge, with an explicit title-selection handoff."""
from pathlib import Path
import datetime as dt
import json,os,re,subprocess,msvcrt
import puente
import preparar_home
ROOT=puente.ROOT
DATA=ROOT/'HOME/datos'


def run_home():
    integrated=(ROOT/'HOME/sesion-integrada').is_file()
    engine=ROOT/('motor/zakuro-sesion-transicion.exe' if integrated else 'motor/zakuro-home.exe')
    library=ROOT/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'
    rom=ROOT.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
    for file in (engine,library,rom):
        if not file.is_file():raise RuntimeError('Falta un componente del HOME: '+str(file))
    temporary=ROOT/'HOME/temporal';temporary.mkdir(parents=True,exist_ok=True)
    with (temporary/'home.lock').open('a+b') as lock:
        lock.seek(0)
        if not lock.read(1):lock.write(b'0');lock.flush()
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise RuntimeError('El HOME del puente ya está abierto.')
        try:
            records=preparar_home.prepare()
            try:
                import mando_home
                puente.say('Mando: '+str(mando_home.apply()))
            except Exception as error:puente.say('Se conservan los símbolos originales: '+str(error))
            while True:
                request=DATA/'puente-launch.txt'
                if request.exists():request.unlink()
                env=puente.env_for_child()
                # Normal startup must never inherit a replay/probe from a
                # developer shell (including a present-but-empty variable).
                # QA runners invoke the engine directly with isolated data.
                for flag in ('PUENTE_COMPILE_PROBE','PUENTE_NATIVE_HOME_PROBE',
                             'PUENTE_NATIVE_HOME_ACTION','PUENTE_NATIVE_HOME_REPLAY',
                             'PUENTE_SESSION_GUI_TEST','PUENTE_SESSION_TEST',
                             'PUENTE_TRANSITION_PROBE','PUENTE_TRANSITION_TAG',
                             'PUENTE_HOME_INTERPRETER_WAKE','PUENTE_CAPTURAS',
                             'PUENTE_SESSION','ZAKURO_REPLAY','ZAKURO_RECORD'):
                    env.pop(flag,None)
                env.update(APPDATA=str(ROOT/'HOME/configuracion'),LOCALAPPDATA=str(ROOT/'HOME/configuracion'),TEMP=str(temporary),TMP=str(temporary))
                log=ROOT/'HOME/registros'/('sesion-home-'+dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.log')
                puente.say('Abriendo HOME original: CPU recompilada y Vulkan; servicios de compatibilidad de 3DS.')
                if integrated:
                    import sesion_integrada
                    text=sesion_integrada.run(engine,rom,library,records,env,log)
                else:
                    text=puente.run_command([engine,rom,'--recompiled',library,'--data',DATA,'--renderer','vulkan','--rasterizer','hardware'],log,env)
                if 'HOME stopped:' in text or 'presentation failed:' in text or 'PANIC' in text or 'the title stopped on a fault' in text or 'the title reported a fatal error' in text:
                    raise RuntimeError('El HOME registró un fallo. Consulta '+str(log))
                if integrated:return
                if not request.exists():return
                title_id=request.read_text(encoding='utf-8').strip().upper();request.unlink()
                if not re.fullmatch('[0-9A-F]{16}',title_id) or title_id not in records:
                    raise RuntimeError('El HOME solicitó un título que no figura en el catálogo local.')
                if title_id=='000400000FBB5300':
                    command=[str(ROOT.parent.parent/'Puente.exe'),'--aviso-bbs']
                else:
                    command=[str(ROOT.parent.parent/'Puente.exe'),'--jugar',records[title_id]['ruta']]
                puente.say('Selección del HOME: '+title_id)
                subprocess.run(command,cwd=ROOT,env=puente.env_for_child(),creationflags=subprocess.CREATE_NO_WINDOW)
                # HOME's private save remains on disk while the selected title runs.
        finally:
            lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

if __name__=='__main__':
    try:run_home()
    except Exception as error:print('ERROR: '+str(error),flush=True);raise SystemExit(1)

