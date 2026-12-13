"""Validated manifest and asynchronous AOT preparation for a single Zakuro window."""
from pathlib import Path
import json,sys,os,subprocess,tomllib,shutil
import puente
R=puente.ROOT
q=lambda x:json.dumps(str(x),ensure_ascii=False)
def title_text(t):
 return '\n'.join(k+' = '+q(v) for k,v in t.items() if v is not None)+'\n'
def manifest(records,qa=False):
 data=R/'HOME/datos';game_data=R/'datos'
 if qa:
  base=R/'HOME/revision-pruebas/sesion-integrada';base.mkdir(parents=True,exist_ok=True)
  data=R/'HOME-HD-PC/pruebas/datos';game_data=base/'juego';game_data.mkdir(exist_ok=True)
  for n in ['sysdata','config-blocks']:
   if (R/'datos'/n).is_dir():shutil.copytree(R/'datos'/n,game_data/n,dirs_exist_ok=True)
 home={'id':'0004003000008F02','name':'Nintendo 3DS HOME','path':str(R.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'),'dll':str(R/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'sha':puente.digest(R/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'icon':str(data/'nand-romfs/0004003000008F02_icon.bin')}
 titles=[]
 for tid,item in records.items():
  if item['media']!=1 or tid=='000400000FBB5300':continue
  rom=Path(item['ruta']);entry=puente.find_cached(puente.identity(rom));titles.append({'id':tid,'name':rom.stem,'path':str(rom),'dll':entry['biblioteca'] if entry else None,'sha':entry['biblioteca_sha256'] if entry else None,'icon':str(data/'nand-romfs'/(tid+'_icon.bin'))})
 for t in titles:
  try:
   smdh=Path(t['icon']).read_bytes();label=smdh[8+5*512:8+5*512+128].decode('utf-16le').split('\0')[0].strip();t['name']=label or t['name']
  except (OSError,UnicodeError):pass
 text='root = '+q(R)+'\npython = '+q(sys.executable)+'\ngame_data = '+q(game_data)+'\nhome_data = '+q(data)+'\n[home]\n'+title_text(home)
 for t in titles:text+='\n[[titles]]\n'+title_text(t)
 p=R/('HOME/revision-pruebas/sesion-integrada/plan.toml' if qa else 'HOME/temporal/session-plan.toml');p.write_text(text,encoding='utf-8');return p

def run(engine,rom,library,records,env,log):
 plan=manifest(records);env=env.copy();env['PUENTE_SESSION']=str(plan)
 return puente.run_command([engine,rom,'--recompiled',library,'--data',R/'HOME/datos','--renderer','vulkan','--rasterizer','hardware'],log,env)

if __name__=='__main__':
 records=json.loads((R/'HOME/datos/catalogo.json').read_text());print(manifest(records,qa='--qa' in sys.argv))
