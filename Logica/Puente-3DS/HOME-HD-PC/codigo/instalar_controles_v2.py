import sys as _sys
if '--forzar-historico' not in _sys.argv: raise SystemExit('INSTALADOR HISTORICO: ya esta aplicado y el pack activo es posterior. Ver HOME-HD-PC/INSTALADORES.md. Para ejecutarlo igualmente use --forzar-historico.')
from pathlib import Path
import json,shutil,datetime,hashlib,sys,subprocess,tomllib
from PIL import Image
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';dest=R/'HOME/datos/mods/0004003000008F02/textures';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for label in ['controles-validado-6x','ps5-controles-validado-6x']:
 report=json.loads((H/'registros'/('prueba-'+label+'.json')).read_text());assert report['frames']==1200 and report['scale']==6 and report['draws']>100000
 for name,shape in [('superior',(2400,1440)),('inferior',(1920,1440))]:assert Image.open(H/'pruebas'/('capturas-'+label)/(name+'.png')).size==shape
probe=subprocess.run(['powershell.exe','-NoProfile','-Command',"@(Get-CimInstance Win32_Process -Filter \"Name='zakuro-home.exe'\").Count"],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=15);assert probe.returncode==0 and probe.stdout.strip()=='0','Cierra el HOME antes de guardar sus ajustes; los recursos ya están preparados'
textures=json.loads((H/'registros/pack-controles-v2.json').read_text())['textures'];assert not set(['06C2E55646C15308','2F39A19E8F4113A4'])&set(textures)
assert not any('prueba-' in x for x in textures.values())
pack=dest/'pack.json';old=pack.read_bytes();assert json.loads(old)['name']=='HOME raster para PC','El paquete activo cambió; revisarlo antes de instalar'
profile=H/'perfil-pc.json';settings=R/'HOME/configuracion/zakuro/settings.toml';old_settings=tomllib.loads(settings.read_text(encoding='utf-8-sig'));game_paths=[R/'configuracion/zakuro/settings.toml',R/'motor/zakuro-juegos.exe'];game_hashes={str(p):sha(p) for p in game_paths}
B=R/'respaldos'/('HOME-controles-6x-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));B.mkdir(parents=True);(B/'pack.json').write_bytes(old);shutil.copy2(profile,B/'perfil-pc.json');shutil.copy2(settings,B/'settings-home.toml')
files=[]
for name in sorted(set(textures.values())):
 source=H/'recursos'/name;assert source.is_file();target=dest/name
 if target.exists() and sha(target)!=sha(source):
  (B/'texturas').mkdir(exist_ok=True);shutil.copy2(target,B/'texturas'/name)
 if not target.exists() or sha(target)!=sha(source):
  temp=target.with_suffix('.new.tmp');shutil.copy2(source,temp);temp.replace(target)
 files.append({'file':name,'sha256':sha(target)})
new=json.dumps({'name':'HOME raster controles 6x','options':{'use_new_hash':True,'flip_png_files':True},'textures':textures},ensure_ascii=False,indent=2).encode('utf-8');temp=dest/'pack.json.tmp';temp.write_bytes(new);temp.replace(pack)
data=json.loads(profile.read_text());data['home']['resolution']=6;profile.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');sys.path.insert(0,str(R/'codigo'));import calidad_pc;calidad_pc.apply('home')
new_settings=tomllib.loads(settings.read_text(encoding='utf-8-sig'))
for k,v in old_settings.items():
 if k not in ['resolution','renderer','hardware_rasterizer','texture_packs','filter','frame_interpolation']:assert new_settings[k]==v,k
assert all(sha(p)==game_hashes[str(p)] for p in game_paths)
report={'installed':True,'date':datetime.datetime.now().isoformat(timespec='seconds'),'backup':str(B),'pack':str(pack),'pack_sha256':sha(pack),'images':len(files),'home_resolution':6,'assets_scale':8,'top_aspect':'5:3','bottom_aspect':'4:3','game_hashes_unchanged':game_hashes,'scope':'HOME controls only; original game atlas images and 3D models unchanged','files':files}
(H/'registros/instalacion-controles-6x.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='files'}),flush=True)
