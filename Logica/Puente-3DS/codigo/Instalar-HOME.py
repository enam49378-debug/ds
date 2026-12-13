"""Install verified native HOME entry points with backups and rollback."""
from pathlib import Path
import json,hashlib,shutil,datetime
ROOT=Path(__file__).resolve().parent.parent
BASE=ROOT.parent.parent
report=json.loads((ROOT/'HOME/registros/validacion-final.json').read_text(encoding='utf-8'))
if not (report['home_sin_errores'] and report['iconos_verificados'] and report['mario_verificado'] and report['botones_verificados'] and report['retorno_home_verificado']):raise RuntimeError('Falta validar HOME, iconos y Mario')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=ROOT/'motor/Puente-home-nuevo.exe'
for p,key in [(source,'lanzador_sha256'),(ROOT/'motor/zakuro-home.exe','motor_home_sha256'),(ROOT/'compilados/HOME-limpio-O1-20261019/0004003000008F02.dll','home_dll_sha256')]:
 if sha(p)!=report[key]:raise RuntimeError('Cambió después de validarse: '+str(p))
for name,value in report['entradas_anteriores'].items():
 if sha(Path(name))!=value:raise RuntimeError('Cambió el acceso durante la revisión: '+name)
backup=ROOT/'respaldos'/('instalacion-HOME-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));backup.mkdir()
supervisor=('"""Compatibility entry point: original HOME on the PC bridge."""\n'
 'from pathlib import Path\nimport os,subprocess\n'
 'root=Path(__file__).resolve().parent.parent\nenv=os.environ.copy()\n'
 "env['TEMP']=env['TMP']=str(root/'Logica/Puente-3DS/temporal')\n"
 "raise SystemExit(subprocess.call([str(root/'Puente.exe'),'--home'],cwd=root,env=env,creationflags=subprocess.CREATE_NO_WINDOW))\n")
bat='@echo off\r\n"F:\\Seagate\\3ds\\Puente.exe" --home\r\nexit /b %errorlevel%\r\n'
changes={BASE/'Puente.exe':source.read_bytes(),BASE/'citra.exe':source.read_bytes(),ROOT/'motor/Puente-nuevo.exe':source.read_bytes(),BASE/'INICIAR-HOME-ZAKURO.bat':bat.encode('ascii'),ROOT/'INICIAR-HOME-ZAKURO.bat':bat.encode('ascii'),ROOT.parent/'Supervisor-HOME.py':supervisor.encode('utf-8')}
manifest=[]
for i,p in enumerate(changes):
 if p.exists():
  copy=backup/(str(i)+'-'+p.name);shutil.copy2(p,copy)
  if sha(copy)!=sha(p):raise RuntimeError('No coincide respaldo '+str(p))
  manifest.append({'ruta':str(p),'copia':str(copy),'sha256':sha(copy)})
(backup/'respaldos.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
try:
 for p,content in changes.items():
  p.write_bytes(content)
  if p.read_bytes()!=content:raise RuntimeError('No coincide archivo instalado '+str(p))
except Exception:
 for item in manifest:shutil.copy2(item['copia'],item['ruta'])
 raise
(ROOT/'HOME/registros/instalacion-home.json').write_text(json.dumps({'respaldo':str(backup),'validacion':report},indent=2),encoding='utf-8')
print('Instalado:',BASE/'Puente.exe');print('Respaldo:',backup)
