import sys as _sys
if '--forzar-historico' not in _sys.argv: raise SystemExit('INSTALADOR HISTORICO: ya esta aplicado y el pack activo es posterior. Ver HOME-HD-PC/INSTALADORES.md. Para ejecutarlo igualmente use --forzar-historico.')
from pathlib import Path
import json,shutil,datetime,hashlib,ast,sys,tomllib
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';B=R/'respaldos'/('HOME-HD-PC-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
# Require the final actual-engine checks, including PS5 and game rendering.
for name in ['prueba-final-4x.json','prueba-ps5-ajustes-4x.json']:
 report=json.loads((H/'registros'/name).read_text());assert report['frames']==1200 and report['draws']>100000
log=(H/'registros/mario-final-4x.log').read_text(errors='replace');assert 'Completed after 600 frames' in log and 'at 4x through Vulkan' in log and 'running recompiled code from ' in log
textures={}
for name in ['fuentes.json','iconos.json','aliases.json','atlas.json','barra.json']:textures.update(json.loads((H/'registros'/name).read_text())['textures'])
dest=R/'HOME/datos/mods/0004003000008F02/textures';assert not dest.exists(),'Ya existe un paquete de texturas; revisar antes de sustituirlo'
changes={}
changes[R/'codigo/calidad_pc.py']=(H/'codigo/calidad_pc-preparado.py').read_bytes()
p=R/'codigo/preparar_home.py';s=p.read_text(encoding='utf-8-sig');needle="    rows=list(records.values());tsv=";assert s.count(needle)==1
s=s.replace(needle,"    import calidad_pc\n    calidad_pc.apply('home')\n"+needle);ast.parse(s);changes[p]=s.encode('utf-8')
p=R/'codigo/puente.py';s=p.read_text(encoding='utf-8-sig');needle='            entry = register(rom, args.register) if args.register else prepare(rom, env, args.cancel_file)';assert s.count(needle)==1
s=s.replace(needle,"            import calidad_pc\n            calidad_pc.apply('juegos')\n"+needle);ast.parse(s);changes[p]=s.encode('utf-8')
profile={'equipo':{'cpu':'Intel Core i7-7700K','gpu':'NVIDIA GeForce RTX 3070 Ti','ram_gib':24,'pantalla':[1920,1080]},'home':{'resolution':4,'renderer':'vulkan','hardware_rasterizer':True,'texture_packs':True,'filter':'pixels','frame_interpolation':False},'juegos':{'resolution':4,'renderer':'vulkan','hardware_rasterizer':True,'texture_packs':True,'filter':'pixels','frame_interpolation':False}}
changes[H/'perfil-pc.json']=json.dumps(profile,ensure_ascii=False,indent=2).encode('utf-8')
for name in set(textures.values()):
 path=H/'recursos'/name;assert path.is_file();changes[dest/name]=path.read_bytes()
changes[dest/'pack.json']=json.dumps({'name':'HOME recreado para PC','options':{'use_new_hash':True,'flip_png_files':True},'textures':textures},ensure_ascii=False,indent=2).encode('utf-8')
B.mkdir(parents=True);manifest=[]
for path,data in changes.items():
 previous=path.exists();relative=path.relative_to(R)
 if previous:
  backup=B/relative;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
 manifest.append({'path':str(relative),'existed':previous,'installed_sha256':hashlib.sha256(data).hexdigest()})
for relative in ['HOME/configuracion/zakuro/settings.toml','configuracion/zakuro/settings.toml']:
 path=R/relative;backup=B/relative;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
 manifest.append({'path':relative,'existed':True,'installed_sha256':None})
for path,data in changes.items():path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
sys.path.insert(0,str(R/'codigo'));import calidad_pc
calidad_pc.apply('home');calidad_pc.apply('juegos')
for item in manifest:
 if item['installed_sha256'] is None:item['installed_sha256']=hashlib.sha256((R/item['path']).read_bytes()).hexdigest()
(B/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
report={'backup':str(B),'textures_hashes':len(textures),'png_files':len(set(textures.values())),'scale_assets':8,'scale_renderer':4,'ps5_checked':True,'game_600_frames_checked':True}
(H/'registros/instalacion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
