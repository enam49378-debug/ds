from pathlib import Path
import json,numpy as np,hashlib,collections,importlib.util,struct
from PIL import Image,ImageDraw
r=Path(__file__).parents[1];e=r/'etapa2';meta=json.loads((e/'recursos.json').read_text());out=[]
for x in meta['resources']:
 a=Image.open(x['original_png']).convert('RGBA');b=Image.open(e/'paquete'/(x['id']+'.png')).convert('RGBA');assert b.size==(a.width*4,a.height*4)
 down=b.resize(a.size,Image.Resampling.BOX);aa=np.asarray(a,dtype=float)/255;bb=np.asarray(down,dtype=float)/255
 alpha_mae=float(np.abs(aa[:,:,3]-bb[:,:,3]).mean()*255);ink_error=float(abs(aa[:,:,3].sum()-bb[:,:,3].sum())/max(aa[:,:,3].sum(),1))
 union=(aa[:,:,3]>=.5)|(bb[:,:,3]>=.5);intersection=(aa[:,:,3]>=.5)&(bb[:,:,3]>=.5);iou=float(intersection.sum()/max(union.sum(),1))
 aa[:,:,:3]*=aa[:,:,3:4];bb[:,:,:3]*=bb[:,:,3:4];error=float(np.abs(aa-bb).mean()*255)
 out.append(dict(id=x['id'],kind=x['kind'],error=round(error,4),alpha_mae=round(alpha_mae,4),ink_error=round(ink_error,5),alpha_iou=round(iou,5),authored=x.get('authored_vector') or x.get('authored_ps5_glyphs',0)>0))
(e/'metricas.json').write_text(json.dumps(out,indent=2))
print('Total',len(out),'kind',collections.Counter(x['kind'] for x in out));print('Worst',sorted(out,key=lambda x:x['error'],reverse=True)[:12]);print('Fonts',sorted([x for x in out if x['kind']=='font'],key=lambda x:x['error'],reverse=True)[:6])
# Compare original and reconstructed words with identical native glyph metrics.
spec=importlib.util.spec_from_file_location('ft',r/'codigo/font-tools.py');ft=importlib.util.module_from_spec(spec);spec.loader.exec_module(ft)
f=ft.Font((r/'referencias/cbf_std-original.bcfnt').read_bytes());b=bytes(f.b);o=b.find(b'CWDH');widths={}
while o>=0:
 start,end,nxt=struct.unpack_from('<HHI',b,o+8)
 for g in range(start,end+1):widths[g]=struct.unpack_from('<bBB',b,o+16+(g-start)*3)
 if not nxt:break
 o=nxt-8
source={x['sources'][0]['sheet']:x for x in meta['resources'] if x['kind']=='font' and x['sources'][0]['font']=='Consola-original'}
words=['Abrir','Lista de amigos','Configuración del menú HOME','Español: áéíóúüñ ¿¡!']
canvas=Image.new('RGB',(2700,510),'#f8f4ed');d=ImageDraw.Draw(canvas);d.text((20,10),'Fuente original / contornos reconstruidos (mismas medidas)',fill='#222222')
for row,word in enumerate(words):
 for col in range(2):
  xx=20+col*1350
  for c in word:
   ss,x,y=f.locate(ord(c));rec=source.get(ss)
   if rec is None:xx+=40;continue
   g=Image.open(rec['original_png'] if col==0 else e/'paquete'/(rec['id']+'.png')).convert('RGBA');scale=1 if col==0 else 4;crop=g.crop((x*scale,y*scale,(x+f.cw)*scale,(y+f.ch)*scale))
   if col==0:crop=crop.resize((f.cw*4,f.ch*4),Image.Resampling.NEAREST)
   left,gw,adv=widths[f.map[ord(c)]];canvas.paste((40,40,40),(xx+left*4,35+row*115),crop.getchannel('A'));xx+=adv*4
canvas.save(e/'Fuentes-comparacion.png')
# Representative UI replacements, original and new in the same scale.
choose=['LncApltPictFrd_00','LncApltPictWeb_00','LncPetitBtn_20','LncIconRing_10','LncArwBtnCol_10','LncPltBtn_10','LncApltBelt_01','CameraBase_06']
sel=[next((x for x in meta['resources'] if x['id'].startswith(n+'-')),None) for n in choose];sel=[x for x in sel if x]
canvas=Image.new('RGB',(1200,len(sel)*155),(190,200,207));d=ImageDraw.Draw(canvas)
for j,x in enumerate(sel):
 a=Image.open(x['original_png']).convert('RGBA');b=Image.open(e/'paquete'/(x['id']+'.png')).convert('RGBA');a=a.resize(b.size,Image.Resampling.NEAREST);a.thumbnail((350,130),Image.Resampling.NEAREST);b.thumbnail((350,130),Image.Resampling.LANCZOS)
 for k,im in enumerate([a,b]):canvas.paste(im,(270+k*400,8+j*155),im.getchannel('A'))
 d.text((10,15+j*155),x['id'].split('-')[0],fill='black')
canvas.save(e/'UI-comparacion.png')
