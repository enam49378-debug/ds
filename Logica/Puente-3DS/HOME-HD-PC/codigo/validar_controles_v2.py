from pathlib import Path
import sys,json,shutil,hashlib,subprocess,os,re
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';Q=H/'pruebas';sys.path.insert(0,str(R/'codigo'));import mando_home
source=mando_home.SOURCE;manifest=json.loads((source/'font-manifest.json').read_text(encoding='utf-8-sig'));font=Q/'datos/sysdata/shared_font.bin';saved=font.read_bytes();old=mando_home.original_font();new=mando_home.lz11((source/'cbf_std.bcfnt.lz').read_bytes());raw=bytearray((R.parent/'HOME-original/Citra/user/sysdata/shared_font.bin').read_bytes());assert len(old)==len(new)
for i,(a,b) in enumerate(zip(old,new)):
 if a!=b:assert raw[128+i]==a;raw[128+i]=b
mod=Q/'datos/mods/0004003000008F02/romfs';prior={}
try:
 font.write_bytes(raw)
 for name,info in manifest['home_files'].items():
  target=mod/name;prior[name]=target.read_bytes() if target.exists() else None;data=(source/name).read_bytes();assert hashlib.sha256(data).hexdigest()==info['sha256'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
 env=os.environ.copy();env.update(HD_LABEL='ps5-controles-validado-6x',HD_REPLAY=str(Q/'ajustes.txt'))
 subprocess.run([sys.executable,'-B',str(H/'codigo/probar_calidad.py'),'6','hd'],env=env,check=True)
finally:
 font.write_bytes(saved)
 for name,data in prior.items():
  target=mod/name
  if data is None:target.unlink()
  else:target.write_bytes(data)
