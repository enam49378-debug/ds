from pathlib import Path
import subprocess,sys,os,json,tomllib,hashlib
from PIL import Image
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';plan=Q/'plan.toml';p=tomllib.loads(plan.read_text(encoding='utf-8'));C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True);(C/'settings.toml').write_bytes((R/'HOME/configuracion/zakuro/settings.toml').read_bytes())
env=dict(os.environ,APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),PYTHONUTF8='1',PUENTE_SESSION=str(plan),PUENTE_COMPILE_PROBE='000400000008C400',RUST_LOG='info')
for key in ['PUENTE_NATIVE_HOME_PROBE','PUENTE_NATIVE_HOME_ACTION','PUENTE_NATIVE_HOME_REPLAY','PUENTE_SESSION_GUI_TEST','PUENTE_SESSION_TEST','ZAKURO_REPLAY','ZAKURO_RECORD']:env.pop(key,None)
exe=R/'construccion/home/release/zakuro.exe';log=Q/'prueba-compilado.log';args=[str(exe),p['home']['path'],'--recompiled',p['home']['dll'],'--data',p['home_data'],'--mute','--rasterizer','hardware']
with log.open('wb') as f:result=subprocess.run(args,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=360)
s=log.read_text(encoding='utf-8',errors='replace');full=(R/'registros/compilar-732180fb64e71aadc3798fbe.log').read_text(encoding='utf-8',errors='replace')
colors={x.name:len(Image.open(x).getcolors(Image.open(x).width*Image.open(x).height) or []) for x in (Q/'compiled-title').glob('*.png')}
ok=result.returncode==0 and 'SESSION COMPILE PROBE PASSED' in s and not any(t in s for t in ['panicked at','HOME stopped:','the title reported a fatal error','the title stopped on a fault']) and 'compiled 660 of 660' in full and 'built ' in full and max(colors.values(),default=0)>20
boot=None
base_ok=result.returncode==0 and 'SESSION COMPILE PROBE PASSED' in s and not any(t in s for t in ['panicked at','HOME stopped:','the title reported a fatal error','the title stopped on a fault'])
if base_ok and max(colors.values(),default=0)<=20:
    import shutil
    config=Q/'configuracion-juego/zakuro';config.mkdir(parents=True,exist_ok=True);shutil.copy2(R/'configuracion/zakuro/settings.toml',config/'settings.toml')
    follow=env.copy()
    for key in ['PUENTE_SESSION','PUENTE_COMPILE_PROBE']:follow.pop(key,None)
    captures=Q/'compiled-title/startup-1200';captures.mkdir(parents=True,exist_ok=True)
    follow.update(APPDATA=str(config.parent),LOCALAPPDATA=str(config.parent),PUENTE_CAPTURAS=str(captures))
    row=next(t for t in p['titles'] if t['id']=='000400000008C400');entry=next(x for x in json.loads((R/'biblioteca.json').read_text(encoding='utf-8')).values() if x['titulo_id']==row['id'])
    command=[str(exe),row['path'],'--recompiled',entry['biblioteca'],'--data',p['game_data'],'--renderer','vulkan','--rasterizer','hardware','--headless','1200','--mute']
    bootlog=Q/'prueba-arranque-tomodachi-1200.log'
    with bootlog.open('wb') as f:extra=subprocess.run(command,cwd=R,env=follow,stdout=f,stderr=subprocess.STDOUT,timeout=360)
    text=bootlog.read_text(encoding='utf-8',errors='replace');extra_colors={}
    for file in captures.glob('*.ppm'):
        pic=Image.open(file);extra_colors[file.name]=len(pic.getcolors(pic.width*pic.height) or []);pic.save(file.with_suffix('.png'))
    boot={'exit':extra.returncode,'frames':1200,'colors':extra_colors,'log':str(bootlog)}
    ok=extra.returncode==0 and 'Completed after 1200 frames' in text and not any(t in text for t in ['fatal errors:','panicked at','the title reported a fatal error']) and max(extra_colors.values(),default=0)>20
report={'passed':ok,'exit':result.returncode,'id':'000400000008C400','engine_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'startup_followup':boot,'full_build':'660/660; biblioteca generada desde la ROM local','colors':colors,'log':str(log),'events':[x for x in s.splitlines() if 'SESSION' in x]}
(Q/'resultado-compilado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False));raise SystemExit(0 if ok else 1)
