"""Build stage 2: full CFNT atlases + original two-channel UI vector resources.
No bitmap resizing or post-processing creates the replacements. Raster images are
used only to recover boundaries/gradient values and to compare the rendered SVGs.
"""
from pathlib import Path
import sys,json,hashlib,struct,importlib.util,html,shutil,time
import numpy as np
from PIL import Image
R=Path(__file__).parents[1];sys.path.insert(0,str(R/'codigo'));sys.path.insert(0,str(R/'codigo/deps'))
from cityhash import CityHash64
from extraer import decode
from home_archive import lz11
from contornos import fitted_path,vector_path
spec=importlib.util.spec_from_file_location('ft',R/'codigo/font-tools.py');ft=importlib.util.module_from_spec(spec);spec.loader.exec_module(ft)
H=Path(r'F:\Seagate\3ds\Logica\HOME-original');O=R/'etapa2';V=O/'vectores';P=O/'paquete';N=O/'originales'
for p in (V,P,N):p.mkdir(parents=True,exist_ok=True)
rows=[];seen={};skipped=[];sample='--muestra' in sys.argv

def svg(w,h,body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{h*4}" viewBox="0 0 {w} {h}">{body}</svg>'
def add(im,body,kind,label,legacy,source,**extra):
 fingerprint=hashlib.sha256(struct.pack('<HH',*im.size)+im.tobytes()).hexdigest()[:16]
 if fingerprint in seen:
  seen[fingerprint]['sources'].append(source);return
 id=label+'-'+fingerprint;src=N/(id+'.png');im.save(src)
 (V/(id+'.svg')).write_text(svg(*im.size,body),encoding='utf-8')
 row=dict(id=id,kind=kind,size=list(im.size),scale=4,active_hash=legacy,original_png=str(src),sources=[source],**extra);rows.append(row);seen[fingerprint]=row

def field(a,key):
 """Recover SVG flat fills, explicit 1D gradients, or nested isovalue paths."""
 a=np.asarray(a,dtype=np.uint8);h,w=a.shape;values=np.unique(a)
 if len(values)==1:return f'<rect width="{w}" height="{h}" fill="rgb({values[0]},{values[0]},{values[0]})"/>'
 vertical=bool(np.all(a==a[:,:1]));horizontal=bool(np.all(a==a[:1,:]))
 if vertical or horizontal:
  v=a[:,0] if vertical else a[0]
  if np.max(np.abs(np.diff(v.astype(int))))>64:
   return ''.join(f'<rect x="{0 if vertical else i}" y="{i if vertical else 0}" width="{w if vertical else 1}" height="{1 if vertical else h}" fill="rgb({n},{n},{n})"/>' for i,n in enumerate(v))
  axis='y' if vertical else 'x';length=h if vertical else w
  stops=''.join(f'<stop offset="{(i+.5)/length:.7f}" stop-color="rgb({n},{n},{n})"/>' for i,n in enumerate(v))
  return f'<defs><linearGradient id="{key}" x1="0" y1="0" x2="{0 if vertical else w}" y2="{h if vertical else 0}" gradientUnits="userSpaceOnUse">{stops}</linearGradient></defs><rect width="{w}" height="{h}" fill="url(#{key})"/>'
 levels=values if len(values)<=33 else np.unique(np.r_[0,np.linspace(int(values.min()),int(values.max()),33).round().astype(int)])
 body=[f'<rect width="{w}" height="{h}" fill="rgb({levels[0]},{levels[0]},{levels[0]})"/>']
 for prev,v in zip(levels,levels[1:]):
  path=fitted_path(a/255,(int(prev)+int(v))/510,error=.12)
  if path:body.append(f'<path fill="rgb({v},{v},{v})" fill-rule="evenodd" d="{path}"/>')
 return ''.join(body)

# Keep authored, verified PlayStation geometry from stage 1.
old=json.loads((R/'paquete-manifiesto.json').read_text())
old_authored={x['active_hash']:x for x in old['resources'] if x['kind']=='ui' and x.get('authored_vector')}
recs=json.loads((R/'recursos.json').read_text());dedup={}
for x in recs:dedup.setdefault(x['sha256'],x)
for i,rec in enumerate(dedup.values()):
 if sample and rec['archive'] not in ('launcher_LZ.bin','common_LZ.bin','hud_LZ.bin'):continue
 im=Image.open(rec['png']).convert('RGBA');rgba=np.asarray(im)
 if rec['format'] not in (0,1,2,3,12,13):
  skipped.append(dict(name=rec['name'],archive=rec['archive'],reason='Original multicolour artwork; requires individually redrawn source'));continue
 legacy=f'{CityHash64(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()):016X}'
 cache=V/(rec['name'].removesuffix('.bclim')+'-'+hashlib.sha256(struct.pack('<HH',*im.size)+im.tobytes()).hexdigest()[:16]+'.svg')
 if cache.exists():
  source=cache.read_text();body=source[source.index('>')+1:source.rfind('</svg>')];authored=legacy in old_authored
 elif legacy in old_authored:
  x=old_authored[legacy];source=(R/'vectores'/(x['id']+'.svg')).read_text();body=source[source.index('>')+1:source.rfind('</svg>')];authored=True
 else:
  alpha=rgba[:,:,3];luma=rgba[:,:,0];mask=field(alpha,'alpha');fill=field(luma,'tone')
  body=f'<defs><mask id="opacity" maskUnits="userSpaceOnUse" x="0" y="0" width="{im.width}" height="{im.height}">{mask}</mask></defs><g mask="url(#opacity)">{fill}</g>';authored=False
 add(im,body,'ui',rec['name'].removesuffix('.bclim'),legacy,dict(archive=rec['archive'],name=rec['name'],variant=rec['variant']),authored_vector=authored,method='SVG paths and explicit gradients')
 if i%50==0:print('UI',i,flush=True)

ps5=json.loads((H/'Control-PS5/font-manifest.json').read_text());script=(R/'codigo/geometria-PS5.py').read_text();import math
ns={'math':math};exec(script[script.index('def seg('):script.index('def raster(')],ns)
fonts=[('Consola-original',(R/'referencias/cbf_std-original.bcfnt').read_bytes()),('Consola-PS5',lz11((H/'Control-PS5/cbf_std.bcfnt.lz').read_bytes())),('HUD',(R/'referencias/Hud_JP.bcfnt').read_bytes())]
for variant,b in fonts:
 f=ft.Font(b)
 ps5sheets={f.locate(int(c,16))[0] for c in ps5['modified_glyphs'] if int(c,16) in f.map} if variant=='Consola-PS5' else set()
 sheets=range(f.n) if variant!='Consola-PS5' else sorted(ps5sheets)
 if sample:sheets=sorted(set(f.locate(ord(c))[0] for c in 'AbrirLista de amigos')|ps5sheets) if variant!='HUD' else range(f.n)
 for sheet in sheets:
  raw=b[f.data+sheet*f.ss:f.data+(sheet+1)*f.ss];fmt=13 if f.fmt==11 else 2 if f.fmt==9 else None
  if fmt is None:raise ValueError(('font format',f.fmt))
  im,info=decode(raw+bytes(28)+struct.pack('<HHII',f.w,f.h,fmt,len(raw)))
  fingerprint=hashlib.sha256(struct.pack('<HH',*im.size)+im.tobytes()).hexdigest()[:16]
  if fingerprint in seen:continue
  a=np.asarray(im.getchannel('A')).copy();overlays=[]
  if variant=='Consola-PS5':
   for code,symbol in ps5['modified_glyphs'].items():
    code=int(code,16)
    if code not in f.map:continue
    ss,x,y=f.locate(code)
    if ss!=sheet:continue
    a[y:y+f.ch,x:x+f.cw]=0;s=ns['svg'](symbol);s=s[s.index('>')+1:s.rfind('</svg>')].replace('#343b45','#000000')
    overlays.append(f'<svg x="{x}" y="{y}" width="{f.cw}" height="{f.ch}" viewBox="0 0 24 30" preserveAspectRatio="none">{s}</svg>')
  if variant=='HUD':
   mask=field(a,'alpha');fill=field(np.asarray(im)[:,:,0],'tone');body=f'<defs><mask id="opacity" maskUnits="userSpaceOnUse" x="0" y="0" width="{im.width}" height="{im.height}">{mask}</mask></defs><g mask="url(#opacity)">{fill}</g>'
  else:body='<path fill="black" fill-rule="evenodd" d="'+fitted_path(a/255,.5,.20)+'"/>'+''.join(overlays)
  legacy=f'{CityHash64(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()):016X}'
  codes=sorted(c for c in f.map if f.locate(c)[0]==sheet)
  add(im,body,'font',f'Fuente-{variant}-{sheet:04d}',legacy,dict(font=variant,sheet=sheet,characters=codes),method='Original coverage contours fitted to cubic Beziers',unchanged_metrics=True,authored_ps5_glyphs=len(overlays))
  if sheet%100==0:print('font',variant,sheet,'/',f.n,flush=True)
(O/'recursos.json').write_text(json.dumps(dict(resources=rows,omitted=skipped),indent=2,ensure_ascii=False),encoding='utf-8')
print('Built',len(rows),'SVGs; omitted',len(skipped),flush=True)
