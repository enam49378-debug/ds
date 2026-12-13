from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];source=(R/'codigo/crear_iconos.py').read_text()
# Reuse only our authored drawings; identify the actual CGFX textures separately.
namespace={'__file__':str(R/'codigo/crear_iconos.py')};exec(source[:source.index('result=[];')],namespace)
info=json.loads((R/'registros/atlas-inspeccion.json').read_text());resources=[];textures={}
for idx,name in [(50,'frd'),(51,'news'),(55,'web'),(68,'memo')]:
 p=Path(info[idx]['path']);w,h=info[idx]['size'];x,y=(4,4) if name=='memo' else (16,4)
 body=f'<g transform="translate({x} {y})">'+namespace[name]+'</g>'
 ident='barra-nativa-'+name
 (R/'vectores'/(ident+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*8}" height="{h*8}" viewBox="0 0 {w} {h}">{body}</svg>')
 key=p.stem.split('_')[2];textures[key]=ident+'.png';resources.append({'id':ident,'kind':'ui','source':str(p),'hash':key,'pica':5,'size':[w*8,h*8]})
# The actual HOME/settings tile is an alpha-only house with a small wrench.
p=Path(info[42]['path']);w,h=info[42]['size'];ident='barra-nativa-home'
body='<path d="M1 14 12 3 24 14h-5v13H6V14Z" fill="white"/><path d="M10 17h6v6h-6Z" fill="black"/><path d="m17 29 9-9q7-1 5-8l-4 4-3-3 4-4q-8-1-8 7l-7 8q-3 4 1 6Z" fill="white"/>'
(R/'vectores'/(ident+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*8}" height="{h*8}" viewBox="0 0 {w} {h}">{body}</svg>')
key=p.stem.split('_')[2];textures[key]=ident+'.png';resources.append({'id':ident,'kind':'ui','source':str(p),'hash':key,'pica':11,'size':[w*8,h*8]})
textures={k:v for k,v in textures.items() if v=='barra-nativa-home.png'}
(R/'registros/barra.json').write_text(json.dumps({'resources':resources,'textures':textures},indent=2));print('Iconos nativos de la barra recreados:',len(resources),flush=True)
