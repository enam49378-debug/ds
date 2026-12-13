"""Editable SVG reconstruction of monochrome UI assets, with authored PS5 paths.
No raster upscale/filter is used to create the replacement textures.
"""
from pathlib import Path
import sys,json,struct,hashlib,math,importlib.util,collections,re,html
sys.dont_write_bytecode=True
ROOT=Path(__file__).parents[1];sys.path.insert(0,str(Path(__file__).parent/'deps'))
from PIL import Image
import numpy as np
import cv2
from cityhash import CityHash64
from home_archive import lz11
from extraer import decode
spec=importlib.util.spec_from_file_location('font_tools',Path(__file__).with_name('font-tools.py'));ft=importlib.util.module_from_spec(spec);spec.loader.exec_module(ft)
HOME=Path(r'F:\Seagate\3ds\Logica\HOME-original');SCALE=4

def contour_paths(mask,epsilon=.35):
    from potrace import Bitmap,POTRACE_TURNPOLICY_MINORITY
    if not np.any(mask):return ''
    mask=mask.copy();rectangles=[]
    # Preserve exactly straight rectangular details, including thin stems and
    # the small HUD bars/corners; smoothing those would alter their design.
    count,labels,stats,centres=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    for i in range(1,count):
        x,y,w,h,area=map(int,stats[i])
        if area==w*h:
            rectangles.append(f'M{x},{y}h{w}v{h}h{-w}Z');mask[labels==i]=False
    if max(mask.shape)<=8:
        for y,row in enumerate(mask):
            x=0
            while x<len(row):
                if not row[x]:x+=1;continue
                end=x+1
                while end<len(row) and row[end]:end+=1
                rectangles.append(f'M{x},{y}h{end-x}v1h{-end+x}Z');x=end
        mask[:]=False
    curves=Bitmap(np.logical_not(mask)).trace(turdsize=0,turnpolicy=POTRACE_TURNPOLICY_MINORITY,alphamax=.85,opticurve=True,opttolerance=.12)
    def f(p):return f'{float(p.x):.4f},{float(p.y):.4f}'
    paths=rectangles
    for curve in curves:
        if curve.start_point is None:continue
        d=['M'+f(curve.start_point)]
        for segment in curve:
            if segment.is_corner:d.append('L'+f(segment.c)+' L'+f(segment.end_point))
            else:d.append('C'+f(segment.c1)+' '+f(segment.c2)+' '+f(segment.end_point))
        paths.append(' '.join(d)+' Z')
    return ' '.join(paths)

def svg_image(im,skip_rects=()):
    a=np.asarray(im);alpha=a[:,:,3]>=128;luma=a[:,:,0]
    body=[]
    for threshold,color in [(0,0),(85,128),(200,255)]:
        mask=alpha & (luma>=threshold);path=contour_paths(mask)
        if path:body.append(f'<path fill="rgb({color},{color},{color})" fill-rule="evenodd" d="{path}"/>')
    return ''.join(body)

def svg_alpha(im):
    a=np.asarray(im.getchannel('A'));maximum=int(a.max())
    if not maximum:return ''
    path=contour_paths(a>=max(1,maximum/2))
    return f'<path fill="black" fill-opacity="{maximum/255:.6f}" fill-rule="evenodd" d="{path}"/>' if path else ''

def exact_alpha_pixels(im):
    # Untargeted glyphs in a shared sheet retain their exact existing pixels.
    a=np.asarray(im.getchannel('A'));paths={}
    for y,row in enumerate(a):
        x=0
        while x<len(row):
            value=int(row[x]);end=x+1
            while end<len(row) and row[end]==value:end+=1
            if value:paths.setdefault(value,[]).append(f'M{x},{y}h{end-x}v1h{-end+x}Z')
            x=end
    return ''.join(f'<path fill="black" fill-opacity="{v/255:.6f}" d="{" ".join(parts)}"/>' for v,parts in paths.items())

def root_svg(w,h,body,label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*SCALE}" height="{h*SCALE}" viewBox="0 0 {w} {h}"><title>{html.escape(label)}</title>{body}</svg>'

