"""Install/restore only this HOME texture pack and its per-title keys."""
from pathlib import Path
import sys,json,hashlib,re,shutil,datetime,argparse,os
ROOT=Path(__file__).parents[1]
CITRA=Path(r'F:\Seagate\3ds\Logica\HOME-original\Citra')
P=argparse.ArgumentParser();P.add_argument('--restaurar',action='store_true');P.add_argument('--comprobar',action='store_true');args=P.parse_args()
TARGET=CITRA/'user/load/textures/0004003000008F02';INI=CITRA/'user/config/custom/0004003000008F02.ini';STATE=ROOT/'instalacion.json'
SETTINGS={'Renderer':{'texture_filter':'0','texture_filter\\default':'false','texture_filter\\use_global':'false'},'Utility':{'custom_textures':'true','custom_textures\\default':'false','custom_textures\\use_global':'false','preload_textures':'false','preload_textures\\default':'false','preload_textures\\use_global':'false','async_custom_loading':'false','async_custom_loading\\default':'false','async_custom_loading\\use_global':'false'}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def block(text,section):return re.search(r'(?ms)^\['+re.escape(section)+r'\]\r?\n(.*?)(?=^\[|\Z)',text)
def get_key(text,section,key):
 m=block(text,section)
 if not m:return None
 x=re.search(r'(?m)^'+re.escape(key)+r'=([^\r\n]*)',m[1]);return x[1] if x else None
def set_key(text,section,key,value):
 m=block(text,section)
 if not m:
  if value is None:return text
  text=text.rstrip()+'\n\n['+section+']\n';m=block(text,section)
 body=m[1];pattern=r'(?m)^'+re.escape(key)+r'=[^\r\n]*(?:\r?\n)?'
 if re.search(pattern,body):body=re.sub(pattern,'' if value is None else lambda x:key+'='+value+'\n',body)
 elif value is not None:body=body.rstrip()+'\n'+key+'='+value+'\n'
 return text[:m.start(1)]+body+text[m.end(1):]
def write_ini(text):
 INI.parent.mkdir(parents=True,exist_ok=True);temp=INI.with_name(INI.name+'.home-hd-new');temp.write_text(text,encoding='utf-8',newline='\n');os.replace(temp,INI)
def protected_files():
 files=[Path(r'F:\Seagate\3ds\citra.exe'),CITRA/'citra-real.exe',CITRA.parent/'Iniciar-Citra-PC.ps1',CITRA.parent/'Control-PS5/Detectar-PS5.ps1',CITRA.parent/'Control-PS5/font-manifest.json']
 files += [p for p in (CITRA/'user/load/mods').rglob('*') if p.is_file()]
 files += list((CITRA/'user/nand/00000000000000000000000000000000/title/00040030/00008f02/content').glob('*'))
 return {str(p):sha(p) for p in files if p.is_file()}
if args.restaurar:
 if not STATE.exists():raise SystemExit('No hay una instalación HD activa registrada.')
 state=json.loads(STATE.read_text(encoding='utf-8'));saved=ROOT/state['backup'];warnings=[]
 text=INI.read_text(encoding='utf-8-sig') if INI.exists() else ''
 for section,keys in state['keys'].items():
  for key,change in keys.items():
   if get_key(text,section,key)==change['installed']:text=set_key(text,section,key,change['previous'])
   else:warnings.append('Se conserva el ajuste modificado después: '+section+'.'+key)
 write_ini(text)
 for name,entry in state['files'].items():
  dest=TARGET/name
  if dest.exists() and sha(dest)!=entry['installed_sha256']:
   warnings.append('Se conserva el archivo modificado después: '+name);continue
  original=saved/'textures'/name
  if entry['previous_sha256'] is not None:
   assert sha(original)==entry['previous_sha256'];shutil.copy2(original,dest)
  elif dest.exists():
   assert dest.resolve().parent==TARGET.resolve();dest.unlink()
 (ROOT/'ultima-restauracion.json').write_text(json.dumps(dict(warnings=warnings,backup=state['backup']),indent=2),encoding='utf-8')
 STATE.rename(ROOT/('instalacion-retirada-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json'))
 print('Recursos HD retirados. Se conservaron los demás archivos y ajustes.')
 for warning in warnings:print(warning)
 raise SystemExit(0)
manifest=json.loads((ROOT/'paquete-manifiesto.json').read_text(encoding='utf-8'));source=ROOT/'paquete/0004003000008F02'
files={x['id']+'.png':x['png_sha256'] for x in manifest['resources']};files['pack.json']=sha(source/'pack.json')
for name,value in files.items():
 assert Path(name).name==name and sha(source/name)==value,'No pasa SHA256: '+name
if not (CITRA/'citra-real.exe').is_file():raise SystemExit('No se encuentra la copia prevista de Citra: '+str(CITRA))
if STATE.exists():
 existing=json.loads(STATE.read_text(encoding='utf-8'))
 if all((TARGET/name).exists() and sha(TARGET/name)==value for name,value in files.items()):
  print('El paquete HOME HD ya está instalado y sus hashes son correctos.');raise SystemExit(0)
 import importlib.util
 spec=importlib.util.spec_from_file_location('upgrade_hd',ROOT/'codigo/actualizar-etapa2.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.upgrade(check_only=args.comprobar);raise SystemExit(0)
existing_pack=TARGET/'pack.json'
if existing_pack.exists():raise SystemExit('Ya existe otro pack.json en el HOME. Se conserva sin reemplazarlo: '+str(existing_pack))
print('Paquete comprobado:',len(manifest['resources']),'recursos; destino',TARGET)
if args.comprobar:raise SystemExit(0)
originals=protected_files();stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup=ROOT/('respaldo-'+stamp);(backup/'textures').mkdir(parents=True)
text=INI.read_text(encoding='utf-8-sig') if INI.exists() else ''
if INI.exists():shutil.copy2(INI,backup/INI.name)
state=dict(backup=backup.name,citra=str(CITRA),installed_at=datetime.datetime.now().isoformat(),keys={},files={},protected_sha256=originals)
for section,keys in SETTINGS.items():
 state['keys'][section]={}
 for key,value in keys.items():
  state['keys'][section][key]=dict(previous=get_key(text,section,key),installed=value);text=set_key(text,section,key,value)
TARGET.mkdir(parents=True,exist_ok=True)
for name,value in files.items():
 dest=TARGET/name;previous=sha(dest) if dest.exists() else None
 if previous is not None:shutil.copy2(dest,backup/'textures'/name)
 state['files'][name]=dict(installed_sha256=value,previous_sha256=previous)
# Save the restore plan before changing any live file.
STATE.write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf-8')
for name in files:shutil.copy2(source/name,TARGET/name)
write_ini(text)
assert protected_files()==originals,'Cambió un archivo ajeno al paquete durante la instalación.'
for name,value in files.items():assert sha(TARGET/name)==value,name
for section,keys in SETTINGS.items():
 for key,value in keys.items():assert get_key(INI.read_text(encoding='utf-8-sig'),section,key)==value
print('Instalados',len(manifest['resources']),'recursos HD. Se cargarán en el próximo arranque habitual del HOME.')
print('Respaldo:',backup)
