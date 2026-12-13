"""Reuse the already approved DualSense glyph assets in the private HOME profile."""
from pathlib import Path
import json,hashlib,struct,subprocess,os,shutil,re
ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT.parent/'HOME-original/Control-PS5'

def lz11(data):
    if data[0]!=0x11:raise ValueError('Tipo de compresión no compatible')
    size=int.from_bytes(data[1:4],'little');i=4
    if not size:size=int.from_bytes(data[4:8],'little');i=8
    if size>16*1024*1024:raise ValueError('Fuente demasiado grande')
    out=bytearray()
    while len(out)<size:
        flags=data[i];i+=1
        for bit in range(7,-1,-1):
            if len(out)>=size:break
            if not flags&(1<<bit):out.append(data[i]);i+=1;continue
            a=data[i];i+=1;n=a>>4
            if n==0:
                b,c=data[i:i+2];i+=2;length=((a&15)<<4)+(b>>4)+17;distance=((b&15)<<8)+c+1
            elif n==1:
                b,c,d=data[i:i+3];i+=3;length=((a&15)<<12)+(b<<4)+(c>>4)+273;distance=((c&15)<<8)+d+1
            else:
                b=data[i];i+=1;length=n+1;distance=((a&15)<<8)+b+1
            if distance>len(out):raise ValueError('Referencia LZ inválida')
            for _ in range(min(length,size-len(out))):out.append(out[-distance])
    return bytes(out)

def original_font():
    image=(ROOT/'HOME/datos/nand-romfs/0004009B00014002_0000.bin').read_bytes()
    meta,size,base=struct.unpack_from('<III',image,0x1c);at=meta;end=meta+size
    while at+32<=end:
        length=struct.unpack_from('<I',image,at+28)[0]
        name=image[at+32:at+32+length].decode('utf-16le',errors='replace')
        offset,count=struct.unpack_from('<QQ',image,at+8)
        if name=='cbf_std.bcfnt.lz':return lz11(image[base+offset:base+offset+count])
        at=(at+32+length+3)&~3
    raise ValueError('No se encontró la fuente original')

def apply(force=None):
    present=bool(force)
    # Interruptor manual: HOME/configuracion/simbolos.txt con "auto" (por defecto), "ps5" u "original".
    mode='auto'
    if force is None:
        try:mode=(ROOT/'HOME/configuracion/simbolos.txt').read_text(encoding='utf-8-sig').strip().lower() or 'auto'
        except OSError:pass
        if mode not in ('auto','ps5','original'):mode='auto'
    if force is None and mode!='auto':present=(mode=='ps5')
    elif force is None:
        env=os.environ.copy();env['TEMP']=env['TMP']=str(ROOT/'HOME/temporal')
        probe=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-WindowStyle','Hidden','-File',str(SOURCE/'Detectar-PS5.ps1')],capture_output=True,text=True,env=env,timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
        devices=json.loads(probe.stdout.strip() or '[]');devices=devices if isinstance(devices,list) else [devices]
        present=any(int(x.get('Vendor',0))==0x54c and int(x.get('Product',0)) in (0x0ce6,0x0df2) for x in devices)
    manifest=json.loads((SOURCE/'font-manifest.json').read_text(encoding='utf-8-sig'))
    raw=(ROOT.parent/'HOME-original/Citra/user/sysdata/shared_font.bin').read_bytes()
    if present:
        old=original_font();new=lz11((SOURCE/'cbf_std.bcfnt.lz').read_bytes())
        if hashlib.sha256(old).hexdigest()!=manifest['original_sha256'] or hashlib.sha256(new).hexdigest()!=manifest['patched_sha256']:raise ValueError('No coinciden las fuentes de los símbolos PS5')
        positions=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
        if len(old)!=len(new) or len(positions)!=manifest['changed_bytes'] or any(raw[128+i]!=old[i] for i in positions):raise ValueError('La fuente compartida tiene otro diseño de atlas')
        patched=bytearray(raw)
        for i in positions:patched[128+i]=new[i]
        raw=bytes(patched)
    mod=ROOT/'HOME/datos/mods/0004003000008F02/romfs'
    for name,info in manifest['home_files'].items():
        source=SOURCE/name;target=mod/name
        if present:
            if hashlib.sha256(source.read_bytes()).hexdigest()!=info['sha256']:raise ValueError('No coincide el recurso '+name)
            # All resource hashes are checked before the first write.
            pass

    for name,info in manifest['home_files'].items():
        target=mod/name
        if present:
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(SOURCE/name,target)
        elif target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==info['sha256']:target.unlink()
    if present:
        for config in (ROOT/'HOME/configuracion/zakuro/settings.toml',ROOT/'configuracion/zakuro/settings.toml'):
            text=config.read_text(encoding='utf-8-sig')
            if '[pad]' not in text:text+='\n[pad]\na="South"\nb="East"\nx="North"\ny="West"\n'
            else:
                start=text.index('[pad]');end=text.find('\n[',start+5);end=len(text) if end<0 else end
                section=text[start:end]
                for key,value in [('a','South'),('b','East'),('x','North'),('y','West')]:
                    pattern=r'(?m)^'+key+r'\s*=.*$'
                    section=re.sub(pattern,key+'="'+value+'"',section) if re.search(pattern,section) else section+'\n'+key+'="'+value+'"\n'
                text=text[:start]+section+text[end:]
            config.write_text(text,encoding='utf-8')
    (ROOT/'HOME/datos/sysdata/shared_font.bin').write_bytes(raw)
    report={'modo_prueba':force is not None,'modo_simbolos':mode,'ps5_conectado':present if (force is None and mode=='auto') else None,'simbolos_ps5':present,'sha256_fuente':hashlib.sha256(raw).hexdigest()}
    (ROOT/'HOME/registros/mando-home.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report

if __name__=='__main__':print(json.dumps(apply(),ensure_ascii=False))
