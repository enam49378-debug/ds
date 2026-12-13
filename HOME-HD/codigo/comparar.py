from pathlib import Path
import json
from PIL import Image,ImageDraw
import numpy as np
r=Path(__file__).parents[1];rows=json.loads((r/'recursos-HD.json').read_text());selected=[]
for prefix in ['LncApltPictMemo','PictBtnL_02','IconBack','Fuente-Nintendo-000','Fuente-PS5-']:
 choices=[x for x in rows if x['id'].startswith(prefix)]
 if prefix=='Fuente-PS5-':choices=[x for x in choices if x.get('authored_ps5_glyphs',0)]
 selected+=choices[:2]
sheet=Image.new('RGB',(1100,len(selected)*165),(200,207,215));d=ImageDraw.Draw(sheet);stats=[]
for row in rows:
 before=Image.open(row['original_png']).convert('RGBA');after=Image.open(r/'paquete/0004003000008F02'/(row['id']+'.png')).convert('RGBA')
 assert after.size==(before.width*4,before.height*4)
 down=after.resize(before.size,Image.Resampling.BOX)
 a=np.asarray(before.getchannel('A'))>=128;b=np.asarray(down.getchannel('A'))>=128
 union=np.count_nonzero(a|b);iou=np.count_nonzero(a&b)/union if union else 1
 stats.append(dict(id=row['id'],alpha_iou=round(iou,4),rgba_mean_error=round(float(np.abs(np.asarray(before,dtype=np.int16)-np.asarray(down,dtype=np.int16)).mean()),3)))
 if row not in selected:continue
 i=selected.index(row);before=before.resize(after.size,Image.Resampling.NEAREST)
 sheet.paste(before,(0,i*165),before.getchannel('A'));sheet.paste(after,(550,i*165),after.getchannel('A'));d.text((0,i*165+140),'Original: '+row['id'][:52],fill='black');d.text((550,i*165+140),'Recurso nuevo desde SVG',fill='black')
sheet.save(r/'inspeccion/antes-despues.png')
(r/'validacion/geometria.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
print('Worst shape match',sorted(stats,key=lambda x:x['alpha_iou'])[:6]);print('Mean alpha IoU',sum(x['alpha_iou'] for x in stats)/len(stats))
