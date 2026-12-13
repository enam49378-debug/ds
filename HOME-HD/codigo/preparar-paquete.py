from pathlib import Path
import sys,json,hashlib,shutil,re
from PIL import Image
import numpy as np
r=Path(__file__).parents[1];sys.path.insert(0,str(Path(__file__).parent/'deps'))
from cityhash import CityHash64
rows=json.loads((r/'recursos-HD.json').read_text());metrics={x['id']:x for x in json.loads((r/'validacion/geometria.json').read_text())}
target=r/'paquete/0004003000008F02';target.mkdir(parents=True,exist_ok=True)
selected=[];omitted=[];textures={}
for row in rows:
    before=Image.open(row['original_png']).convert('RGBA');after=Image.open(target/(row['id']+'.png')).convert('RGBA');down=after.resize(before.size,Image.Resampling.BOX)
    aa=np.asarray(before,dtype=np.float32)/255;bb=np.asarray(down,dtype=np.float32)/255
    aa[:,:,:3]*=aa[:,:,3:4];bb[:,:,:3]*=bb[:,:,3:4];error=float(np.abs(aa-bb).mean()*255)
    if row['kind']=='ui' and not row.get('authored_vector') and (metrics[row['id']]['alpha_iou']<.93 or error>11):
        omitted.append(dict(id=row['id'],alpha_iou=metrics[row['id']]['alpha_iou'],premultiplied_mean_error=error));continue
    legacy=f'{CityHash64(before.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()):016X}'
    if legacy in textures and textures[legacy]!=row['id']+'.png':raise ValueError('ambiguous replacement '+legacy)
    textures[legacy]=row['id']+'.png';row['active_hash']=legacy;row['premultiplied_mean_error']=round(error,3)
    row['png_sha256']=hashlib.sha256((target/(row['id']+'.png')).read_bytes()).hexdigest();selected.append(row)
# Only remove previously generated PNGs not referenced by this package; never touch user textures.
allowed={x['id']+'.png' for x in selected}
for p in target.glob('*.png'):
    if p.name not in allowed:
        assert p.resolve().parent==target.resolve();p.unlink()
config=dict(name='HOME HD fiel - recursos vectoriales',version='1.0',options=dict(skip_mipmap=True,flip_png_files=True,use_new_hash=False),textures=textures)
(target/'pack.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
(r/'paquete-manifiesto.json').write_text(json.dumps(dict(resources=selected,omitted=omitted,system_typography='Original; only 28 authored PS5 control glyphs replaced',animations='Original unmodified',scale=4),indent=2,ensure_ascii=False),encoding='utf-8')
print('Packaged',len(selected),'replacements;',sum(x['kind']=='ui' for x in selected),'UI;',sum(x['kind']=='font' for x in selected),'PS5 font sheets; omitted',len(omitted),'uncertain reconstructions')
# Install into the disposable test copy first.
test=r/'prueba/Citra/user/load/textures/0004003000008F02';shutil.copytree(target,test,dirs_exist_ok=True)
p=r/'prueba/Citra/user/config/sdl2-config.ini';s=p.read_text().replace('custom_textures=false','custom_textures=true').replace('preload_textures=false','preload_textures=true');s=s.replace('[Utility]','[Utility]\nasync_custom_loading=false');p.write_text(s,encoding='utf-8')
dump=r/'prueba/Citra/user/dump/textures/0004003000008F02';saved=dump.with_name('0004003000008F02-original')
if dump.exists() and not saved.exists():
    assert str(dump.resolve()).startswith(str((r/'prueba').resolve())+'\\');dump.rename(saved)
