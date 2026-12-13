from pathlib import Path
import json,hashlib,shutil,collections
R=Path(__file__).parents[1];E=R/'etapa2';meta=json.loads((E/'recursos.json').read_text());metrics={x['id']:x for x in json.loads((E/'metricas.json').read_text())}
old=json.loads((R/'versiones/v1/paquete-manifiesto.json').read_text());chosen={x['active_hash']:dict(x,origin='v1') for x in old['resources']};omitted=[];ambiguities=set()
for row in meta['resources']:
 m=metrics[row['id']];authored=row.get('authored_vector') or row.get('authored_ps5_glyphs',0)>0
 good=authored or (m['error']<=(4 if row.get('colour_artwork') else 9) and m['alpha_iou']>=.95) if row['kind']=='ui' else (authored or (m['alpha_mae']<=(9 if row['sources'][0].get('font')=='HUD' else 6) and m['ink_error']<=.08 and m['alpha_iou']>=.93))
 if not good:omitted.append(dict(id=row['id'],reason='Fidelity threshold',metrics=m));continue
 h=row['active_hash'];prev=chosen.get(h)
 if h in ambiguities:continue
 if prev and prev['size']!=row['size']:
  ambiguities.add(h);del chosen[h];omitted.append(dict(id=row['id'],reason='Same legacy hash with different dimensions'));continue
 if prev and row['kind']=='ui' and m['error']>prev.get('premultiplied_mean_error',1e9)+1:continue
 chosen[h]=dict(row,origin='etapa2',premultiplied_mean_error=m['error'],validation=m)
# The atlas experiment is kept out: its shared sheet contains untargeted game art.
resources=list(chosen.values());target=R/'paquete/0004003000008F02';target.mkdir(exist_ok=True)
for row in resources:
 id=row['id'];source=(E/'paquete' if row['origin']=='etapa2' else R/'versiones/v1/paquete')/(id+'.png');dest=target/source.name
 shutil.copy2(source,dest);row['png_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
 svg=(E/'vectores' if row['origin']=='etapa2' else R/'vectores')/(id+'.svg')
 if svg.resolve()!=(R/'vectores'/svg.name).resolve():shutil.copy2(svg,R/'vectores'/svg.name)
for row in old['resources']:
 p=target/(row['id']+'.png')
 if row['id'] not in {x['id'] for x in resources} and p.exists():
  assert p.resolve().parent==target.resolve();p.unlink()
config=dict(name='HOME HD fiel - fuentes y UI',version='2.0',options=dict(skip_mipmap=True,flip_png_files=True,use_new_hash=False),textures={x['active_hash']:x['id']+'.png' for x in resources})
(target/'pack.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
manifest=dict(version='2.0',resources=resources,omitted=omitted,unconverted_multicolour_artwork=meta['omitted'],system_typography='CFNT outlines reconstructed; character maps, advances and layout untouched',animations='Original timing and layout; 3D models untouched',scale=4,shared_icon_atlas='Experimental redraw not installed; preserve game artwork')
(R/'paquete-manifiesto.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
test=R/'prueba/Citra/user/load/textures/0004003000008F02';shutil.copytree(target,test,dirs_exist_ok=True)
summary=dict(resources=len(resources),types=dict(collections.Counter(x['kind'] for x in resources)),font_sheets=sum(x['kind']=='font' for x in resources),system_font_sheets=sum(x['kind']=='font' and x.get('sources',[{}])[0].get('font','').startswith('Consola') for x in resources),hud_font_sheets=sum(x['kind']=='font' and x.get('sources',[{}])[0].get('font')=='HUD' for x in resources),omitted=len(omitted),multicolour_assets_untouched=len(meta['omitted']),scale=4,png_bytes=sum((target/(x['id']+'.png')).stat().st_size for x in resources),all_filters_disabled=True)
(E/'resumen.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
