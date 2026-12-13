from pathlib import Path
import json,os,subprocess,time
from PIL import Image
import numpy as np
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';Q=H/'pruebas';rows=json.loads((H/'registros/atlas-inspeccion.json').read_text());base=json.loads((H/'registros/pack-controles-v2.json').read_text())['textures'];dest=Q/'datos/mods/0004003000008F02/textures'
rom=R.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
command=[str(R/'motor/zakuro-home.exe'),str(rom),'--recompiled',str(R/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'--data',str(Q/'datos'),'--headless','600','--mute','--rasterizer','hardware']
excluded={35,36,60,61};candidates=[x for x in rows if x['index'] not in excluded];report=[]
def metric(image):
 a=np.array(Image.open(image).convert('RGB').crop((165,0,255,110)));return int(((a[:,:,0]>220)&(a[:,:,1]<180)&(a[:,:,2]>110)).sum())
baseline=metric(Q/'capturas-sonda-font/inferior.png');threshold=baseline*1.6;print('Badge baseline:',baseline,'threshold:',threshold,flush=True)
def probe(group):
 textures=base.copy()
 for row in group:textures[Path(row['path']).stem.split('_')[2]]='prueba-aviso-circulo.png'
 (dest/'pack.json').write_text(json.dumps({'name':'DIAGNOSTICO SOLO QA','options':{'use_new_hash':True,'flip_png_files':True},'textures':textures}))
 images=Q/('sonda-aviso-bisect-'+str(len(report)));images.mkdir(exist_ok=True);env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),RUST_LOG='info',PUENTE_CAPTURAS=str(images),ZAKURO_REPLAY=str(Q/'reloj-fijo.txt'))
 with (images/'motor.log').open('wb') as out:res=subprocess.run(command,env=env,cwd=R,stdout=out,stderr=subprocess.STDOUT,timeout=60)
 assert res.returncode==0
 p=images/'inferior.ppm';value=metric(p);Image.open(p).save(images/'inferior.png');report.append({'indices':[r['index'] for r in group],'pink_pixels':value,'image':str(images/'inferior.png')});print('Probe',len(report),'indices',[r['index'] for r in group],'pink',value,flush=True);return value>threshold
assert probe(candidates),'La métrica no identificó un cambio suficiente del aviso'
while len(candidates)>1:
 half=len(candidates)//2;first=candidates[:half]
 candidates=first if probe(first) else candidates[half:]
assert probe(candidates),'No se aisló un único recurso; no instalar nada de las sondas'
result={'resource':candidates[0],'baseline':baseline,'probes':report};(H/'registros/recurso-aviso.json').write_text(json.dumps(result,indent=2));print('Recurso del aviso localizado:',json.dumps(candidates[0]),flush=True)
