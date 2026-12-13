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
 env=os.environ.copy();env.update(HD_LABEL='ps5-ajustes-4x',HD_REPLAY=str(Q/'ajustes.txt'))
 subprocess.run([sys.executable,'-B',str(H/'codigo/probar_calidad.py'),'4','hd'],env=env,check=True)
finally:
 font.write_bytes(saved)
 for name,data in prior.items():
  target=mod/name
  if data is None:target.unlink()
  else:target.write_bytes(data)
env=os.environ.copy();env.update(HD_LABEL='final-4x');env.pop('HD_REPLAY',None)
subprocess.run([sys.executable,'-B',str(H/'codigo/probar_calidad.py'),'4','hd'],env=env,check=True)
game=Q/'juego';(game/'sysdata').mkdir(parents=True,exist_ok=True);shutil.copy2(R/'datos/sysdata/shared_font.bin',game/'sysdata/shared_font.bin');env.update(RUST_LOG='info',APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q));env.pop('PUENTE_CAPTURAS',None)
for k in ['ZAKURO_REPLAY','ZAKURO_DUMP_TEXTURES','ZAKURO_TEXTURE_HASHES']:env.pop(k,None)
log=H/'registros/mario-final-4x.log'
with log.open('wb') as out:
 result=subprocess.run([str(R/'motor/zakuro-juegos.exe'),r'F:\Seagate\Juegos 3ds\Super Mario 3D Land (Europe) (En,Fr,De,Es,It,Nl,Pt,Ru) (Rev 2).3ds','--recompiled',str(R/'compilados/0004000000053f00/0004000000053F00.dll'),'--data',str(game),'--headless','600','--mute','--rasterizer','hardware'],env=env,cwd=R,stdout=out,stderr=subprocess.STDOUT,timeout=90)
s=log.read_text(errors='replace');assert result.returncode==0 and 'Completed after 600 frames' in s and 'at 4x through Vulkan' in s and 'running recompiled code from ' in s
assert not any(x in s for x in ['the title reported a fatal error','panicked at','the title stopped on a fault'])
m=re.search(r'(\d+) draws',s);assert m and int(m[1])>0
print('Mario a 4x correcto: '+m[1]+' dibujos',flush=True)
