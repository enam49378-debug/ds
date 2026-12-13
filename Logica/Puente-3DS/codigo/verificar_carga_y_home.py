from pathlib import Path
import subprocess,sys,os,json,hashlib
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
digest=hashlib.sha256((R/'construccion/home/release/zakuro.exe').read_bytes()).hexdigest()
steps=[('probar_home_nativo.py',['uncached'],'native-uncached/resultado.json'),('probar_compilado_real.py',[],'resultado-compilado.json'),('probar_gui_carga.py',[],'resultado-gui-carga.json'),('probar_sesion_gui.py',[],'resultado-gui.json'),('probar_sesion.py',[],'resultado.json'),('probar_trabajos_sesion.py',[],'resultado-trabajos.json')]+[('probar_home_nativo.py',[mode],f'native-{mode}/resultado.json') for mode in ['resume','ps','close','cancel','switch','cycles']]
results=[]
for name,args,report in steps:
    old={}
    try:old=json.loads((Q/report).read_text(encoding='utf-8'))
    except (OSError,ValueError):pass
    valid=old.get('passed') and old.get('engine_sha256')==digest
    if name=='probar_trabajos_sesion.py':valid=old.get('passed') and old.get('helpers_sha256')=={n:hashlib.sha256((R/'codigo'/n).read_bytes()).hexdigest() for n in ['puente.py','preparar_sesion.py']}
    if valid:
        print('YA VERIFICADO '+name+' '+' '.join(args),flush=True);code=0
    else:
        print('PRUEBA '+name+' '+' '.join(args),flush=True)
        code=subprocess.run([sys.executable,'-B',str(R/'codigo'/name),*args],cwd=R,env=env,timeout=480).returncode
    results.append({'script':name,'args':args,'exit':code,'report':report,'reused':bool(valid)})
    (Q/'suite-carga-home.json').write_text(json.dumps({'passed':all(x['exit']==0 for x in results),'engine_sha256':digest,'steps':results},ensure_ascii=False,indent=2),encoding='utf-8')
    if code:raise SystemExit(code)
print('SUITE CARGA/HOME: todas las pruebas pasaron',flush=True)
