from pathlib import Path
import struct,json,hashlib
ROOT=Path(__file__).resolve().parent.parent
NAND=Path(r'F:\Seagate\3ds\Logica\HOME-original\Citra\user\nand\00000000000000000000000000000000\title')
OUT=ROOT/'HOME/diagnostico/nand-romfs'
OUT.mkdir(parents=True,exist_ok=True)
manifest=[]
for group in ('00040010','0004009b','000400db'):
 base=NAND/group
 if not base.exists():continue
 for title in base.iterdir():
  if group=='00040010' and title.name!='00021000':continue
  contents=title/'content'
  for tmd in contents.glob('*.tmd'):
   data=tmd.read_bytes()
   sig=struct.unpack_from('>I',data,0)[0]
   sigsize={0x10000:0x240,0x10001:0x140,0x10002:0x80,0x10003:0x240,0x10004:0x140,0x10005:0x80}.get(sig)
   if sigsize is None:raise ValueError('Firma TMD desconocida')
   count=struct.unpack_from('>H',data,sigsize+0x9e)[0]
   for i in range(count):
    cid,index=struct.unpack_from('>IH',data,sigsize+0x9c4+i*0x30)
    source=contents/f'{cid:08x}.app'
    if not source.exists():continue
    app=source.read_bytes()
    if app[0x100:0x104]!=b'NCCH':raise ValueError('NCCH no válido')
    off,size=struct.unpack_from('<II',app,0x1b0);off*=512;size*=512
    if not size:continue
    ivfc=app[off:off+size]
    if ivfc[:4]!=b'IVFC':raise ValueError('RomFS no descifrado')
    master=struct.unpack_from('<I',ivfc,8)[0];block=1<<struct.unpack_from('<I',ivfc,0x4c)[0]
    level3=(0x60+master+block-1)&~(block-1)
    image=ivfc[level3:]
    if image[:4]!=b'\x28\x00\x00\x00':raise ValueError('RomFS nivel 3 no válido')
    target=OUT/f'{group}{title.name}_{index:04X}.bin'.upper()
    target.write_bytes(image)
    manifest.append({'titulo':group+title.name,'indice':index,'origen':str(source),'destino':str(target),'sha256':hashlib.sha256(image).hexdigest()})
(ROOT/'HOME/registros/nand-exportada.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Archivos NAND locales exportados:',len(manifest))
