from pathlib import Path
import json,hashlib,zipfile,datetime,subprocess,sys,html,os
from markdown_it import MarkdownIt
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');H=R/'HOME-HD-PC';D=R/'Documentacion';P=Path(sys.executable)
install=json.loads((H/'registros/instalacion-raster.json').read_text());pack=json.loads((R/'HOME/datos/mods/0004003000008F02/textures/pack.json').read_text());assert len(pack['textures'])==84
text='''# Continuar el HOME con Antigravity

Lee primero GUIA-HOME-ZAKURO.md y ESTADO-ACTUAL.json de esta carpeta. Después revisa los archivos de código indicados y las capturas de las pruebas. Las instrucciones siguientes resumen el alcance que pidió el usuario.

## Objetivo actual

Mejorar únicamente la calidad 2D del HOME original ejecutado en el puente Zakuro. Mantener diseño, posiciones, funcionamiento, español, audio, mando PS5, selección de juegos y animaciones originales. Usar imágenes PNG recreadas para los dibujos nuevos, no trazado automático ni redibujado con SVG. Los archivos editables de la etapa anterior siguen guardados, pero no deben confundirse con el pack activo.

Dejar los iconos de los juegos, banners, modelos 3D y motores/configuraciones de juegos fuera del cambio. La tipografía nítida aproximada ya fue elegida por el usuario; no sustituirla sin motivo. No presentar esta compatibilidad AOT/Vulkan como un port independiente de todos los juegos ni como Minecraft/Java funcionando en 3DS.

## Estado que ya funciona

- Entrada: F:\\Seagate\\3ds\\Puente.exe.
- HOME original + DLL limpia + motor HOME v15 con servicios corregidos.
- Catálogo con cinco juegos y BBS; seleccionar un juego entrega un ID validado al lanzador y se vuelve al HOME al cerrar.
- Paquete raster con seis iconos de barra generados como imágenes, fuentes PNG y símbolos PS5. 84 mapeos. Los atlas del catálogo están excluidos.
- Calidad HOME 4× con Vulkan sobre i7-7700K/RTX 3070 Ti a 1080p. La imagen nueva de un icono se empaqueta a 8× su región nativa.
- Pruebas aisladas de HOME y ajustes PS5: 1.200 fotogramas cada una, con operaciones de dibujo y capturas no monocromáticas. Las estadísticas headless no son una garantía de FPS de una partida.

## Siguiente forma de trabajar

1. Inspecciona el pack realmente instalado, no uno histórico.
2. Comprueba qué textura y región UV usa el elemento que falta. Recuerda mitades, cuartos, alpha y luminancia independientes.
3. Prepara el PNG nuevo, empaquétalo y usa HOME-HD-PC/pruebas para verificarlo sin abrir/cerrar la sesión del usuario.
4. Revisa los dos framebuffers, estados seleccionados y recursos PS5. No basta que el proceso complete fotogramas.
5. Haz copia del pack anterior e instala de manera acotada. Conserva las imágenes originales generadas y los prompts.
6. Reinicia el HOME una vez al final si estaba abierto. No pedir cierres repetidos durante cada prueba.

Para una textura no hace falta compilar Rust ni la DLL. Para un fallo de servicios, conserva una copia de código y perfiles, identifica la causa y ejecuta regresiones y capturas reales. No agregar escrituras fijas en RAM, reinicios en bucle o respuestas ficticias de éxito para ocultar errores.

## Archivos que debes revisar

- GUIA-HOME-ZAKURO.md: arquitectura, rutas, compilación, servicios, límites y pruebas.
- ESTADO-ACTUAL.json: huellas y evidencias concretas de esta entrega.
- HOME-HD-PC/raster/prompts.json y manifest.json: procedencia y encaje de cada PNG.
- HOME-HD-PC/registros/instalacion-raster.json: instalación y respaldo.
- HOME-HD-PC/codigo/empaquetar_raster.cjs: empaquetado sin dibujo SVG.
- HOME-HD-PC/codigo/probar_calidad.py: usar HD_VARIANT=raster.
- codigo/iniciar_home.py, preparar_home.py, mando_home.py y calidad_pc.py.

Importante: el Git diff no incluye algunos fuentes locales sin seguimiento. El ZIP de código adjunto también contiene am.rs, mic.rs y los ejemplos de pruebas. No borrarlos al restaurar una revisión base. No restaurar un perfil vacío: la inicialización desde cero sigue pendiente.
'''
(D/'CONTINUAR-ANTIGRAVITY.md').write_text(text,encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
for folder in [R/'fuentes/zakuro',R/'fuentes/3dsrecomp',R/'codigo',H/'codigo']:
 for base,dirs,names in os.walk(folder):
  dirs[:]=[n for n in dirs if n not in ['.git','target','__pycache__','node_modules','build','dist']]
  for name in names:
   p=Path(base)/name
   if p.suffix.lower() in ['.rs','.wgsl','.toml','.lock','.h','.c','.md','.ps1','.py','.cs','.cjs'] or p.name.startswith('LICENSE') or p.name=='COPYING':files.append(p)
 print('Fuentes inventariados: '+str(folder)+'; '+str(len(files)),flush=True)
for p in [H/'perfil-pc.json',H/'raster/manifest.json',H/'raster/prompts.json',H/'registros/pack-raster.json']:files.append(p)
archive=D/'CODIGO-HOME-ZAKURO-20261019.zip'
inventory=[{'path':str(p.relative_to(R)).replace('\\','/'),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(set(files))]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(set(files)):z.write(p,p.relative_to(R).as_posix())
 z.writestr('INVENTARIO-CODIGO.json',json.dumps(inventory,indent=2))
with zipfile.ZipFile(archive,'r') as check:
 with check.open('codigo/iniciar_home.py') as f:assert b'def run_home' in f.read()
 assert check.testzip() is None
state={'date':'2026-10-19','entry':r'F:\Seagate\3ds\Puente.exe','root':str(R),'installation':install,'hardware':json.loads((H/'perfil-pc.json').read_text())['equipo'],'home_quality':json.loads((H/'perfil-pc.json').read_text())['home'],'tests':{},'artwork_prompts':str(H/'raster/prompts.json'),'source_archive':{'path':str(archive),'sha256':sha(archive),'files':len(inventory)},'binaries':{},'limitations':['No empty-console bootstrap','MIC silent input','No full game compatibility guarantee','Remaining original secondary UI','Game icons and 3D excluded']}
for label in ['raster-final-4x','ps5-raster-ajustes-4x']:state['tests'][label]=json.loads((H/'registros'/('prueba-'+label+'.json')).read_text())
for relative in ['motor/zakuro-home.exe','motor/zakuro-juegos.exe','motor/3dsrecomp.exe','compilados/HOME-limpio-O1-20261019/0004003000008F02.dll']:
 p=R/relative;state['binaries'][relative]={'sha256':sha(p),'bytes':p.stat().st_size}
(D/'ESTADO-ACTUAL.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
md=MarkdownIt('commonmark',{'html':False}).enable('table')
for name in ['GUIA-HOME-ZAKURO','CONTINUAR-ANTIGRAVITY']:
 raw=(D/(name+'.md')).read_text(encoding='utf-8-sig');body=md.render(raw)
 document='<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+html.escape(name)+'</title><style>body{max-width:1060px;margin:40px auto;padding:0 24px;color:#23303c;background:#fbfcfe;font:16px/1.65 system-ui,Segoe UI,sans-serif}h1,h2,h3{line-height:1.2;color:#14283f}h2{margin-top:2em;border-bottom:1px solid #dce3ed;padding-bottom:10px}pre{background:#edf1f6;padding:16px;overflow:auto;border-radius:8px}code{font-size:.88em;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%;font-size:.92em}td,th{border:1px solid #dce3ed;padding:10px;text-align:left;vertical-align:top}th{background:#e9eff7}@media print{body{margin:0;max-width:none;font-size:10pt}pre{white-space:pre-wrap}h2,h3{break-after:avoid}tr{break-inside:avoid}}</style><main>'+body+'</main></html>'
 (D/(name+'.html')).write_text(document,encoding='utf-8');assert '<h1>' in document and '<table>' in document if name=='GUIA-HOME-ZAKURO' else '<h1>' in document
p=R/'CAMBIOS.md';s=p.read_text(encoding='utf-8-sig');s+='\n\n## 2026-10-19: barra HOME raster y guía de continuidad\n\n- Sustituidos seis símbolos de barra por PNG generados con image_gen; originales, prompts y encaje guardados en HOME-HD-PC/raster.\n- Excluidos del pack los atlas del catálogo y los botones/máscaras genéricos de la etapa SVG; iconos de juegos originales y símbolos PS5 aprobados conservados.\n- Se mantiene la fuente nítida aprobada. No se modifican motores, partidas, animaciones 3D ni ajustes de juegos en esta entrega.\n- Verificados HOME normal y ajustes PS5 con capturas de 1.200 fotogramas.\n- Guía detallada, documento de continuidad para Antigravity, estado con huellas y ZIP de código en Documentacion.\n- Respaldo raster: '+install['backup']+'\n';p.write_text(s,encoding='utf-8')
p=H/'LEEME.md';s=p.read_text();s='''> Actualización raster del 19 de octubre: el pack activo es ahora HOME raster para PC, con 84 mapeos y seis imágenes nuevas de barra. Los atlas del catálogo y las sustituciones genéricas SVG se excluyeron. Se conservan las fuentes y los símbolos PS5. El texto histórico que sigue describe la instalación anterior de 115 PNG, no el pack actualmente activo. Consultar ../Documentacion/GUIA-HOME-ZAKURO.md y registros/instalacion-raster.json.

'''+s;p.write_text(s,encoding='utf-8')
print(json.dumps({'guide':str(D/'GUIA-HOME-ZAKURO.html'),'handoff':str(D/'CONTINUAR-ANTIGRAVITY.md'),'source_zip':str(archive),'code_files':len(inventory),'zip_bytes':archive.stat().st_size},ensure_ascii=False),flush=True)
