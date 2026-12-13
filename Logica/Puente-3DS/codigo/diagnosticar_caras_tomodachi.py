from pathlib import Path
import os,subprocess,shutil,json,hashlib,time,sys
from PIL import Image
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'revision-tomodachi-caras';Q.mkdir(exist_ok=True)
D=Q/'datos';D.mkdir(exist_ok=True)
for rel in ['sysdata','config-blocks','user/savedata/000400000008C400','user/extdata/00000000000008C4']:
 s=R/'datos'/rel
 if s.exists():shutil.copytree(s,D/rel,dirs_exist_ok=True)
for rel in ['user/extdata/00000000000008C4.format']:
 s=R/'datos'/rel
 if s.exists():shutil.copy2(s,D/rel)
C=Q/'configuracion/zakuro';C.mkdir(parents=True,exist_ok=True);shutil.copy2(R/'configuracion/zakuro/settings.toml',C/'settings.toml')
env=os.environ.copy()
for k in list(env):
 if k.startswith('PUENTE_') or k.startswith('ZAKURO_'):env.pop(k,None)
env.update(APPDATA=str(C.parent),LOCALAPPDATA=str(C.parent),TEMP=str(Q),TMP=str(Q),RUST_LOG='info',PUENTE_CAPTURAS=str(Q/'antes'),ZAKURO_DUMP_TEXTURES=str(Q/'texturas'),ZAKURO_TEXTURE_HASHES=str(Q/'texturas.txt'))
exe=R/'motor/zakuro-sesion-transicion.exe';rom=Path(r'F:\Seagate\Juegos 3ds\Tomodachi Life (Europe) (En,Fr,De,Es,It,Nl) (Rev 2).3ds');dll=R/'compilados/732180fb64e71aadc3798fbe/000400000008C400.dll'
args=[str(exe),str(rom),'--recompiled',str(dll),'--data',str(D),'--renderer','vulkan','--rasterizer','hardware','--headless',os.environ.get('TOMO_FRAMES','2400'),'--mute']
replay=Q/'replay.txt'
if replay.exists():env['ZAKURO_REPLAY']=str(replay)
with (Q/'antes.log').open('wb') as f:r=subprocess.run(args,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=360)
for p in (Q/'antes').glob('*.ppm'):Image.open(p).save(p.with_suffix('.png'))
print(json.dumps({'exit':r.returncode,'folder':str(Q),'textures':len(list((Q/'texturas').glob('*.png')))},ensure_ascii=False))
