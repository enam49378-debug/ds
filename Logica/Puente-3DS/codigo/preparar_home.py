"""Prepare a private HOME profile from local files, without editing Citra or ROMs."""
from pathlib import Path
import struct,json,shutil,hashlib
ROOT=Path(__file__).resolve().parent.parent
CITRA=ROOT.parent/'HOME-original/Citra/user'
NAND=CITRA/'nand/00000000000000000000000000000000/title'
def _games_folder():
    # Misma regla que el lanzador: carpeta elegida por el usuario, o 'Juegos 3ds' junto al proyecto.
    try:
        saved=Path((ROOT/'configuracion/carpeta-juegos.txt').read_text(encoding='utf-8-sig').strip())
        if saved.is_dir():return saved
    except OSError:pass
    for guess in (Path(ROOT.drive+'/')/'Seagate'/'Juegos 3ds',Path(ROOT.drive+'/')/'Juegos 3ds',Path(r'F:\Seagate\Juegos 3ds')):
        if guess.is_dir():return guess
    return Path(r'F:\Seagate\Juegos 3ds')
GAMES=_games_folder()
DATA=ROOT/'HOME/datos'
CACHE_FILE=ROOT/'HOME/cache-recursos.json'
CACHE=json.loads(CACHE_FILE.read_text(encoding='utf-8')) if CACHE_FILE.exists() else {}

def read_at(path,offset,size):
    with path.open('rb') as f:f.seek(offset);return f.read(size)

def ncch_offset(path):
    header=read_at(path,0,0x220)
    if header[0x100:0x104]==b'NCCH':return 0
    if header[0x100:0x104]==b'NCSD':return struct.unpack_from('<I',header,0x120)[0]*512
    if path.suffix.lower()=='.cia' and len(header)>=0x20:
        hs,cs,ts,ms=struct.unpack_from('<I',header,0)[0],*struct.unpack_from('<III',header,8)
        align=lambda n:(n+63)&~63
        return align(align(align(align(hs)+cs)+ts)+ms)
    raise ValueError('No contiene NCCH legible')

def export_title(path,media,out,romfs=False,index=0):
    key=str(path)+'|'+str(media)+'|'+str(index)
    state=[path.stat().st_size,path.stat().st_mtime_ns]
    cached=CACHE.get(key)
    if cached and cached['estado']==state and all((out/name).is_file() for name in cached['salidas']):return cached['titulo']
    outputs=[]
    base=ncch_offset(path);h=read_at(path,base,0x210)
    if h[0x100:0x104]!=b'NCCH':raise ValueError('Contenido cifrado o no ejecutable')
    tid=struct.unpack_from('<Q',h,0x118)[0]
    version=struct.unpack_from('<H',h,0x20e)[0] if len(h)>0x20f and struct.unpack_from('<I',h,0x180)[0] else 0
    eo,es=struct.unpack_from('<II',h,0x1a0)
    if eo and es:
        table=read_at(path,base+eo*512,0x200)
        for slot in range(10):
            row=table[slot*16:slot*16+16];name=row[:8].split(b'\0',1)[0].decode('ascii',errors='ignore')
            if name not in ('icon','banner','logo'):continue
            offset,size=struct.unpack_from('<II',row,8)
            payload=read_at(path,base+eo*512+0x200+offset,size)
            if len(payload)!=size:raise ValueError('ExeFS incompleto')
            if name=='icon' and payload[:4]==b'SMDH' and media==1:
                payload=bytearray(payload);struct.pack_into('<I',payload,0x2018,0x7fffffff)
            filename=f'{tid:016X}_{name}.bin';(out/filename).write_bytes(payload);outputs.append(filename)
    if romfs:
        ro,rs=struct.unpack_from('<II',h,0x1b0)
        if ro and rs:
            ivfc=read_at(path,base+ro*512,0x1000)
            if ivfc[:4]==b'IVFC':
                master=struct.unpack_from('<I',ivfc,8)[0];power=struct.unpack_from('<I',ivfc,0x4c)[0]
                if power>24:raise ValueError('Bloque RomFS no válido')
                block=1<<power;start=(0x60+master+block-1)&~(block-1)
                payload=read_at(path,base+ro*512+start,rs*512-start)
                if payload[:4]==b'\x28\0\0\0':
                    filename=f'{tid:016X}_{index:04X}.bin';(out/filename).write_bytes(payload);outputs.append(filename)
    item={'id':f'{tid:016X}','media':media,'version':version,'bytes':path.stat().st_size,'ruta':str(path)} if eo and es else None
    CACHE[key]={'estado':state,'salidas':outputs,'titulo':item}
    return item

