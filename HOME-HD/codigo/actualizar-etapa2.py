"""Upgrade our own texture pack while retaining the initial uninstall state."""
from pathlib import Path
import json,hashlib,shutil,datetime,os,re
R=Path(__file__).parents[1];C=Path(r'F:\Seagate\3ds\Logica\HOME-original\Citra');T=C/'user/load/textures/0004003000008F02';S=R/'paquete/0004003000008F02';STATE=R/'instalacion.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def upgrade(check_only=False):
 state=json.loads(STATE.read_text(encoding='utf-8'));manifest=json.loads((R/'paquete-manifiesto.json').read_text(encoding='utf-8'))
 files={x['id']+'.png':x['png_sha256'] for x in manifest['resources']};files['pack.json']=sha(S/'pack.json')
 for n,h in files.items():assert Path(n).name==n and sha(S/n)==h,n
 for n,x in state['files'].items():
  p=T/n
  if x.get('removed_in_upgrade') and not p.exists():continue
  assert p.exists() and sha(p)==x['installed_sha256'],'Hay un cambio externo; se conserva: '+str(p)
 for n in files:
  assert n in state['files'] or not (T/n).exists(),'Colisión con un archivo ajeno: '+n
 print('Actualización comprobada:',len(files)-1,'recursos; sin cambios externos en archivos propios')
 if check_only:return
 stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S');backup=R/('respaldo-actualizacion-'+stamp);(backup/'textures').mkdir(parents=True)
 shutil.copy2(STATE,backup/STATE.name)
 for n,x in state['files'].items():
  if (T/n).exists():shutil.copy2(T/n,backup/'textures'/n)
 watched=list(state['protected_sha256']);protected={p:sha(Path(p)) for p in watched if Path(p).is_file()}
 # Load on demand: avoid decoding all font sheets on the external HDD at boot.
 ini=C/'user/config/custom/0004003000008F02.ini';text=ini.read_text(encoding='utf-8-sig');shutil.copy2(ini,backup/ini.name)
 utility=re.search(r'(?ms)^\[Utility\]\r?\n(.*?)(?=^\[|\Z)',text)
 if utility:
  body=utility[1];current=re.search(r'(?m)^preload_textures=([^\r\n]*)',body)
  previous_installed=state['keys']['Utility']['preload_textures']['installed']
  if current and current[1]==previous_installed:
   body=re.sub(r'(?m)^preload_textures=[^\r\n]*','preload_textures=false',body);text=text[:utility.start(1)]+body+text[utility.end(1):]
  elif current and current[1]!='false':raise RuntimeError('El ajuste de precarga cambió después; se conserva')
 state['keys']['Utility']['preload_textures']['installed']='false'
 # The initial backup still defines pre-HD restoration values.
 state['upgraded_at']=datetime.datetime.now().isoformat();state['upgrade_backup']=backup.name;state['package_version']=manifest['version'];state['active_files']=sorted(files)
 for n,x in state['files'].items():x['removed_in_upgrade']=n not in files
 for n,h in files.items():
  if n not in state['files']:state['files'][n]=dict(previous_sha256=None)
  state['files'][n].update(installed_sha256=h,removed_in_upgrade=False)
 pending=R/'instalacion-pendiente.json';pending.write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf-8')
 # Publish pack.json last, after all referenced PNGs exist.
 for n in [n for n in files if n!='pack.json']+['pack.json']:
  temp=T/(n+'.home-hd-new');shutil.copy2(S/n,temp);os.replace(temp,T/n)
 temp_ini=ini.with_name(ini.name+'.home-hd-new');temp_ini.write_text(text,encoding='utf-8',newline='\n');os.replace(temp_ini,ini)
 for n,x in state['files'].items():
  if x.get('removed_in_upgrade') and (T/n).exists():
   assert (T/n).resolve().parent==T.resolve() and sha(T/n)==x['installed_sha256'];(T/n).unlink()
 assert protected=={p:sha(Path(p)) for p in protected},'Cambió un archivo protegido durante la copia'
 for n,h in files.items():assert sha(T/n)==h,n
 state['last_upgrade_protected_sha256']=protected;pending.write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf-8');os.replace(pending,STATE)
 print('Actualizados',len(files)-1,'recursos HD. Respaldo:',backup)
if __name__=='__main__':
 import sys
 upgrade('--comprobar' in sys.argv)
