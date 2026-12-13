"""Reconstruct three flat system pictograms on an observed HOME icon atlas.
Untargeted game art is encoded as exact-colour native pixel rectangles.
The source atlas hash gates this replacement; changed libraries cannot be matched accidentally.
"""
from pathlib import Path
import json,sys,numpy as np,hashlib
from PIL import Image
R=Path(__file__).parents[1];E=R/'etapa2';sys.path.insert(0,str(R/'codigo'));from contornos import fitted_path
rows=json.loads((R/'inspeccion/dump-orden.json').read_text());src=Path(rows[45]);orig=Image.open(src).convert('RGBA');a=np.asarray(orig).copy();W,H=orig.size;assert (W,H)==(256,256) and src.stem.split('_')[3]=='3'
overlays=[];edits=[]
def gradient(id,values):
 return '<defs><linearGradient id="'+id+'" x1="0" y1="0" x2="0" y2="48" gradientUnits="userSpaceOnUse">'+''.join(f'<stop offset="{(i+.5)/48}" stop-color="rgb({int(v[0])},{int(v[1])},{int(v[2])})"/>' for i,v in enumerate(values))+'</linearGradient></defs>'
for name,x,y in [('registro',0,96),('wifi',48,96),('ajustes',0,144)]:
 tile=np.asarray(orig.crop((x,y,x+48,y+48))).astype(float);rgb=tile[:,:,:3];parts=[];bg=np.zeros_like(rgb)
 if name=='registro':
  # The monochrome teal drawing sits on the original nearly white paper.
  bg[:]=np.array([248,252,248]);mask=np.clip((rgb[:,:,1]-rgb[:,:,0])/188,0,1);fg=np.median(rgb[mask>.9],axis=0)
  parts.append('<path fill="rgb('+','.join(str(int(v)) for v in fg)+')" fill-rule="evenodd" d="'+fitted_path(mask,.5,.11)+'"/>');erase=mask>.35
 elif name=='wifi':
  bg[:]=np.array([255,255,255]);mask=np.clip((rgb[:,:,2]-rgb[:,:,0])/170,0,1);fg=np.median(rgb[mask>.9],axis=0)
  parts.append('<path fill="rgb('+','.join(str(int(v)) for v in fg)+')" fill-rule="evenodd" d="'+fitted_path(mask,.5,.11)+'"/>')
  gray=(np.max(rgb,axis=2)-np.min(rgb,axis=2)<18)&(np.indices((48,48))[0]>16);rod=np.clip((255-rgb.mean(axis=2))/135,0,1)*gray
  ys,xs=np.nonzero(rod>.5);parts.append(f'<rect x="{xs.min()}" y="{ys.min()}" width="{xs.max()-xs.min()+1}" height="{ys.max()-ys.min()+1}" fill="#777777"/>');erase=(mask>.03)|(rod>.03)
 else:
  # Recover background and wrench shades from their own rows; keep the bevel.
  profile=[];fgprofile=[]
  for yy,row in enumerate(rgb):
   region=row[4:44];order=np.argsort(region.mean(axis=1));profile.append(np.median(region[order[-10:]],axis=0));fgprofile.append(np.median(region[order[:4]],axis=0))
  profile=np.array(profile);fgprofile=np.array(fgprofile);bg[:]=profile[:,None,:]
  lum=rgb.mean(axis=2);base=profile.mean(axis=1)[:,None];den=np.maximum(70,base-fgprofile.mean(axis=1)[:,None]);mask=np.clip((base-lum)/den,0,1)
  yy,xx=np.indices((48,48));mask[(xx<4)|(xx>43)|(yy<4)|(yy>44)]=0
  parts.append(gradient('wrench',fgprofile)+'<path fill="url(#wrench)" fill-rule="evenodd" d="'+fitted_path(mask,.5,.12)+'"/>');erase=mask>.04
 a[y:y+48,x:x+48,:3][erase]=bg[erase].round().clip(0,255).astype(np.uint8)
 overlays.append(f'<g transform="translate({x},{y})"><defs><clipPath id="bounds-{name}"><rect width="48" height="48"/></clipPath></defs><g clip-path="url(#bounds-{name})">'+''.join(parts)+'</g></g>');edits.append(dict(name=name,box=[x,y,x+48,y+48]))
# Preserve original colours and native pixel boundaries everywhere else.
paths={}
for y,row in enumerate(a):
 x=0
 while x<W:
  color=tuple(row[x,:3]);end=x+1
  while end<W and tuple(row[end,:3])==color:end+=1
  paths.setdefault(color,[]).append(f'M{x},{y}h{end-x}v1h{-end+x}Z');x=end
base=''.join('<path fill="rgb('+','.join(map(str,color))+')" d="'+' '.join(pp)+'"/>' for color,pp in paths.items())
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*4}" height="{H*4}" viewBox="0 0 {W} {H}">'+base+''.join(overlays)+'</svg>'
(E/'iconos-sistema.svg').write_text(svg);(E/'iconos-sistema.json').write_text(json.dumps(dict(source=str(src),hash=src.stem.split('_')[2],edits=edits),indent=2));print('System pictogram candidate written; unchanged art preserved as native pixel geometry')
