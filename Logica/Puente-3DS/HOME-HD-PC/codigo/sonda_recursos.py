from pathlib import Path
import json,os,subprocess,sys
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';Q=H/'pruebas';d=json.loads((H/'registros/pack-controles-v2.json').read_text());excluded={'06C2E55646C15308','2F39A19E8F4113A4','87517DF7CA76195D7','C699C8D342C15815'}
group=sys.argv[1] if len(sys.argv)>1 else 'all'
for p in (Q/'texturas-originales').glob('*.png'):
 if group=='font' and '_128x32_' not in p.name:continue
 if group=='other' and '_128x32_' in p.name:continue
 key=p.stem.split('_')[2]
 if key not in excluded:d['textures'][key]='prueba-aviso-circulo.png'
dest=Q/'datos/mods/0004003000008F02/textures';(dest/'pack.json').write_text(json.dumps({'name':'DIAGNOSTICO SOLO QA','options':{'use_new_hash':True,'flip_png_files':True},'textures':d['textures']}));import shutil;shutil.copy2(H/'recursos/prueba-aviso-circulo.png',dest/'prueba-aviso-circulo.png')
images=Q/('capturas-sonda-'+group);images.mkdir(exist_ok=True);env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),RUST_LOG='info',PUENTE_CAPTURAS=str(images),ZAKURO_REPLAY=str(Q/'reloj-fijo.txt'))
rom=R.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
with (H/'registros/sonda-recursos.log').open('wb') as out:res=subprocess.run([str(R/'motor/zakuro-home.exe'),str(rom),'--recompiled',str(R/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'--data',str(Q/'datos'),'--headless','600','--mute','--rasterizer','hardware'],env=env,cwd=R,stdout=out,stderr=subprocess.STDOUT,timeout=60)
assert res.returncode==0
from PIL import Image
for p in images.glob('*.ppm'):Image.open(p).save(p.with_suffix('.png'))
print('Sonda de recursos completada solamente en QA',flush=True)
