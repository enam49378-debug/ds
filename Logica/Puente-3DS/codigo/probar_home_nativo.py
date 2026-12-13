from pathlib import Path
import subprocess,os,json,tomllib,hashlib,sys
from PIL import Image
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';plan=Q/'plan.toml';p=tomllib.loads(plan.read_text());C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True);(C/'settings.toml').write_bytes((R/'HOME/configuracion/zakuro/settings.toml').read_bytes())
action=sys.argv[1] if len(sys.argv)>1 else '';label=action or 'pantalla';out=Q/('native-'+label);out.mkdir(exist_ok=True)
env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),PUENTE_SESSION=str(plan),PUENTE_NATIVE_HOME_PROBE=str(out),PUENTE_NATIVE_HOME_ACTION=action,RUST_LOG='info')
for k in ['ZAKURO_REPLAY','ZAKURO_RECORD','PUENTE_SESSION_TEST','PUENTE_SESSION_GUI_TEST','PUENTE_NATIVE_HOME_REPLAY']:env.pop(k,None)
taps=[]
if action in ['dialog','close','cancel']:taps=[(1450,50,225)]
if action=='close':taps.append((1750,240,200))
if action=='cancel':taps.append((1750,80,200))
if action=='resume':taps=[(1450,240,225)]
if action=='uncached':taps=[(1450,155,165),(1600,240,225),(1800,240,200)]
if action=='switch':taps=[(1450,155,80),(1600,240,225),(1800,240,200)]
if taps:
 text='clock 4000000000000\n0 0 0 0 -1 -1\n'
 for frame,x,y in taps:text+=f'{frame} 0 0 0 {x} {y}\n{frame+14} 0 0 0 -1 -1\n'
 replay=out/'touch.txt';replay.write_text(text);env['PUENTE_NATIVE_HOME_REPLAY']=str(replay)
command=[str(R/'construccion/home/release/zakuro.exe'),p['home']['path'],'--recompiled',p['home']['dll'],'--data',p['home_data'],'--mute','--rasterizer','hardware']
log=out/'prueba.log'
with log.open('wb') as f:res=subprocess.run(command,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=420 if action=='cycles' else 360)
s=log.read_text(errors='replace');ok=res.returncode==0 and 'NATIVE HOME PROBE completed' in s and not any(e in s for e in ['panicked at','the title stopped on a fault','HOME stopped:'])
if action=='uncached':ok=ok and any(text in s for text in ['SESSION uncached native selection and cancellation passed','SESSION uncached native selection and preparation passed'])
if action=='cycles':ok=ok and s.count('SESSION resident HOME restored')>=3
colors={x.name:len(Image.open(x).getcolors(Image.open(x).width*Image.open(x).height) or []) for x in out.glob('*.png')};ok=ok and colors.get('before-top.png',0)>100 and colors.get('before-bottom.png',0)>100
report={'engine_sha256':hashlib.sha256((R/'construccion/home/release/zakuro.exe').read_bytes()).hexdigest(),'action':action,'passed':ok,'exit':res.returncode,'colors':colors,'log':str(log),'events':[l for l in s.splitlines() if 'NATIVE HOME' in l or 'SESSION resume' in l or 'SESSION requested' in l]};(out/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report),flush=True);raise SystemExit(0 if ok else 1)
