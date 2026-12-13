from pathlib import Path
import json,hashlib,shutil,datetime
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';D=R/'HOME/datos/mods/0004003000008F02/textures'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((H/'registros/pack-hud-v5.json').read_text());old=D/'pack.json';assert sha(old)==a['base_sha'],'Active pack changed'
for label in ['hud-v5-1200','hud-v5-900']:
 t=json.loads((H/'registros'/('prueba-'+label+'.json')).read_text());assert t['scale']==6 and t['draws']>100000
changed={k:v for k,v in a['textures'].items() if v.startswith('raster-v5-')};assert len(changed)==5
before=json.loads(old.read_text());assert all(a['textures'].get(k)==v for k,v in before['textures'].items() if k not in changed)
games={str(p):sha(p) for p in [R/'configuracion/zakuro/settings.toml',R/'motor/zakuro-juegos.exe',R/'HOME/configuracion/zakuro/settings.toml']}
B=R/'respaldos'/('HOME-HUD-fiel-v5-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));B.mkdir(parents=True);shutil.copy2(old,B/'pack.json')
for f in changed.values():
 if (D/f).exists():shutil.copy2(D/f,B/f)
 shutil.copy2(H/'recursos'/f,D/f)
new={k:a[k] for k in ['name','options','textures']};tmp=D/'pack.json.tmp';tmp.write_text(json.dumps(new,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(old)
assert all(sha(Path(p))==v for p,v in games.items())
report={'installed':True,'backup':str(B),'pack_sha256':sha(old),'images':len(set(new['textures'].values())),'changes':changed,'preserved_hashes':games,'tests':['hud-v5-1200','hud-v5-900'],'scope':'HOME only; games and game icons untouched'}
(H/'registros/instalacion-hud-v5.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
doc=R/'Documentacion/HUD-FIEL-V5.md';doc.write_text('# Iconos HOME fieles v5\n\nSe instalaron los PNG aprobados por el usuario: moneda plana, pisadas oscuras con contorno claro, flechas cortas y discos laterales sin bisel.\n\nFuentes: HOME-HD-PC/raster/originales-v5-fiel; prompts.json conserva referencias e instrucciones. Empaquetador: HOME-HD-PC/codigo/empaquetar_hud_v5.cjs. Son conversiones de canales y recortes de regiones, no SVG ni filtro de pantalla.\n\nMapas nativos: moneda 10F7CE85EA7CF826 (mitad izquierda); pisada D971336DA5F66EC8 (una sola, reflejada); flecha 9724B95254495FAC (mitad superior); circulo C5C967243657BD4B (cuarto superior izquierdo); degradado 3BB08B02032E5EAD. Texturas a 8x, render HOME existente a 6x. LA4 del HUD invierte luminancia, por eso hay que convertir el interior oscuro y el contorno claro; preservar alpha y origen UV.\n\nNo ejecutar instaladores v2/v4: son historicos. v4 fue rechazada y nunca instalada. Partir del pack activo conservando todos los mapas ajenos a estos cinco. No modificar atlas de juegos, firmware, partidas ni configuracion de juegos.\n\nRespaldo: '+str(B)+'\n\nPruebas: 1200 y 900 frames HOME en Vulkan 6x, sin errores fatales; informes en HOME-HD-PC/registros/prueba-hud-v5-*.json.\n',encoding='utf-8')
with (R/'CAMBIOS.md').open('a',encoding='utf-8') as f:f.write('\n\n## HOME HUD fiel v5\nInstalados cinco recursos PNG aprobados para moneda, pisadas y controles laterales. Ver Documentacion/HUD-FIEL-V5.md. Respaldo: '+str(B)+'\n')
print(json.dumps(report),flush=True)
