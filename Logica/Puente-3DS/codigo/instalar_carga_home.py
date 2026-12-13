from pathlib import Path
import hashlib,json,datetime,shutil,zipfile,ast
R=Path(r'F:\Seagate\3ds\Logica\Puente-3DS');Q=R/'HOME/revision-pruebas/sesion-integrada';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=R/'construccion/home/release/zakuro.exe';digest=sha(source);tests=[]
for name in ['resultado.json','resultado-gui.json','resultado-gui-carga.json']+[f'native-{mode}/resultado.json' for mode in ['resume','ps','close','cancel','switch','cycles','uncached']]:
    p=Q/name;row=json.loads(p.read_text(encoding='utf-8'));assert row['passed'] and row['engine_sha256']==digest,str(p);tests.append(str(p))
p=Q/'resultado-trabajos.json';assert json.loads(p.read_text(encoding='utf-8'))['passed'];tests.append(str(p))
p=Q/'resultado-compilado.json';assert json.loads(p.read_text(encoding='utf-8'))['passed'];assert json.loads(p.read_text(encoding='utf-8'))['engine_sha256']==digest;tests.append(str(p))
p=Q/'resultado-regresiones.json';row=json.loads(p.read_text(encoding='utf-8'));assert row['passed'] and row['fs_source_sha256']==sha(R/'fuentes/zakuro/crates/zakuro-core/src/services/fs.rs');tests.append(str(p))
B=Path((R/'temporal/respaldo-compilacion-residente.txt').read_text(encoding='utf-8').strip())
launcher=R/'codigo/iniciar_home.py';shutil.copy2(launcher,B/'iniciar_home.py')
preserve=[R/'motor/zakuro-sesion.exe',R/'motor/zakuro-home.exe',R/'motor/zakuro-juegos.exe',R/'configuracion/zakuro/settings.toml',R/'HOME/configuracion/zakuro/settings.toml',R/'HOME/datos/mods/0004003000008F02/textures/pack.json']
hashes={str(p):sha(p) for p in preserve}
target=R/'motor/zakuro-sesion-carga.exe';tmp=target.with_suffix('.tmp');shutil.copy2(source,tmp);tmp.replace(target);assert sha(target)==digest
s=launcher.read_text(encoding='utf-8');assert "motor/zakuro-sesion.exe' if integrated" in s;s=s.replace("motor/zakuro-sesion.exe' if integrated","motor/zakuro-sesion-carga.exe' if integrated");ast.parse(s);launcher.write_text(s,encoding='utf-8')
assert all(sha(Path(p))==v for p,v in hashes.items())
report={'installed':True,'date':datetime.datetime.now().isoformat(timespec='seconds'),'engine':str(target),'engine_sha256':digest,'activation':'Próxima apertura de Puente.exe; la ventana existente conserva su versión y su partida','backup':str(B),'tests':tests,'regressions':'7/7','unchanged':hashes,'home':'HOME original con preparación visual de 180 fotogramas; se descartó HOME residente por fallo de reactivación','compilation':'Tarea independiente, plan explícito, progreso real, cancelación por tarea y validación de DLL'}
(R/'HOME/registros/instalacion-carga-home.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
D=R/'Documentacion';p=D/'CARGA-AUTOMATICA-HOME.md'
with p.open('a',encoding='utf-8') as f:f.write('\n\n## Informe de esta instalación\n\n```json\n'+json.dumps(report,ensure_ascii=False,indent=2)+'\n```\n')
for name in ['HOME-SUSPENSION-ORIGINAL.md','GUIA-HOME-ZAKURO.md']:
    p=D/name
    note='> Actualización de carga y suspensión: ver [CARGA-AUTOMATICA-HOME.md](CARGA-AUTOMATICA-HOME.md). El motor de la próxima apertura es `motor/zakuro-sesion-carga.exe`; el anterior queda conservado.\n\n'
    p.write_text(note+p.read_text(encoding='utf-8'),encoding='utf-8')
with (D/'CONTINUAR-ANTIGRAVITY.md').open('a',encoding='utf-8') as f:f.write('\n\n## Carga automática y transición estable\nLeer CARGA-AUTOMATICA-HOME.md y HOME/registros/instalacion-carga-home.json. El motor para la próxima apertura es '+str(target)+', SHA-256 '+digest+'. No volver al único session-ready/cancel global. HOME residente fue descartado: falló; sigue el arranque frío pero se presenta el último fotograma del juego hasta completar 180 fotogramas del HOME. El propio HOME conserva tarjeta y diálogos nativos. Respaldo: '+str(B)+'.\n')
p=D/'ESTADO-ACTUAL.json';state=json.loads(p.read_text(encoding='utf-8'));state['carga_automatica_home']=report
for key in ['sesion_integrada','suspension_original_home']:
    if isinstance(state.get(key),dict):state[key].update(engine=str(target),engine_sha256=digest)
p.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
with (R/'CAMBIOS.md').open('a',encoding='utf-8') as f:f.write('\n\n## Preparación automática y suspensión estable\nPreparación por título con plan explícito y archivos aislados; espera/cancelación y errores visibles. Animación del icono y nombre reales con progreso de archivos y fase de enlace. Durante la preparación del HOME se retiene el fotograma real del juego y se bloquea la entrada para evitar iconos parciales. La tarjeta nativa se conserva. Instalado junto al motor anterior para activar al volver a abrir Puente.exe sin cerrar una partida en curso. Pruebas y límites en Documentacion/CARGA-AUTOMATICA-HOME.md.\n')
files=list((R/'codigo').glob('*.py'))+list((R/'codigo').glob('*.ps1'))+list((R/'fuentes/zakuro/crates/zakuro/src').glob('*.rs'))
files += [R/'fuentes/zakuro/crates/zakuro-core/src/services'/n for n in ['apt.rs','fs.rs','am.rs','mic.rs']]
files += [R/'fuentes/zakuro/Cargo.toml',R/'fuentes/zakuro/Cargo.lock',R/'fuentes/zakuro/crates/zakuro/Cargo.toml',D/'CARGA-AUTOMATICA-HOME.md',D/'HOME-SUSPENSION-ORIGINAL.md',D/'CONTINUAR-ANTIGRAVITY.md',D/'ESTADO-ACTUAL.json',R/'HOME/registros/instalacion-carga-home.json']+[Path(p) for p in tests]
archive=D/'CODIGO-CARGA-HOME-20261021.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:
        if p.is_file():z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(json.dumps(report,ensure_ascii=False),flush=True)
