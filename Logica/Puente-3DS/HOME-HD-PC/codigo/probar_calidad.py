from pathlib import Path
import os,sys,json,re,subprocess,time,shutil
from PIL import Image
R=Path(__file__).resolve().parents[1];P=R.parent
scale=int(sys.argv[1]);enabled=sys.argv[2]=='hd';label=os.environ.get('HD_LABEL',f'{sys.argv[2]}-{scale}x')
font=json.loads((R/'registros/fuentes.json').read_text());ui=json.loads((R/'registros/iconos.json').read_text())
textures=font['textures']|ui['textures'];
for extra in ['aliases.json','atlas.json','barra.json']:
 if (R/'registros'/extra).exists():textures.update(json.loads((R/'registros'/extra).read_text())['textures'])
if os.environ.get('HD_VARIANT')=='raster':textures=json.loads((R/'registros/pack-raster.json').read_text())['textures']
if os.environ.get('HD_VARIANT')=='controles-v2':textures=json.loads((R/'registros/pack-controles-v2.json').read_text())['textures']
if os.environ.get('HD_VARIANT')=='hud-v5':textures=json.loads((R/'registros/pack-hud-v5.json').read_text())['textures']
if os.environ.get('HD_VARIANT')=='iconos-ia':textures=json.loads((R/'registros/pack-hud-v5-iconos-ia.json').read_text())['textures']
if os.environ.get('HD_VARIANT')=='hud-v4':textures=json.loads((R/'registros/pack-hud-v4.json').read_text())['textures']
if os.environ.get('HD_VARIANT')=='probe-aviso':textures=json.loads((R/'registros/pack-probe-aviso.json').read_text())['textures']
dest=R/'pruebas/datos/mods/0004003000008F02/textures';dest.mkdir(parents=True,exist_ok=True)
for name in set(textures.values()):shutil.copy2(R/'recursos'/name,dest/name)
(dest/'pack.json').write_text(json.dumps({'name':'HOME recreado para PC','options':{'use_new_hash':True,'flip_png_files':True},'textures':textures},indent=2),encoding='utf-8')
settings=R/'pruebas/configuracion/zakuro/settings.toml';s=settings.read_text(encoding='utf-8-sig');s=re.sub(r'(?m)^resolution\s*=.*$',f'resolution = {scale}',s);s=re.sub(r'(?m)^texture_packs\s*=.*$',f'texture_packs = {str(enabled).lower()}',s);settings.write_text(s,encoding='utf-8')
images=R/'pruebas'/('capturas-'+label);images.mkdir(exist_ok=True)
env=os.environ.copy();env.update(APPDATA=str(R/'pruebas/configuracion'),LOCALAPPDATA=str(R/'pruebas/configuracion'),TEMP=str(R/'pruebas'),TMP=str(R/'pruebas'),PUENTE_CAPTURAS=str(images),RUST_LOG='info')
for name in ['ZAKURO_REPLAY','ZAKURO_DUMP_TEXTURES','ZAKURO_TEXTURE_HASHES','ZAKURO_DUMP_SCALE']:env.pop(name,None)
if os.environ.get('HD_REPLAY'):env['ZAKURO_REPLAY']=os.environ['HD_REPLAY']
rom=P.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
log=R/'registros'/('prueba-'+label+'.log')
with log.open('wb') as f:res=subprocess.run([str(P/'motor/zakuro-home.exe'),str(rom),'--recompiled',str(P/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'--data',str(R/'pruebas/datos'),'--headless',os.environ.get('HD_FRAMES','1200'),'--mute','--rasterizer','hardware'],cwd=P,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=90)
s=log.read_text(encoding='utf-8',errors='replace');assert res.returncode==0
assert not any(x in s for x in ['the title reported a fatal error','the title stopped on a fault','panicked at','could not read the texture pack'])
assert f'at {scale}x through Vulkan' in s
if enabled:assert 'texture pack in' in s
m=re.search(r'Completed after (\d+) frames in ([0-9.]+)(ms|s)',s);assert m
seconds=float(m[2])/(1000 if m[3]=='ms' else 1);stats=re.search(r'(\d+) draws.*gpu ([0-9.]+)(ms|s)',s);assert stats and int(stats[1])>100000
report={'scale':scale,'hd':enabled,'frames':int(m[1]),'seconds':seconds,'fps_uncapped':int(m[1])/seconds,'draws':int(stats[1]),'gpu_seconds':float(stats[2])/(1000 if stats[3]=='ms' else 1),'images':[]}
for p in images.glob('*.ppm'):
 im=Image.open(p);assert len(im.getcolors(im.width*im.height) or [])>100;im.save(p.with_suffix('.png'));report['images'].append(str(p.with_suffix('.png')))
(R/'registros'/('prueba-'+label+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)



