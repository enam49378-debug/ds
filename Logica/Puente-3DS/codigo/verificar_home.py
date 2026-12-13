"""Bounded framebuffer verification of the actual original HOME."""
from pathlib import Path
import os,sys,subprocess,re,json,shutil
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
label=sys.argv[1];frames=int(sys.argv[2]) if len(sys.argv)>2 else 1200
sys.path.insert(0,str(ROOT/'codigo'))
import preparar_home
preparar_home.prepare()
shutil.copy2(ROOT/'construccion/home/release/zakuro.exe',ROOT/'motor/zakuro-home.exe')
images=ROOT/'HOME/revision-pruebas'/('capturas-'+label);images.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env.update(APPDATA=str(ROOT/'HOME/configuracion'),LOCALAPPDATA=str(ROOT/'HOME/configuracion'),TEMP=str(ROOT/'HOME/temporal'),TMP=str(ROOT/'HOME/temporal'),RUST_LOG=os.environ.get('PUENTE_PRUEBA_LOG','info,zakuro_core::services::am=debug'),PUENTE_CAPTURAS=str(images))
log=ROOT/'HOME/registros'/('revision-HOME-'+label+'.log')
rom=ROOT.parent/'HOME-original/Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
command=[str(ROOT/'motor/zakuro-home.exe'),str(rom),'--recompiled',str(ROOT/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll'),'--data',str(ROOT/'HOME/datos'),'--headless',str(frames),'--mute','--rasterizer','hardware']
with log.open('wb') as output:result=subprocess.run(command,cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT,timeout=60)
text=log.read_text(errors='replace');fatal=any(x in text for x in ('the title reported a fatal error','the title stopped on a fault','guest called svcBreak','panicked at'))
colors={}
for p in images.glob('*.ppm'):
 im=Image.open(p);im.save(p.with_suffix('.png'));colors[p.stem]=len(im.getcolors(im.width*im.height) or []);print(p.stem,im.size,'colores',colors[p.stem])
print('Exit',result.returncode,'fatal',fatal)
print('\n'.join(l for l in text.splitlines() if re.search('^(Completed|[0-9.]+ MIPS|fatal errors:)',l) or 'AM local' in l or 'AM missing' in l))
print(text[-600:])
visual=len(colors)==2 and all(n>100 for n in colors.values())
transition=(ROOT/'HOME/datos/puente-launch.txt').exists() and os.environ.get('PUENTE_PRUEBA_TRANSICION')=='1'
print('Imagen válida:',visual,'transición:',transition)
raise SystemExit(1 if result.returncode or fatal or not (visual or transition) else 0)
