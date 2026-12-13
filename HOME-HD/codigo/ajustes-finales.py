from pathlib import Path
import json,sys,numpy as np,hashlib,shutil,subprocess
from PIL import Image
R=Path(__file__).parents[1];E=R/'etapa2';sys.path.insert(0,str(R/'codigo'));from contornos import fitted_path
meta=json.loads((E/'recursos.json').read_text());metrics=json.loads((E/'metricas.json').read_text());manifest=json.loads((R/'paquete-manifiesto.json').read_text());target=R/'paquete/0004003000008F02';test=R/'prueba/Citra/user/load/textures/0004003000008F02';node=Path(r'C:\Users\jesul\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe');sharp='C:/Users/jesul/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp'
def render(src,dst):
 code='require('+json.dumps(sharp)+')('+json.dumps(str(src))+').png().toFile('+json.dumps(str(dst))+')';subprocess.run([str(node),'-e',code],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def measure(a,b):
 aa=np.asarray(a,dtype=float)/255;bb=np.asarray(b.resize(a.size,Image.Resampling.BOX),dtype=float)/255;union=(aa[:,:,3]>=.5)|(bb[:,:,3]>=.5);intersection=(aa[:,:,3]>=.5)&(bb[:,:,3]>=.5)
 m=dict(alpha_mae=float(np.abs(aa[:,:,3]-bb[:,:,3]).mean()*255),ink_error=float(abs(aa[:,:,3].sum()-bb[:,:,3].sum())/max(aa[:,:,3].sum(),1)),alpha_iou=float(intersection.sum()/max(union.sum(),1)))
 aa[:,:,:3]*=aa[:,:,3:4];bb[:,:,:3]*=bb[:,:,3:4];m['error']=float(np.abs(aa-bb).mean()*255);return m
added=[]
for sheet in [19,22]:
 row=next(x for x in meta['resources'] if x['kind']=='font' and x['sources'][0]['font']=='Consola-original' and x['sources'][0]['sheet']==sheet);im=Image.open(row['original_png']).convert('RGBA');best=None
 for level in [.49,.48,.47,.46,.45,.51,.52]:
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{im.width*4}" height="{im.height*4}" viewBox="0 0 {im.width} {im.height}"><path fill="black" fill-rule="evenodd" d="'+fitted_path(np.asarray(im.getchannel('A'))/255,level,.12)+'"/></svg>'
  src=E/'vectores'/(row['id']+'.ajuste.svg');dst=E/'paquete'/(row['id']+'.ajuste.png');src.write_text(svg);render(src,dst);m=measure(im,Image.open(dst).convert('RGBA'))
  if m['alpha_iou']>=.93 and m['ink_error']<=.08 and m['alpha_mae']<=6:
   if best is None or m['alpha_mae']<best[0]['alpha_mae']:best=(m,svg,dst.read_bytes(),level)
 if best:
  m,svg,data,level=best;(E/'vectores'/(row['id']+'.svg')).write_text(svg);(E/'paquete'/(row['id']+'.png')).write_bytes(data);row.update(validation=m,origin='etapa2',premultiplied_mean_error=m['error'],coverage_level=level);added.append(row);print('Latin font sheet corrected',sheet,level,m)
 else:print('Latin font retained at native fidelity',sheet)
# Install only three reconstructed flat system symbols in the observed shared atlas.
id='Atlas-iconos-sistema-A7D235CCE4380549';info=json.loads((E/'iconos-sistema.json').read_text());native=Image.open(info['source']).convert('RGBA');new=Image.open(E/'iconos-sistema.png').convert('RGBA');down=new.resize(native.size,Image.Resampling.BOX);outside=np.ones((256,256),dtype=bool)
checks=[]
for change in info['edits']:
 x,y,x2,y2=change['box'];outside[y:y2,x:x2]=False;err=float(np.abs(np.asarray(native.crop(change['box']),dtype=float)-np.asarray(down.crop(change['box']),dtype=float)).mean());assert err<6,(change['name'],err);checks.append(dict(name=change['name'],error=err))
assert np.max(np.abs(np.asarray(native,dtype=int)[outside]-np.asarray(down,dtype=int)[outside]))==0,'Untargeted artwork changed'
shutil.copy2(E/'iconos-sistema.svg',E/'vectores'/(id+'.svg'));shutil.copy2(E/'iconos-sistema.png',E/'paquete'/(id+'.png'));native.save(E/'originales'/(id+'.png'))
row=dict(id=id,kind='ui',authored_vector=True,size=[256,256],scale=4,active_hash=info['hash'],original_png=str(E/'originales'/(id+'.png')),sources=[dict(atlas=str(info['source']),modified=['registro','wifi','ajustes'])],method='Three native flat system pictograms reconstructed; other pixels preserved exactly',origin='etapa2',premultiplied_mean_error=measure(native,new)['error'],untargeted_pixel_error=0,per_icon_validation=checks);added.append(row)
selected={x['active_hash']:x for x in manifest['resources']}
for row in added:
 id=row['id'];shutil.copy2(E/'vectores'/(id+'.svg'),R/'vectores'/(id+'.svg'));shutil.copy2(E/'paquete'/(id+'.png'),target/(id+'.png'));shutil.copy2(target/(id+'.png'),test/(id+'.png'));row['png_sha256']=hashlib.sha256((target/(id+'.png')).read_bytes()).hexdigest();selected[row['active_hash']]=row
manifest['resources']=list(selected.values());manifest['shared_icon_atlas']='Only three system pictograms rebuilt; all other source pixel values preserved exactly. Hash-gated to the observed atlas.';manifest['unconverted_multicolour_artwork']=[x for x in manifest['unconverted_multicolour_artwork'] if not any(r.get('colour_artwork') and r['sources'][0]['name']==x['name'] and r['sources'][0]['archive']==x['archive'] for r in manifest['resources'])]
(R/'paquete-manifiesto.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8');config=json.loads((target/'pack.json').read_text());config['textures']={x['active_hash']:x['id']+'.png' for x in manifest['resources']};(target/'pack.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8');shutil.copy2(target/'pack.json',test/'pack.json');print('Final resources',len(manifest['resources']),'added',len(added));(E/'ajustes-finales.json').write_text(json.dumps(dict(added=[x['id'] for x in added],untargeted_atlas_error=0),indent=2))
