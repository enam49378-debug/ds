from pathlib import Path
import subprocess,os,json,tomllib,hashlib,time
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');plan=R/'HOME/revision-pruebas/sesion-integrada/plan.toml';p=tomllib.loads(plan.read_text());Q=R/'HOME/revision-pruebas/sesion-integrada';C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True)
(C/'settings.toml').write_bytes((R/'HOME/configuracion/zakuro/settings.toml').read_bytes())
env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),PUENTE_SESSION=str(plan),PUENTE_SESSION_TEST='1',RUST_LOG='info')
for k in ['ZAKURO_REPLAY','ZAKURO_RECORD']:env.pop(k,None)
command=[str(R/'construccion/home/release/zakuro.exe'),p['home']['path'],'--recompiled',p['home']['dll'],'--data',p['home_data'],'--mute','--rasterizer','hardware']
log=Q/'prueba-sesion.log'
with log.open('wb') as f:res=subprocess.run(command,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=180)
s=log.read_text(errors='replace');ok=res.returncode==0 and 'SESSION TEST PASSED' in s and not any(e in s for e in ['panicked at','the title stopped on a fault','the title reported a fatal error','HOME stopped:'])
report={'engine_sha256':hashlib.sha256((R/'construccion/home/release/zakuro.exe').read_bytes()).hexdigest(),'passed':ok,'exit':res.returncode,'log':str(log),'session_events':[l for l in s.splitlines() if 'SESSION' in l]};(Q/'resultado.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report));raise SystemExit(0 if ok else 1)
