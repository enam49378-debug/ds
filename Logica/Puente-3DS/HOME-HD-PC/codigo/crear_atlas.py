from pathlib import Path
import json,base64,hashlib
R=Path(__file__).resolve().parents[1]
leaf='M37 7c-8-5-22-1-28 11C4 29 6 40 12 44c7-3 12 4 19 0 9-4 12-14 7-22l5-8-5-3-5 7c-2-4-1-7 4-11Z'
icons={
 'ajustes':'<rect width="48" height="48" fill="#a2a28b"/>'+f'<image width="48" height="48" href="data:image/png;base64,{base64.b64encode(Path(r"F:\Seagate\3ds\HOME-HD\Recreados\icono-ajustes-recreado.png").read_bytes()).decode()}"/>',
 'registro':'<rect width="48" height="48" fill="#f9fcf9"/><path d="M5 4h37v40H5Z" fill="none" stroke="#00bfa0" stroke-width="2.2"/><path d="M10 7v34" stroke="#00bfa0" stroke-width="2"/><path d="M3 12h5M3 22h5M3 32h5" stroke="#00bfa0" stroke-width="2.2"/><path d="M16 25h5v14h-5Zm8-12h5v26h-5Zm8 9h5v17h-5Z" fill="#00bfa0"/><path d="M15 8h22M15 44h22" stroke="#bcdfd6" stroke-width="1"/>',
 'wifi':'<rect width="48" height="48" fill="white"/><g stroke="#1388b9" stroke-width="2.5" fill="none"><path d="M13 4q-6 10 0 20M8 1q-9 13 0 26M18 8q-3 6 0 12M35 4q6 10 0 20M40 1q9 13 0 26M30 8q3 6 0 12"/></g><circle cx="24" cy="14" r="3" fill="#1388b9"/><path d="M21.5 22h5v22h-5Z" fill="#777"/>',
 'descargas':'<rect width="48" height="48" fill="#d99858"/><g fill="none" stroke="white" stroke-width="2"><path d="M6 21q5 5 0 10M10 17q9 9 0 18M14 13q13 13 0 26"/></g><path d="M23 5h22v16H23Zm0 22h22v16H23Z" fill="white"/><path d="M27 8h14v10H27Zm0 22h14v10H27Z" fill="#d99858"/>',
 'salud':'<rect width="48" height="48" fill="#fbfbfb"/><path d="M24 4 45 42H3Z" fill="#f4c900" stroke="#757575" stroke-width="2.8" stroke-linejoin="round"/><path d="M22 15h4l-.6 16h-2.8Z" fill="#333"/><circle cx="24" cy="36" r="2" fill="#333"/>',
 'camara':'<defs><linearGradient id="orange" x2="0" y2="1"><stop stop-color="#ffe500"/><stop offset="1" stop-color="#ff8b00"/></linearGradient></defs><rect width="48" height="48" fill="url(#orange)"/><path d="M7 15h8l3-5h12l3 5h8v24H7Z" fill="white"/><circle cx="24" cy="26" r="8" fill="#ffad00"/>',
 'sonido':'<defs><linearGradient id="blue" x2="0" y2="1"><stop stop-color="#00bfff"/><stop offset="1" stop-color="#0062ed"/></linearGradient></defs><rect width="48" height="48" fill="url(#blue)"/><path d="M20 13 38 7v25q-2 7-10 6c-7-2-3-10 5-10V16l-8 3v17q-2 7-10 7c-9-2-6-11 5-11Z" fill="white"/>',
 'eshop':'<rect width="48" height="48" fill="white"/><path d="M11 17h29l-1 27H12Z" fill="#ff9f00"/><path d="M17 17V12q0-9 9-9t9 9v5" fill="none" stroke="#ff9f00" stroke-width="2.5"/>',
 'faceraiders':'<rect width="48" height="48" fill="#f7e300"/><g fill="none" stroke="#168ca4" stroke-width="2.4"><path d="M10 5h28M24 4v6"/><circle cx="24" cy="28" r="17"/></g><g fill="#168ca4"><circle cx="18" cy="24" r="3.5"/><circle cx="30" cy="24" r="3.5"/><path d="M15 32h18q-1 9-9 9t-9-9Z"/></g>',
 'hhd':'<rect width="48" height="48" fill="#ff1c22"/>'+f'<path d="{leaf}" fill="white"/>'+'<path d="m20 28 11-10 11 10h-4v14H24V28Z" fill="#ff1c22"/><path d="M27 31h4v4h-4Zm6 0h4v4h-4Zm-6 6h4v4h-4Zm6 0h4v4h-4Z" fill="white"/>',
 'newleaf':'<rect width="48" height="48" fill="white"/><g transform="translate(0 2)"><path d="M8 3 14 0l4 9-6 3Z" fill="#ffb400"/><path d="M20 0h7v10h-7Z" fill="#ec0084"/><path d="M2 14 5 8l10 5-3 6Z" fill="#009a9a"/><path d="M30 6 36 8l-4 11-6-2Z" fill="#2dba28"/></g>'+f'<g transform="translate(-1 6) scale(.96 .85)"><path d="{leaf}" fill="#22b20f"/><circle cx="31" cy="33" r="7" fill="white"/></g>',
}
bbs=Path(r'F:\Seagate\3ds\Logica\HOME-original\BBS-personalizado\icono-HD.png')
icons['bbs']='<rect width="48" height="48" fill="black"/>'+f'<image width="48" height="48" href="data:image/png;base64,{base64.b64encode(bbs.read_bytes()).decode()}"/>'
# Positions belong to the observed local atlas, gated by its content hash.
groups=[('06C2E55646C15308',{'ajustes':(48,0),'descargas':(96,0),'registro':(144,0),'salud':(0,48),'camara':(48,48),'sonido':(96,48),'eshop':(48,96),'wifi':(96,96)}),('2F39A19E8F4113A4',{'bbs':(96,0)})]
resources=[];mapping={}
for key,edits in groups:
 source=next((R/'pruebas/texturas-originales').glob('*_'+key+'_*.png'));encoded=base64.b64encode(source.read_bytes()).decode();body=f'<image width="256" height="256" href="data:image/png;base64,{encoded}"/>'
 for name,(x,y) in edits.items():
  body+=f'<svg x="{x}" y="{y}" width="48" height="48" viewBox="0 0 48 48">{icons[name]}</svg>'
  (R/'vectores'/('pictograma-'+name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="384" height="384" viewBox="0 0 48 48">{icons[name]}</svg>',encoding='utf-8')
 ident='atlas-'+key;svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 256 256">{body}</svg>'
 (R/'vectores'/(ident+'.svg')).write_text(svg,encoding='utf-8');mapping[key]=ident+'.png';resources.append({'id':ident,'hash':key,'size':[2048,2048],'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'tiles':edits,'note':'Only listed tiles are recreated; other game illustrations retain native pixels unchanged.'})
(R/'registros/atlas.json').write_text(json.dumps({'resources':resources,'textures':mapping},indent=2),encoding='utf-8');print('Pictogramas y logos recreados en los atlas:',sum(len(x['tiles']) for x in resources),flush=True)
