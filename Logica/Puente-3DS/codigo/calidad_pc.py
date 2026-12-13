"""Apply the user's PC quality profile without replacing language/input/audio."""
from pathlib import Path
import json,re,tomllib
ROOT=Path(__file__).resolve().parents[1]
def apply(mode='home'):
    profile=ROOT/'HOME-HD-PC/perfil-pc.json'
    if not profile.exists():return
    values=json.loads(profile.read_text(encoding='utf-8'))[mode]
    allowed={'resolution','renderer','hardware_rasterizer','texture_packs','filter','frame_interpolation'}
    if set(values)-allowed:raise ValueError('Opción de calidad desconocida')
    if type(values.get('resolution')) is not int or not 1<=values['resolution']<=8:raise ValueError('Resolución fuera del rango 1–8')
    target=ROOT/('HOME/configuracion/zakuro/settings.toml' if mode=='home' else 'configuracion/zakuro/settings.toml')
    text=target.read_text(encoding='utf-8-sig');match=re.search(r'(?m)^\[',text);end=match.start() if match else len(text);head,tail=text[:end],text[end:]
    for key,value in values.items():
        line=key+' = '+json.dumps(value)
        pattern=r'(?m)^'+re.escape(key)+r'\s*=.*$'
        head=re.sub(pattern,lambda _:line,head) if re.search(pattern,head) else head.rstrip()+'\n'+line+'\n'
    updated=head.rstrip()+'\n\n'+tail
    tomllib.loads(updated)
    if updated!=text:
        temp=target.with_suffix('.quality.tmp');temp.write_text(updated,encoding='utf-8');temp.replace(target)
    return values
