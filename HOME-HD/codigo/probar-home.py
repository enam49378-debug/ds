from pathlib import Path
import os,sys,subprocess,time,json,re,shutil
r=Path(__file__).parents[1];test=r/'prueba/Citra';tag=sys.argv[1] if len(sys.argv)>1 else 'original'
assert re.fullmatch('[a-z0-9-]+',tag)
log=test/'user/log/citra_log.txt'
if log.exists():log.rename(log.with_name('anterior-'+str(time.time_ns())+'.txt'))
env=os.environ.copy();env.update(TMP=str(r/'tmp'),TEMP=str(r/'tmp'),SDL_VIDEODRIVER='windows',SDL_AUDIODRIVER='dummy',BBS_LAB_HIDDEN='1')
app=test/'user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app'
(r/'validacion').mkdir(exist_ok=True)
start=time.monotonic()
with (r/'validacion'/('host-'+tag+'.txt')).open('wb') as f:
 p=subprocess.Popen([str(test/'citra-bbs-lab.exe'),str(app)],cwd=test,env=env,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 try:
  while time.monotonic()-start<24 and p.poll() is None:time.sleep(.25)
 finally:
  alive=p.poll() is None
  if alive:p.terminate()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill();p.wait()
raw=log.read_text(encoding='utf-8',errors='replace') if log.exists() else ''
(r/'validacion'/('log-'+tag+'.txt')).write_text(raw,encoding='utf-8')
host=(r/'validacion'/('host-'+tag+'.txt')).read_text(encoding='utf-8',errors='replace')
imgs=list((test/'user/dump/textures/0004003000008F02').glob('*.png'))
result=dict(tag=tag,seconds=round(time.monotonic()-start,2),alive_at_test_end=alive,exit_code=p.returncode,hidden='BBS_LAB_WINDOW_HIDDEN=1' in host,textures_dumped=len(imgs),critical_lines=[l for l in host.splitlines() if '<Critical>' in l or 'OutOfDeviceMemory' in l],custom_texture_messages=[l for l in host.splitlines() if 'custom' in l.lower() or 'material' in l.lower()])
(r/'validacion'/('prueba-'+tag+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
