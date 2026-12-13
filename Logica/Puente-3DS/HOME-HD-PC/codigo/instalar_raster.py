import sys as _sys
if '--forzar-historico' not in _sys.argv: raise SystemExit('INSTALADOR HISTORICO: ya esta aplicado y el pack activo es posterior. Ver HOME-HD-PC/INSTALADORES.md. Para ejecutarlo igualmente use --forzar-historico.')
from pathlib import Path
import json,datetime,shutil,hashlib
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';dest=R/'HOME/datos/mods/0004003000008F02/textures'
source=json.loads((H/'registros/pack-raster.json').read_text());textures=source['textures'];assert all(k not in textures for k in ['06C2E55646C15308','2F39A19E8F4113A4'])
for label in ['raster-final-4x','ps5-raster-ajustes-4x']:
 report=json.loads((H/'registros'/('prueba-'+label+'.json')).read_text());assert report['frames']==1200 and report['draws']>100000
for name in textures.values():assert (H/'recursos'/name).is_file()
pack=dest/'pack.json';previous=pack.read_bytes();old=json.loads(previous);assert old['name'] in ['HOME recreado para PC','HOME raster para PC'],'El pack activo cambió; revisar antes de sustituir'
B=R/'respaldos'/('HOME-raster-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));B.mkdir(parents=True);(B/'pack.json').write_bytes(previous)
installed=[]
for name in sorted(set(textures.values())):
 target=dest/name;data=(H/'recursos'/name).read_bytes()
 if target.exists() and target.read_bytes()!=data:
  (B/'texturas').mkdir(exist_ok=True);shutil.copy2(target,B/'texturas'/name)
 if not target.exists() or target.read_bytes()!=data:
  temp=target.with_suffix('.raster.tmp');temp.write_bytes(data);temp.replace(target)
 installed.append({'file':name,'sha256':hashlib.sha256(data).hexdigest()})
new=json.dumps({'name':'HOME raster para PC','options':{'use_new_hash':True,'flip_png_files':True},'textures':textures},ensure_ascii=False,indent=2).encode('utf-8')
temp=dest/'pack.json.raster.tmp';temp.write_bytes(new);temp.replace(pack)
report={'installed':True,'date':datetime.datetime.now().isoformat(timespec='seconds'),'backup':str(B),'pack':str(pack),'pack_sha256':hashlib.sha256(new).hexdigest(),'images':len(installed),'mapped_hashes':len(textures),'generated_bar_icons':6,'catalog_atlases_excluded':['06C2E55646C15308','2F39A19E8F4113A4'],'game_config_changed':False,'original_rom_changed':False,'files':installed}
(H/'registros/instalacion-raster.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='files'}),flush=True)
