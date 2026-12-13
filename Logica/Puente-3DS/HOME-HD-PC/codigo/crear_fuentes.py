from pathlib import Path
import sys,importlib.util,json,io,base64,html,math
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
R=Path(__file__).resolve().parents[1];P=R.parent
sys.path.insert(0,str(P/'codigo'));sys.path.insert(0,r"F:\Seagate\3ds\HOME-HD\codigo\deps")
import mando_home
from cityhash import CityHash64
spec=importlib.util.spec_from_file_location('oldfont',r"F:\Seagate\3ds\HOME-HD\codigo\font-tools.py");ft=importlib.util.module_from_spec(spec);spec.loader.exec_module(ft)
spec=importlib.util.spec_from_file_location('psgeometry',r"F:\Seagate\3ds\HOME-HD\codigo\geometria-PS5.py");ps=importlib.util.module_from_spec(spec);spec.loader.exec_module(ps)
original=ft.Font(mando_home.original_font())
control=json.loads((mando_home.SOURCE/'font-manifest.json').read_text(encoding='utf-8-sig'))
SCALE=8
latin=[c for c in range(33,0x180) if c in original.map]
# Select a vector source by comparison at the native ink bounds. Final output
# is drawn from TrueType outlines, never enlarged from the native bitmap.
candidates={}
for name in ['arial.ttf','segoeui.ttf','tahoma.ttf']:
 path=Path(r'C:\Windows\Fonts')/name;font=ImageFont.truetype(str(path),160);errors=[]
 for c in latin:
  ref=original.read(c);box=ref.getbbox()
  if not box:continue
  ch=chr(c);bb=font.getbbox(ch);im=Image.new('L',(max(1,bb[2]-bb[0]),max(1,bb[3]-bb[1])));ImageDraw.Draw(im).text((-bb[0],-bb[1]),ch,font=font,fill=255)
  im=im.resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.BOX)
  errors.append(float(np.abs(np.asarray(im,dtype=float)-np.asarray(ref.crop(box),dtype=float)).mean()))
 candidates[name]=sum(errors)/len(errors)
chosen=min(candidates,key=candidates.get);font=TTFont(str(Path(r'C:\Windows\Fonts')/chosen));glyphset=font.getGlyphSet();cmap=font.getBestCmap()
print('Fuente vectorial candidata:',chosen,candidates,flush=True)
rows=[];mapping={};variants=[('original',original),('PS5',ft.Font(mando_home.lz11((mando_home.SOURCE/'cbf_std.bcfnt.lz').read_bytes()))),('HUD',ft.Font((R/'pruebas/Hud_JP.bcfnt').read_bytes()))]
for variant,f in variants:
 changed={}
 for c in latin:
  if c not in cmap or c not in f.map:continue
  sheet,x,y=f.locate(c);box=f.read(c).getbbox()
  if variant=='HUD':
   ink=f.read(c)
   for yy in range(f.ch):
    for xx in range(f.cw):
     at,shift=f.pixeloffset(sheet,x+xx,y+yy);value=f.b[at];ink.putpixel((xx,yy),round((value&15)*17*((value>>4)/15)))
   box=ink.getbbox()
  if box:changed.setdefault(sheet,[]).append((c,x,y,box))
 if variant=='PS5':
  for ch,symbol in control['modified_glyphs'].items():
   c=int(ch,16);sheet,x,y=f.locate(c);changed.setdefault(sheet,[]).append((c,x,y,None))
 for sheet,chars in changed.items():
  # Preserve all unmodified glyphs exactly, including non-Latin and control symbols.
  alpha=Image.new('L',(f.w,f.h));luma=Image.new('L',(f.w,f.h))
  for y in range(f.h):
   for x in range(f.w):
    at,shift=f.pixeloffset(sheet,x,y);alpha.putpixel((x,y),((f.b[at]>>shift)&15)*17)
    if variant=='HUD':luma.putpixel((x,y),(f.b[at]>>4)*17)
  before=Image.merge('RGB',(luma,luma,luma)).convert('RGBA');before.putalpha(alpha);buf=io.BytesIO();before.save(buf,format='PNG')
  ident=f'fuente-{variant}-{sheet:04d}';source=R/'comparaciones'/(ident+'-original.png');before.save(source)
  mask=f'<mask id="keep"><rect width="{f.w}" height="{f.h}" fill="white"/>'+''.join(f'<rect x="{x}" y="{y}" width="{f.cw}" height="{f.ch}" fill="black"/>' for c,x,y,b in chars)+'</mask>'
  body=f'<defs>{mask}</defs><image width="{f.w}" height="{f.h}" image-rendering="pixelated" mask="url(#keep)" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
  for c,x,y,box in chars:
   if box:
    glyph=glyphset[cmap[c]];bounds=BoundsPen(glyphset);glyph.draw(bounds)
    if not bounds.bounds:continue
    x0,y0,x1,y1=bounds.bounds;bx,by,br,bb=box;sx=(br-bx)/(x1-x0);sy=(bb-by)/(y1-y0)
    pen=SVGPathPen(glyphset);glyph.draw(pen)
    outline='stroke="black" stroke-width="'+str(1.2/max(sx,sy))+'" stroke-linejoin="round" paint-order="stroke fill"' if variant=='HUD' else ''
    body+=f'<path fill="{"white" if variant=="HUD" else "black"}" {outline} transform="translate({x+bx-sx*x0:.6f} {y+by+sy*y1:.6f}) scale({sx:.8f} {-sy:.8f})" d="{pen.getCommands()}"/>'
   else:
    symbol=control['modified_glyphs'][hex(c)];g=ps.svg(symbol);g=g[g.index('<g '):g.rindex('</svg>')].replace('#343b45','black')
    body+=f'<g transform="translate({x} {y})">{g}</g>'
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{f.w*SCALE}" height="{f.h*SCALE}" viewBox="0 0 {f.w} {f.h}">{body}</svg>'
  (R/'vectores'/(ident+'.svg')).write_text(svg,encoding='utf-8')
  raw=bytes(f.b[f.data+sheet*f.ss:f.data+(sheet+1)*f.ss]);hash=f'{CityHash64(raw):016X}';mapping[hash]=ident+'.png'
  rows.append({'id':ident,'kind':'font','variant':variant,'sheet':sheet,'hash':hash,'size':[f.w*SCALE,f.h*SCALE],'original':str(source),'codes':[c for c,x,y,b in chars]})
(R/'registros/fuentes.json').write_text(json.dumps({'vector_source':chosen,'scores':candidates,'scale':SCALE,'resources':rows,'textures':mapping,'note':'Vector approximation fitted to original ink bounds; original CWDH advances and glyph atlas coordinates are unchanged. Unchanged glyphs are preserved, not advertised as HD.'},indent=2),encoding='utf-8')
print('Hojas con letras y símbolos nuevas:',len(rows),flush=True)
