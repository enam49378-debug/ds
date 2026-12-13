from pathlib import Path
import os,subprocess,json,re
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';Q=H/'pruebas';data=Q/'datos';request=data/'puente-launch.txt';request.unlink(missing_ok=True)
env=os.environ.copy();env.update(APPDATA=str(Q/'configuracion'),LOCALAPPDATA=str(Q/'configuracion'),TEMP=str(Q),TMP=str(Q),RUST_LOG='info',ZAKURO_REPLAY=str(R/'HOME/revision-pruebas/botones-periodo-variable.txt'))
rom=R.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
command=[str(R/'motor/zakuro-home.exe'),str(rom),'--recompiled',str(R/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'--data',str(data),'--headless','1200','--mute','--rasterizer','hardware']
log=H/'registros/handoff-hd-final.log'
with log.open('wb') as out:result=subprocess.run(command,cwd=R,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=60)
s=log.read_text(errors='replace');assert result.returncode==0 and request.exists();tid=request.read_text().strip();assert tid=='0004000000053F00',tid
assert 'texture pack in' in s and 'at 4x through Vulkan' in s;request.unlink()
(H/'registros/handoff-hd-final.json').write_text(json.dumps({'correcto':True,'seleccion':tid,'input':'boton A sin toque','pack_hd':True},indent=2));print('HOME HD seleccionó correctamente Mario con A',flush=True)
