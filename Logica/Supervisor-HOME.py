"""Compatibility entry point: original HOME on the PC bridge."""
from pathlib import Path
import os,subprocess
root=Path(__file__).resolve().parent.parent
env=os.environ.copy()
env['TEMP']=env['TMP']=str(root/'Logica/Puente-3DS/temporal')
raise SystemExit(subprocess.call([str(root/'Puente.exe'),'--home'],cwd=root,env=env,creationflags=subprocess.CREATE_NO_WINDOW))
