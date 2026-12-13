from pathlib import Path
import json
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parents[1];S=8
ui=json.loads((R/'registros/iconos.json').read_text());native=list((R/'pruebas/texturas-originales').glob('*.png'))
result=[];mapping={}
for row in ui['resources']:
 old=Image.open(row['source']).convert('RGBA');a=np.asarray(old,dtype=float);h,w=a.shape[:2]
 if a[:,:,3].max()==0:continue
 aa=a.copy();aa[:,:,:3]*=aa[:,:,3:4]/255
 for p in native:
  im=Image.open(p).convert('RGBA')
  if im.width<w or im.height<h or im.width>w*4 or im.height>h*4:continue
  b=np.asarray(im.crop((0,0,w,h)),dtype=float);bb=b.copy();bb[:,:,:3]*=bb[:,:,3:4]/255
  error=float(np.abs(aa-bb).mean())
  if error>1.5:continue
  key=p.stem.split('_')[2];name='alias-'+row['id']+'-'+key+'.png'
  base=im.resize((im.width*S,im.height*S),Image.Resampling.NEAREST)
  replacement=Image.open(R/'recursos'/(row['id']+'.png')).convert('RGBA')
  assert replacement.size==(w*S,h*S)
  base.paste(replacement,(0,0));base.save(R/'recursos'/name)
  mapping[key]=name;result.append({'id':name,'source':row['id'],'hash':key,'native':str(p),'size':list(base.size),'native_error':error,'note':'Only the authored source rectangle is replaced; unrelated native texture padding is preserved exactly.'})
(R/'registros/aliases.json').write_text(json.dumps({'resources':result,'textures':mapping},indent=2),encoding='utf-8');print('Aliases de las texturas reales:',len(result),flush=True)
