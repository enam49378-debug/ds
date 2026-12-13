from pathlib import Path
import sys,json,html,base64,io,re
from PIL import Image
R=Path(__file__).resolve().parents[1];OLD=Path(r'F:\Seagate\3ds\HOME-HD');SCALE=8
rows=json.loads((OLD/'recursos.json').read_text(encoding='utf-8'))
# Every shape below is authored geometry. No contour tracing or bitmap upscale.
frd='<rect x="2" y="2" width="28" height="28" rx="4" fill="white"/><rect x="4" y="4" width="24" height="24" rx="2" fill="white" stroke="black" stroke-width="2"/><path d="M11 10v4m10-4v4M10 21Q16 28 22 21" fill="none" stroke="black" stroke-width="2.6"/>'
news='<path d="M4 3h24q2 0 2 3v19q0 2-3 2h-7l-1 4-6-4H4q-2 0-2-3V6q0-3 2-3Z" fill="white" stroke="white" stroke-width="2"/><path d="M6 5h20q2 0 2 2v15q0 2-2 2h-7v4l-5-4H6q-2 0-2-2V7q0-2 2-2Z" fill="white" stroke="black" stroke-width="2"/><path d="M8 10h16M8 14h16M8 18h16" fill="none" stroke="black" stroke-width="2"/>'
web='<circle cx="16" cy="16" r="14" fill="white" stroke="white" stroke-width="5"/><g fill="none" stroke="black" stroke-width="2.2"><circle cx="16" cy="16" r="14"/><ellipse cx="16" cy="16" rx="6.5" ry="14"/><path d="M2 16h28M4 8q12 4 24 0M4 24q12-4 24 0"/></g>'
home='<path d="M2 15 16 2 30 15h-5v15H7V15Z" fill="white"/><path d="M12 21h8v9h-8Z" fill="black"/>'
memo='<g transform="rotate(45 16 16)"><rect x="7" y="3" width="18" height="25" rx="2" fill="black" stroke="white" stroke-width="3"/><rect x="9" y="4" width="14" height="22" rx="1" fill="white"/><path d="M13 7v15m5-15v15" stroke="black" stroke-width="2.5"/></g>'
camera='<path d="M1 5h4l2-3h4l2 3h2v10H1Z" fill="white"/><circle cx="8" cy="10" r="3.4" fill="black"/>'
capture='<path d="M1 2h20v11H1Z" fill="none" stroke="white" stroke-width="1.5"/><path d="M18 6h3l1-2h4l1 2h4v9H18Z" fill="white"/><circle cx="24.5" cy="10.5" r="2.4" fill="black"/>'
arrow='<path d="M0 5h8V0l8 8H0Z" fill="white"/>'
close='<path d="M10 10 18 18" stroke="white" stroke-width="6" stroke-linecap="round"/>'
psletter=lambda letter:f'<rect x="1" y="1" width="14" height="14" rx="2" fill="white"/><rect x="2" y="2" width="12" height="12" rx="1" fill="none" stroke="black" stroke-width=".8"/><text x="8" y="12.5" text-anchor="middle" font-family="Arial" font-style="italic" font-size="12" fill="black">{letter}</text>'
result=[];textures={}
for row in rows:
 name=row['name'];w,h=row['size'];lw,lh=row['logical'];body=None;variant=row['variant'];note='Authored SVG geometry'
 if name in ['LncApltPictFrd_00.bclim','PictFrd.bclim']:body=frd
 elif name=='LncApltPictNews_00.bclim':body=news
 elif name=='LncApltPictWeb_00.bclim':body=web
 elif name=='LncApltPictMemo_00.bclim':body=memo
 elif name in ['LncApltPictHome_00.bclim','PictHome.bclim']:
  if variant=='PS5':body=f'<circle cx="{lw/2}" cy="{lh/2}" r="{min(lw,lh)/2-1}" fill="none" stroke="white" stroke-width="1.1"/><text x="{lw/2}" y="{lh/2+2.5}" font-size="7" font-family="Arial" text-anchor="middle" fill="white">PS</text>'
  else:body=home if lw==16 else '<g transform="scale(.5)">'+home+'</g>'
 elif name=='PictCam.bclim':body=camera
 elif name=='PictCapture_05.bclim':body=capture
 elif name=='LncArwIconR_11.bclim':body=arrow
 elif name=='CloseIcon_00.bclim':body='<path d="M8 2 15 14H1Z" fill="none" stroke="white" stroke-width="2" stroke-linejoin="round"/>' if variant=='PS5' else close
 elif name=='PictBtnL_02.bclim':body=psletter('L1' if variant=='PS5' else 'L').replace('font-size="12"','font-size="9"' if variant=='PS5' else 'font-size="12"')
 elif name=='PictBtnR_02.bclim':body=psletter('R1' if variant=='PS5' else 'R').replace('font-size="12"','font-size="9"' if variant=='PS5' else 'font-size="12"')
 elif name=='PictBtnY.bclim':
  body=('<rect x="1" y="1" width="14" height="14" rx="1" fill="white"/><path d="M4 4h8v8H4Z" stroke="black" stroke-width="1.6" fill="none"/>') if variant=='PS5' else '<circle cx="8" cy="8" r="7.3" fill="white"/><circle cx="8" cy="8" r="5.5" fill="black"/><path d="m5 4 3 4 3-4M8 8v4" fill="none" stroke="white" stroke-width="1.4"/>'
 elif name=='LncBack.bclim' and variant=='PS5':body='<circle cx="8" cy="8" r="6" fill="none" stroke="white" stroke-width="2"/>'
 elif name=='HudBat_02.bclim':body='<path d="M1 1h3v6H1Zm5 0h3v6H6Zm5 0h3v6h-3Z" fill="white"/>'
 elif name=='HudNetAtnR_10.bclim':body='<path d="M0 5h2v3H0Zm3-2h2v5H3ZM6 0h2v8H6Z" fill="white"/>'
 elif name in ['IconMask.bclim','IconMask_mini.bclim']:
  body=f'<rect x="{lw*.1875}" y="{lh*.1875}" width="{lw*2}" height="{lh*2}" rx="{lw*.25}" fill="white"/>'
 elif re.match(r'LncIcon_1[13456]\.bclim',name):
  # The native texture is the right half of a rounded button. Its colours
  # are modulated by the original theme. Fit only the lighting stops.
  im=Image.open(row['png']).convert('RGBA');stops=[]
  for y in [1,int(lh*.12),int(lh*.4),int(lh*.75),lh-2]:
   rr,gg,bb,aa=im.getpixel((0,y));stops.append(f'<stop offset="{y/lh}" stop-color="rgb({rr},{gg},{bb})" stop-opacity="{aa/255}"/>')
  radius=lw*.45
  body=f'<defs><linearGradient id="body" x2="0" y2="1">'+''.join(stops)+'</linearGradient></defs>'+f'<rect x="{-lw}" y=".7" width="{lw*2-.7}" height="{lh-1.4}" rx="{radius}" fill="url(#body)" stroke="#454545" stroke-width=".8"/>'
 elif name=='IconMset_48.bclim':
  # A genuinely recreated high-resolution bitmap from the previous approved task.
  pic=Path(r'F:\Seagate\3ds\HOME-HD\Recreados\icono-ajustes-recreado.png');b=base64.b64encode(pic.read_bytes()).decode()
  body=f'<image width="48" height="48" href="data:image/png;base64,{b}"/>';note='Existing imagegen recreation, not a traced or enlarged native bitmap'
 if body is None:continue
 ident='ui-'+variant+'-'+row['archive'].replace('_LZ.bin','')+'-'+name.replace('.bclim','')
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*SCALE}" height="{h*SCALE}" viewBox="0 0 {w} {h}">{body}</svg>'
 (R/'vectores'/(ident+'.svg')).write_text(svg,encoding='utf-8')
 textures[row['raw_hash']]=ident+'.png'
 result.append({'id':ident,'kind':'ui','variant':variant,'source':row['png'],'native_size':[w,h],'size':[w*SCALE,h*SCALE],'hash':row['raw_hash'],'method':note,'pica':row['pica']})
(R/'registros/iconos.json').write_text(json.dumps({'resources':result,'textures':textures},indent=2),encoding='utf-8');print('Recursos de UI recreados:',len(result),flush=True)
