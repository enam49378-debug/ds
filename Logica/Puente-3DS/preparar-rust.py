from pathlib import Path
import urllib.request,json,hashlib,tarfile,time
r=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');downloads=r/'herramientas/descargas';prefix=r/'herramientas/rust';downloads.mkdir(parents=True,exist_ok=True);prefix.mkdir(exist_ok=True)
for item in json.loads((r/'registros/rust-paquetes.json').read_text()):
 dest=downloads/item['url'].rsplit('/',1)[1]
 if not dest.exists():
  with urllib.request.urlopen(item['url'],timeout=60) as response,dest.open('wb') as out:
   while chunk:=response.read(1024*1024):out.write(chunk)
 assert hashlib.sha256(dest.read_bytes()).hexdigest()==item['sha256'];print('Verified',item['name'],dest.stat().st_size,flush=True)
 n=0
 with tarfile.open(dest,'r:xz') as archive:
  for member in archive:
   parts=Path(member.name).parts
   if len(parts)<3 or not (parts[1]==item['name'] or (item['name']=='rust-std' and parts[1].startswith('rust-std-'))):continue
   relative=Path(*parts[2:]);target=(prefix/relative).resolve();assert target.is_relative_to(prefix.resolve())
   if member.isdir():target.mkdir(parents=True,exist_ok=True)
   elif member.isfile():
    target.parent.mkdir(parents=True,exist_ok=True)
    with archive.extractfile(member) as src,target.open('wb') as out:
     while chunk:=src.read(1024*1024):out.write(chunk)
    n+=1
 print('Extracted',item['name'],n,'files',flush=True)
print('Portable Rust ready',prefix,flush=True)
