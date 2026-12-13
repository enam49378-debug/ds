from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS\HOME-HD-PC\raster\originales-v5-fiel')
f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
out=Image.new('RGB',(1000,650),'#ededed');d=ImageDraw.Draw(out)
d.text((70,15),'Tu captura original',font=f,fill='black');d.text((540,15),'Recreacion PNG (vista previa)',font=f,fill='black')
refs=[('moneda','c8055745-7433-4b3f-bc8b-d0b57372057c',(18,26,77,82)),('pisadas','73405118-49df-4e62-9ba5-a8166bdd3978',(25,22,77,72)),('flecha','70ee0aa0-ff6f-47e1-bb88-73484900c790',None)]
for i,(n,ref,box) in enumerate(refs):
 y=55+i*190
 im=Image.open('C:/Users/jesul/AppData/Local/Temp/codex-clipboard-'+ref+'.png').convert('RGB')
 if box:im=im.crop(box)
 scale=min(200/im.width,155/im.height);im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.NEAREST)
 out.paste(im,(145+(200-im.width)//2,y))
 new=Image.open(R/(n+'.png')).convert('RGB');a=np.array(new)
 if n=='moneda':mask=(a[:,:,0]>150)&(a[:,:,1]>110)&(a[:,:,2]<a[:,:,1]*.88)
 elif n=='pisadas':mask=((a[:,:,0]<110)&(a[:,:,1]<110))|((a[:,:,0]>190)&(a[:,:,1]>180)&(a[:,:,2]>180))
 else:mask=a[:,:,0]>100
 yy,xx=np.where(mask);new=new.crop((int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)));new.thumbnail((190,155),Image.Resampling.LANCZOS)
 out.paste(new,(585+(190-new.width)//2,y))
 d.text((30,y+150),{'moneda':'Moneda','pisadas':'Pisadas','flecha':'Flecha y circulo'}[n],font=f,fill='black')
 if n=='flecha':
  disc=Image.open(R/'circulo.png').crop((132,130,1122,1120)).resize((155,155),Image.Resampling.LANCZOS);out.paste(disc,(800,y))
out.save(R/'comparacion.png')
(R/'LEEME.txt').write_text('Candidatos raster v5 basados directamente en las capturas del usuario. No instalados. La version v4 fue rechazada por exceso de relieve y brillo. No usar empaquetar_hud_v4.cjs para instalar estos archivos: moneda y pisadas llevan fondo coral y necesitan extraccion de canales y regiones propia. Conservar todos los mapas actuales del HOME y los juegos intactos. Revisar esta comparacion antes de integrar.\n',encoding='utf-8')

