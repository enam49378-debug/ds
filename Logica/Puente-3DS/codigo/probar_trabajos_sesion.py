from pathlib import Path
import os,subprocess,time,json,sys,tomllib,hashlib
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';plan=Q/'plan.toml';base=R/'temporal/session-jobs'/('qa-'+str(time.time_ns()));base.mkdir(parents=True)
def spawn(tid,label):
    job=base/label
    p=subprocess.Popen([sys.executable,'-B',str(R/'codigo/preparar_sesion.py'),tid,str(plan),str(job)],cwd=R,env=dict(os.environ,PYTHONUTF8='1'),creationflags=subprocess.CREATE_NO_WINDOW)
    return p,job
p,a=spawn('0000000000000000','invalid');assert p.wait(timeout=20)==1;assert (a/'error.txt').exists() and not (a/'ready.toml').exists()
import msvcrt
with (R/'temporal/sesion.lock').open('a+b') as lock:
    lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    p,b=spawn('000400000014F200','cancelled')
    for _ in range(200):
        if (b/'status.toml').exists():break
        time.sleep(.1)
    assert (b/'status.toml').exists();(b/'cancel').write_text('cancel');assert p.wait(timeout=30)==1;assert not (b/'ready.toml').exists();assert 'cancelada' in (b/'status.toml').read_text(encoding='utf-8');assert (a/'error.txt').exists()
report={'passed':True,'checks':['ID ajeno rechazado con error visible','cancelación mientras espera al compilador','archivos de tareas independientes','ningún resultado listo tras cancelar'],'jobs':str(base)}
report['helpers_sha256']={name:hashlib.sha256((R/'codigo'/name).read_bytes()).hexdigest() for name in ['puente.py','preparar_sesion.py']}
(Q/'resultado-trabajos.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