def prepare():
    for relative in ('nand-romfs','sysdata','user','config-blocks'):(DATA/relative).mkdir(parents=True,exist_ok=True)
    out=DATA/'nand-romfs';records={};errors=[]
    shutil.copy2(CITRA/'sysdata/shared_font.bin',DATA/'sysdata/shared_font.bin')
    for path in NAND.glob('*/*/content/*.app'):
        try:
            h=read_at(path,0,0x210)
            if h[0x100:0x104]!=b'NCCH':continue
            # TMD determines the content index, including manual/data archives.
            index=0;tmd_version=None;active=True
            tmds=list(path.parent.glob('*.tmd'))
            if tmds:
                t=tmds[0].read_bytes();sig={0x10000:0x240,0x10001:0x140,0x10002:0x80,0x10003:0x240,0x10004:0x140,0x10005:0x80}.get(struct.unpack_from('>I',t,0)[0])
                if sig:
                    tmd_version=struct.unpack_from('>H',t,sig+0x9c)[0]
                    count=struct.unpack_from('>H',t,sig+0x9e)[0];active=False
                    for i in range(count):
                        cid,ix=struct.unpack_from('>IH',t,sig+0x9c4+i*48)
                        if cid==int(path.stem,16):index=ix;active=True;break
            if not active:continue
            item=export_title(path,0,out,romfs=True,index=index)
            if item and index==0:
                if tmd_version is not None:item['version']=tmd_version
                records[item['id']]=item
        except (OSError,ValueError,struct.error) as error:errors.append({'ruta':str(path),'error':str(error)})
    for path in sorted(GAMES.iterdir()):
        if path.suffix.lower() not in ('.3ds','.cia','.cxi','.app'):continue
        try:
            item=export_title(path,1,out)
            if item and item['id'].startswith('00040000'):records[item['id']]=item
        except (OSError,ValueError,struct.error) as error:errors.append({'ruta':str(path),'error':str(error)})
    # Import only console setup blocks; no account credentials or network keys.
    config=CITRA/'nand/data/00000000000000000000000000000000/sysdata/00010017/00000000/config'
    b=config.read_bytes()
    for i in range(struct.unpack_from('<H',b,0)[0]):
        block,offset,size,flags=struct.unpack_from('<IIHH',b,4+i*12)
        target=DATA/'config-blocks'/f'{block:08X}.bin'
        if block in (0x50001,0x70001,0xa0002,0xb0000,0xb0001,0xd0000,0x110000) and not target.exists():
            value=(b[8+i*12:12+i*12] if size<=4 else b[offset:offset+size])[:size];target.write_bytes(value)
    # Seed HOME's save only once. Later selections are preserved here, separately from Citra.
    archive=DATA/'user/nand/system-save/000000000002008F'
    if not archive.exists():
        archive.mkdir(parents=True);archive.with_suffix('.format').write_bytes(struct.pack('<IIII',0x10000,0,1,0))
        original=CITRA/'nand/data/00000000000000000000000000000000/sysdata/0002008f/00000000/Launcher.dat'
        if original.exists():shutil.copy2(original,archive/'Launcher.dat')
    # Migrate the existing real icon cache and layout once, on private copies.
    imported=DATA/'cache-home-importada.json'
    if not imported.exists():
        origin=CITRA/'sdmc/Nintendo 3DS/00000000000000000000000000000000/00000000000000000000000000000000/extdata/00000000/0000008F/user'
        destination=DATA/'user/extdata/000000000000008F';destination.mkdir(parents=True,exist_ok=True)
        backup=ROOT/'HOME/revision-pruebas/cache-previa-importacion';backup.mkdir(parents=True,exist_ok=True)
        copied=[]
        for name in ('Cache.dat','CacheD.dat','SaveData.dat'):
            source=origin/name;target=destination/name
            if source.is_file():
                if target.exists() and not (backup/name).exists():shutil.copy2(target,backup/name)
                shutil.copy2(source,target);copied.append(name)
        imported.write_text(json.dumps({'origen':str(origin),'archivos':copied}),encoding='utf-8')
    # Bootstrap from the existing valid profile. Creating a completely empty
    # console profile is not supported by the bridge yet.
    origin=CITRA/'sdmc/Nintendo 3DS/00000000000000000000000000000000/00000000000000000000000000000000/extdata/00000000/0000008F/user'
    destination=DATA/'user/extdata/000000000000008F';destination.mkdir(parents=True,exist_ok=True)
    for name,size in [('Cache.dat',5768),('CacheD.dat',5045760),('SaveData.dat',11680)]:
        target=destination/name
        if not target.exists():
            source=origin/name
            if not source.is_file() or source.stat().st_size!=size:raise ValueError('Falta el perfil inicial válido del HOME: '+name)
            shutil.copy2(source,target)
    if not destination.with_suffix('.format').exists():destination.with_suffix('.format').write_bytes(struct.pack('<IIII',0x1000000,0,3,0))
    settings=ROOT/'HOME/configuracion/zakuro/settings.toml';settings.parent.mkdir(parents=True,exist_ok=True)
    if not settings.exists():settings.write_text('language="spanish"\nrenderer="vulkan"\nhardware_rasterizer=true\nresolution=3\ntexture_packs=true\nrecompiled=true\nscale=2\nlayout="large_top"\nfilter="pixels"\ncamera="Nothing"\nvolume=1.0\n',encoding='utf-8')
    import calidad_pc
    calidad_pc.apply('home')
    rows=list(records.values());tsv=''.join(f"{x['id']}\t{x['media']}\t{x['version']}\t{x['bytes']}\t{x['ruta']}\n" for x in rows)
    temp=DATA/'installed-titles.tsv.tmp';temp.write_text(tsv,encoding='utf-8');temp.replace(DATA/'installed-titles.tsv')
    (DATA/'catalogo.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    (DATA/'puente-habilitado').write_text('Puente HOME AOT\n',encoding='utf-8')
    report={'titulos':len(rows),'juegos':[x for x in rows if x['media']==1],'errores':errors}
    (ROOT/'HOME/registros/preparacion-perfil.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    CACHE_FILE.write_text(json.dumps(CACHE,ensure_ascii=False),encoding='utf-8')
    print('Perfil HOME preparado:',len(rows),'títulos;',len(report['juegos']),'juegos locales;',len(errors),'archivos omitidos.',flush=True)
    return records

if __name__=='__main__':prepare()
