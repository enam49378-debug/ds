import struct,re
def sections(b):
 o=struct.unpack_from('<H',b,6)[0]
 while o<len(b):
  size=struct.unpack_from('<I',b,o+4)[0]
  assert size>=8 and o+size<=len(b)
  yield bytes(b[o:o+4]),o,size;o+=size
def reference_info(b):
 sec={tag:(o,size) for tag,o,size in sections(b)}
 if b'txl1' not in sec or b'mat1' not in sec:return [],[]
 tx,ts=sec[b'txl1'];mt,ms=sec[b'mat1']
 textures=[x.decode() for x in re.findall(rb'[A-Za-z0-9_]+\.bclim',b[tx:tx+ts])]
 count=struct.unpack_from('<I',b,mt+8)[0];offsets=struct.unpack_from('<'+'I'*count,b,mt+12)
 materials=[]
 for v in offsets:
  o=mt+v;flags=struct.unpack_from('<I',b,o+48)[0];maps=[]
  for j in range(flags&3):
   index=struct.unpack_from('<H',b,o+52+4*j)[0];assert index<len(textures);maps.append((textures[index],o+52+4*j))
  materials.append((b[o:o+20].split(b'\0')[0].decode('ascii'),maps))
 return textures,materials
def patch_layout(b,targets):
 original=bytes(b);b=bytearray(b);textures,materials=reference_info(b);changed=[]
 for tag,o,size in sections(b):
  if tag!=b'pic1':continue
  mi,nt=struct.unpack_from('<HH',b,o+92)
  assert mi<len(materials)
  if not materials[mi][1]:continue
  used=[name for name,pos in materials[mi][1]]
  if not any(t in targets for t in used):continue
  assert nt==1 and len(used)==1
  coords=struct.unpack_from('<8f',b,o+96)
  # Full icon replaces an originally mirrored half or quarter image.
  struct.pack_into('<8f',b,o+96,0,0,1,0,0,1,1,1)
  for name,pos in materials[mi][1]:b[pos+2]&=0xfc;b[pos+3]&=0xfc
  changed.append({'pane':b[o+12:o+28].split(b'\0')[0].decode('ascii'),'texture':used[0],'previous_uv':coords})
 return bytes(b),changed
if __name__=='__main__':
 from pathlib import Path
 import json
 target=['PictHome.bclim','LncApltPictHome_00.bclim','IconClose.bclim','CloseIcon_00.bclim','IconBack.bclim','Back.bclim','LncBack.bclim','PictBtnL_02.bclim','PictBtnR_02.bclim','PictBtnY.bclim','PictBtnL.bclim','PictBtnR.bclim','IconTheme.bclim','IconMyMenu.bclim']
 for p in Path('work/home-assets').rglob('*.bclyt'):
  b=p.read_bytes();new,changes=patch_layout(b,target)
  if changes:print(p.parent.parent.name,p.name,json.dumps(changes))
