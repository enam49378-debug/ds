"""Trace local multicolour 2D ROMFS drawings as editable colour regions.
Palette quantization is only used to identify drawing regions; these are new SVG
paths. No raster scaler, sharpening shader, or external artwork is used.
"""
from pathlib import Path
import json,sys,struct,hashlib,collections
import numpy as np,cv2
from PIL import Image
R=Path(__file__).parents[1];E=R/'etapa2';sys.path.insert(0,str(R/'codigo'));sys.path.insert(0,str(R/'codigo/deps'))
from cityhash import CityHash64
from home_archive import darc,lz11
from contornos import fitted_path
H=Path(r'F:\Seagate\3ds\Logica\HOME-original');app=(H/'Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app').read_bytes();entries={x['path'].lstrip('/'):x for x in json.loads((R/'romfs-inventario.json').read_text())};archive_cache={}
rows=[];seen=set()
def legacy(rec):
 key=(rec['archive'],rec['variant'])
 if key not in archive_cache:
  if rec['variant']=='PS5':b=lz11((H/'Control-PS5'/rec['archive']).read_bytes())
  else:
   q=entries[rec['archive']];b=lz11(app[q['offset']:q['offset']+q['size']])
  archive_cache[key]={Path(n).name:b[o:o+l] for n,o,l in darc(b) if n.endswith('.bclim')}
 data=archive_cache[key][rec['name']];w,h=rec['size'];bits={5:16,8:16}[rec['format']];buf=bytearray()
 for y in range(h-1,-1,-1):
  for x in range(w):
   m=((x>>3)+(y>>3)*(w>>3))*64
   for k in range(3):m|=((x>>k)&1)<<(2*k);m|=((y>>k)&1)<<(2*k+1)
   buf.extend(data[m*2:m*2+2])
 return f'{CityHash64(bytes(buf)):016X}'
for rec in json.loads((R/'recursos.json').read_text()):
 if rec['format'] not in (5,8) or rec['sha256'] in seen:continue
 seen.add(rec['sha256']);im=Image.open(rec['png']).convert('RGBA');a=np.asarray(im);flat=a.reshape(-1,4);unique=np.unique(flat,axis=0)
 if len(unique)>256:
  pal=im.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE);q=np.asarray(pal.convert('RGBA'))
 else:q=a
 colors,counts=np.unique(q.reshape(-1,4),axis=0,return_counts=True);order=np.argsort(-counts);body=[]
 for k in order:
  c=colors[k];alpha=float(c[3])/255
  if alpha==0:continue
  mask=np.all(q==c,axis=2);parts=[]
  num,labels,stats,centres=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
  for j in range(1,num):
   x,y,w,h,area=map(int,stats[j])
   if area==w*h:
    parts.append(f'M{x},{y}h{w}v{h}h{-w}Z');mask[labels==j]=False
   elif area<4:
    for yy,xx in np.argwhere(labels==j):parts.append(f'M{xx},{yy}h1v1h-1Z')
    mask[labels==j]=False
  parts.append(fitted_path(mask.astype(float),.5,.12));path=' '.join(parts)
  color='rgb('+','.join(str(int(v)) for v in c[:3])+')'
  body.append(f'<path fill="{color}" fill-opacity="{alpha:.6f}" stroke="{color}" stroke-opacity="{alpha:.6f}" stroke-width="0.28" stroke-linejoin="round" fill-rule="evenodd" d="{path}"/>')
 fingerprint=hashlib.sha256(struct.pack('<HH',*im.size)+im.tobytes()).hexdigest()[:16];id='Color-'+rec['name'].removesuffix('.bclim')+'-'+fingerprint
 (E/'vectores'/(id+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{im.width*4}" height="{im.height*4}" viewBox="0 0 {im.width} {im.height}">'+''.join(body)+'</svg>',encoding='utf-8');dest=E/'originales'/(id+'.png');im.save(dest)
 row=dict(id=id,kind='ui',colour_artwork=True,size=list(im.size),scale=4,active_hash=legacy(rec),original_png=str(dest),sources=[dict(archive=rec['archive'],name=rec['name'],variant=rec['variant'])],method='Native colour regions reconstructed as SVG contours',origin='etapa2');rows.append(row);print('Color',rec['name'],len(colors),flush=True)
(E/'recursos-color.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');print('Colour candidates',len(rows))
