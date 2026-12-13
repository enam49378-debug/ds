from pathlib import Path
import subprocess,sys,os,json,hashlib,time
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS')
tests=[('animacion-ps',['probar_transicion_home.py']),('carga',['probar_gui_carga.py']),
       ('ciclos',['probar_home_nativo.py','cycles']),('cerrar',['probar_home_nativo.py','close']),('cambiar',['probar_home_nativo.py','switch'])]
env=os.environ.copy();env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PUENTE_TRANSITION_TAG='final',TEMP=str(R/'HOME/temporal'),TMP=str(R/'HOME/temporal'))
results=[];digest=hashlib.sha256((R/'construccion/home/release/zakuro.exe').read_bytes()).hexdigest()
for label,args in tests:
    print('INICIO '+label,flush=True);log=R/'HOME/registros'/('validacion-final-'+label+'.log');start=time.monotonic()
    with log.open('wb') as f:result=subprocess.run([sys.executable,'-B',str(R/'codigo'/args[0]),*args[1:]],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=480)
    results.append({'name':label,'exit':result.returncode,'seconds':round(time.monotonic()-start,1),'log':str(log)})
    print(('OK ' if result.returncode==0 else 'FALLO ')+label,flush=True)
    if result.returncode:break
report={'passed':len(results)==len(tests) and all(x['exit']==0 for x in results),'engine_sha256':digest,'tests':results}
(R/'HOME/revision-pruebas/sesion-integrada/validacion-transicion-final.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True);sys.exit(0 if report['passed'] else 1)