# Reuse the exact authored vector paths already used for the PS5 symbols.
script=(ROOT/'codigo/geometria-PS5.py').read_text(encoding='utf-8')
ns={'math':math};start=script.index('def seg(');end=script.index('def raster(');exec(script[start:end],ns)
ps5_assets={'PictHome.bclim':'PS','LncApltPictHome_00.bclim':'PS','LncBack.bclim':'circulo','IconBack.bclim':'circulo','Back.bclim':'circulo','IconClose.bclim':'triangulo','CloseIcon_00.bclim':'triangulo','PictBtnL_02.bclim':'L1','PictBtnR_02.bclim':'R1','PictBtnY.bclim':'cuadrado','PictBtnL.bclim':'L1','PictBtnR.bclim':'R1'}
records=json.loads((ROOT/'recursos.json').read_text());out=ROOT/'vectores';out.mkdir(exist_ok=True);targets=[];seen={}
# Small monochrome controls and applet icons. Photographic/artwork textures,
# gradients, game icons and banners are deliberately outside this reconstruction.
need=('Pict','IconBack','CloseIcon','IconClose','Arrow','ArwIcon','Icon_Delete','Icon_Move','Icon_Setting','IconZoom','IconFolder','IconMyMenu','IconSetting','Icon_Zoom','HudNetAtnR_10','HudBat_02','CameraPlus','IconMask','LncApltPict')
for rec in records:
    if rec['format'] not in (1,2,13) or not any(s in rec['name'] for s in need):continue
    if any(s in rec['name'] for s in ('Lgt','Shdw','Shadow','Mask_')) and rec['name']!='IconMask.bclim':continue
    im=Image.open(rec['png']).convert('RGBA');finger=hashlib.sha256(im.tobytes()).hexdigest()[:16]
    if finger in seen:
        seen[finger]['hashes']=sorted(set(seen[finger]['hashes'])|set(rec['hashes']));seen[finger]['sources'].append({k:rec[k] for k in ('variant','archive','name')});continue
    label=rec['name'].removesuffix('.bclim');filename=label+'-'+finger
    authored=False
    if rec['variant']=='PS5' and rec['name'] in ps5_assets:
        symbol=ps5_assets[rec['name']];source=ns['svg'](symbol)
        tone=max(im.getdata(),key=lambda px:px[3])[:3]
        color='#'+''.join(f'{v:02x}' for v in tone)
        inner=source[source.index('>')+1:source.rfind('</svg>')].replace('#343b45',color)
        w,h=rec['logical']
        if rec['name'].startswith('PictBtn'):
            scale=min(w/24,h/30);transform=f'translate({w/2-scale*12} {h/2-scale*15}) scale({scale})'
        else:transform=f'scale({w/24} {h/24}) translate(0 -3)'
        body=f'<defs><clipPath id="bounds"><rect width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#bounds)"><g transform="{transform}">{inner}</g></g>'
        authored=True
    else:body=svg_alpha(im) if rec['format'] in (1,13) else svg_image(im)
    if rec['name']=='PictCapture_05.bclim':
        body=(ROOT/'codigo/PictCapture_05-cuerpo.svgfrag').read_text(encoding='utf-8');authored=True
    (out/(filename+'.svg')).write_text(root_svg(*im.size,body,label),encoding='utf-8')
    item=dict(id=filename,authored_vector=authored,kind='ui',size=list(im.size),scale=SCALE,hashes=rec['hashes'],sources=[{k:rec[k] for k in ('variant','archive','name')}],original_png=rec['png'],source_sha256=rec['sha256'])
    targets.append(item);seen[finger]=item

manifest=json.loads((HOME/'Control-PS5/font-manifest.json').read_text())
original_font=(ROOT/'referencias/cbf_std-original.bcfnt').read_bytes()
assert hashlib.sha256(original_font).hexdigest()==manifest['original_sha256']
font_variants=[('PS5',lz11((HOME/'Control-PS5/cbf_std.bcfnt.lz').read_bytes()))]
# Recover the original authored PS5 geometry without executing the old build script.
script=(ROOT/'codigo/geometria-PS5.py').read_text(encoding='utf-8')
ns={'math':math};start=script.index('def seg(');end=script.index('def raster(');exec(script[start:end],ns)
for variant,b in font_variants:
    f=ft.Font(b);codes={int(k,16) for k in manifest['modified_glyphs']}
    sheets={f.locate(c)[0] for c in codes if c in f.map}
    for sheet in sorted(sheets):
        raw=b[f.data+sheet*f.ss:f.data+(sheet+1)*f.ss]
        if f.fmt!=11:raise ValueError(f.fmt)
        # Decode the actual TGLP A4 sheet; the synthesized header is only for
        # sharing the binary texture reader and does not alter console files.
        fake=raw+bytes(28)+struct.pack('<HHII',f.w,f.h,13,len(raw));im,info=decode(fake)
        finger=hashlib.sha256(im.tobytes()).hexdigest()[:16]
        if finger in seen:
            seen[finger]['hashes']=sorted(set(seen[finger]['hashes'])|set(info['hashes']));continue
        rects=[];overlays=[];handled=set()
        other=im.copy()
        for code in sorted(codes):
            if code not in f.map:continue
            ss,x,y=f.locate(code)
            if ss!=sheet or (x,y) in handled:continue
            handled.add((x,y));other.paste((0,0,0,0),(x,y,x+f.cw,y+f.ch))
            key=hex(code)
            if variant=='PS5' and key in manifest['modified_glyphs']:
                symbol=manifest['modified_glyphs'][key];rects.append((x,y,f.cw,f.ch))
                source=ns['svg'](symbol);inner=source[source.index('>')+1:source.rfind('</svg>')].replace('#343b45','#000000')
                overlays.append(f'<svg x="{x}" y="{y}" width="{f.cw}" height="{f.ch}" viewBox="0 0 24 30" preserveAspectRatio="none">{inner}</svg>')
            else:
                glyph=im.crop((x,y,x+f.cw,y+f.ch))
                overlays.append(f'<g transform="translate({x},{y})">{svg_alpha(glyph)}</g>')
        body=exact_alpha_pixels(other)+''.join(overlays)
        filename=f'Fuente-{variant}-{sheet:04d}-{finger}'
        (out/(filename+'.svg')).write_text(root_svg(f.w,f.h,body,filename),encoding='utf-8')
        png=ROOT/'originales/fuentes'/(filename+'.png');png.parent.mkdir(exist_ok=True);im.save(png)
        item=dict(id=filename,kind='font',size=[f.w,f.h],scale=SCALE,hashes=info['hashes'],sources=[dict(variant=variant,font='cbf_std',sheet=sheet)],original_png=str(png),source_sha256=hashlib.sha256(raw).hexdigest(),authored_ps5_glyphs=len(rects))
        targets.append(item);seen[finger]=item
(ROOT/'recursos-HD.json').write_text(json.dumps(targets,indent=2),encoding='utf-8')
print('SVG resources',len(targets),'UI',sum(x['kind']=='ui' for x in targets),'font sheets',sum(x['kind']=='font' for x in targets),'authored PS5 glyphs',sum(x.get('authored_ps5_glyphs',0) for x in targets))
