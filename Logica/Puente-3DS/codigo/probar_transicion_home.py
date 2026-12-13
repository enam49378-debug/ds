"""Prueba visual determinista; usa datos y configuración aislados en F:."""
from pathlib import Path
import os, subprocess, tomllib, hashlib, json, sys
from PIL import Image, ImageOps, ImageDraw
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS')
Q=R/'HOME/revision-pruebas/sesion-integrada'
out=Q/('transicion-nativa-'+os.environ.get('PUENTE_TRANSITION_TAG','prueba'));out.mkdir(exist_ok=True)
plan=Q/'plan.toml';p=tomllib.loads(plan.read_text(encoding='utf-8'))
C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True)
(C/'settings.toml').write_bytes((R/'HOME/configuracion/zakuro/settings.toml').read_bytes())
request=Path(p['home_data'])/'puente-launch.txt'
if request.exists():request.unlink()
env=os.environ.copy()
for k in ['PUENTE_SESSION_TEST','PUENTE_NATIVE_HOME_PROBE','PUENTE_COMPILE_PROBE','PUENTE_NATIVE_HOME_ACTION','ZAKURO_RECORD']:
    env.pop(k,None)
env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),
    PUENTE_SESSION=str(plan),PUENTE_SESSION_GUI_TEST=str(out),PUENTE_TRANSITION_PROBE=str(out),
    ZAKURO_REPLAY=str(R/'HOME/revision-pruebas/abrir-mario-confirmar.txt'),RUST_LOG='info')
engine=R/'construccion/home/release/zakuro.exe'
cmd=[str(engine),p['home']['path'],'--recompiled',p['home']['dll'],'--data',p['home_data'],'--mute','--rasterizer','hardware']
log=out/'prueba.log'
with log.open('wb') as f:
    res=subprocess.run(cmd,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240)
s=log.read_text(encoding='utf-8',errors='replace')
frames=sorted(out.glob('[0-9]*-top.png'))
hashes={hashlib.sha256(f.read_bytes()).hexdigest() for f in frames}
ok=res.returncode==0 and 'SESSION GUI TEST PASSED' in s and 'resident HOME restored' in s and len(hashes)>5
ok=ok and not any(x in s for x in ['panicked at','HOME stopped:','the title stopped on a fault','presentation failed'])
reverse_frames=list(out.glob('resume-*-top.png'))
ok=ok and len(reverse_frames)>0 and 'delivered physical HOME notification' in s and 'LeaveHomeMenu -> resume' in s
if frames:
    images=[]
    for f in frames:
        top=Image.open(f).convert('RGB');bottom=Image.open(f.with_name(f.name.replace('top','bottom'))).convert('RGB')
        img=Image.new('RGB',(400,490),'black');img.paste(top.resize((400,240)),(0,20));img.paste(bottom.resize((320,240)),(40,250))
        ImageDraw.Draw(img).text((5,3),f.stem,fill='white');images.append(img)
    images[0].save(out/'secuencia.gif',save_all=True,append_images=images[1:],duration=100,loop=0)
    selected=images[::max(1,len(images)//8)][:8]
    sheet=Image.new('RGB',(400*4,490*2),'#202020')
    for i,im in enumerate(selected):sheet.paste(im,((i%4)*400,(i//4)*490))
    sheet.save(out/'secuencia.png')
report={'passed':ok,'engine_sha256':hashlib.sha256(engine.read_bytes()).hexdigest(),'exit':res.returncode,
        'frames':len(frames),'reverse_frames':len(reverse_frames),'distinct_frames':len(hashes),'log':str(log),
        'events':[l for l in s.splitlines() if 'SESSION ' in l or 'NATIVE HOME' in l or 'Got parameter' in l]}
(out/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='events'},ensure_ascii=False),flush=True)
sys.exit(0 if ok else 1)
