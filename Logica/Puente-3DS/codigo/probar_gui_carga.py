from pathlib import Path
import subprocess,os,json,tomllib,hashlib,sys
from PIL import Image
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';plan=Q/'plan-carga.toml';p=tomllib.loads(plan.read_text());C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True);(C/'settings.toml').write_bytes((R/'HOME/configuracion/zakuro/settings.toml').read_bytes())
# Only the isolated HOME copy is driven by the deterministic touch replay.
request=Path(p['home_data'])/'puente-launch.txt'
if request.exists():request.unlink()
env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),PUENTE_SESSION=str(plan),PUENTE_SESSION_GUI_TEST=str(Q/'capturas-gui-carga'),ZAKURO_REPLAY=str(R/'HOME/revision-pruebas/abrir-mario-confirmar.txt'),RUST_LOG='info')
env.pop('PUENTE_SESSION_TEST',None)
command=[str(R/'construccion/home/release/zakuro.exe'),p['home']['path'],'--recompiled',p['home']['dll'],'--data',p['home_data'],'--mute','--rasterizer','hardware']
log=Q/'prueba-gui-carga.log'
with log.open('wb') as f:res=subprocess.run(command,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=180)
s=log.read_text(errors='replace');ok=res.returncode==0 and 'SESSION preparing 0004000000053F00' in s and 'SESSION GUI TEST PASSED' in s and not any(e in s for e in ['panicked at','the title stopped on a fault','HOME stopped:','presentation failed'])
colors={str(f.name):len(Image.open(f).getcolors(Image.open(f).width*Image.open(f).height) or []) for f in (Q/'capturas-gui-carga').glob('*.png')};ok=ok and len(colors)==6 and colors.get('stage1-top.png',0)>100 and colors.get('stage2-top.png',0)>100 and colors.get('stage2-bottom.png',0)>100 and colors.get('stage3-top.png',0)>20
report={'engine_sha256':hashlib.sha256((R/'construccion/home/release/zakuro.exe').read_bytes()).hexdigest(),'colors':colors,'passed':ok,'exit':res.returncode,'log':str(log),'session_events':[l for l in s.splitlines() if 'SESSION' in l or 'HOME selected' in l]};(Q/'resultado-gui-carga.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report));raise SystemExit(0 if ok else 1)
