from pathlib import Path
import sys,struct,json,hashlib,math
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent/'deps'))
from PIL import Image,ImageDraw
from cityhash import CityHash64
from home_archive import lz11,darc
ROOT=Path(__file__).parents[1]
HOME=Path(r'F:\Seagate\3ds\Logica\HOME-original')
PICA={0:7,1:8,2:9,3:5,4:6,5:3,6:1,7:2,8:4,9:0,10:12,11:13,12:10,13:11}
BPP={0:8,1:8,2:8,3:16,4:16,5:16,6:24,7:16,8:16,9:32,10:4,11:8,12:4,13:4}
def pow2(x):return 1<<(max(x,8)-1).bit_length()
def decode(data):
 w,h,fmt,length=struct.unpack_from('<HHII',data,len(data)-12);pw,ph=pow2(w),pow2(h)
 assert length>=pw*ph*BPP[fmt]//8,(w,h,fmt,length,pw,ph)
 rgba=bytearray();native=bytearray();bits=BPP[fmt]
 for y in range(ph):
  for x in range(pw):
   i=((x>>3)+(y>>3)*(pw>>3))*64
   for bit in range(3):i|=((x>>bit)&1)<<(2*bit);i|=((y>>bit)&1)<<(2*bit+1)
   if bits>=8:raw=data[i*bits//8:(i+1)*bits//8];native.extend(raw)
   else:raw=bytes([((data[i//2]>>((i&1)*4))&15)*17]);native.extend(raw)
   if fmt in (0,1,2,3,12,13):
    if fmt==0:l=raw[0];a=255
    elif fmt==1:l=0;a=raw[0]
    elif fmt==2:l=(raw[0]>>4)*17;a=(raw[0]&15)*17
    elif fmt==3:a,l=raw
    elif fmt==12:l=raw[0];a=255
    else:l=0;a=raw[0]
    pixel=(l,l,l,a)
   elif fmt in (5,7,8):
    v=int.from_bytes(raw,'little')
    if fmt==8:pixel=((v>>12)*17,((v>>8)&15)*17,((v>>4)&15)*17,(v&15)*17)
    elif fmt==5:pixel=(((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31,255)
    else:pixel=(((v>>11)&31)*255//31,((v>>6)&31)*255//31,((v>>1)&31)*255//31,(v&1)*255)
   elif fmt==9:pixel=tuple(raw[::-1])
   elif fmt==6:pixel=tuple(raw[::-1])+ (255,)
   else:raise ValueError('unsupported '+str(fmt))
   rgba.extend(pixel)
 im=Image.frombytes('RGBA',(pw,ph),bytes(rgba))
 # Citra's internal row order is bottom-up; PNG dump flips it back.
 rgba_bottom=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
 n_stride=pw*max(bits//8,1)
 native_bottom=b''.join(bytes(native)[y*n_stride:(y+1)*n_stride] for y in range(ph-1,-1,-1))
 hashes={f'{CityHash64(buf):016X}' for buf in [bytes(rgba),rgba_bottom,bytes(native),native_bottom,data[:pw*ph*bits//8]]}
 return im,dict(logical=[w,h],size=[pw,ph],format=fmt,pica=PICA[fmt],hashes=sorted(hashes),raw_hash=f'{CityHash64(data[:pw*ph*bits//8]):016X}',sha256=hashlib.sha256(data).hexdigest())
if __name__=='__main__':
 app=(HOME/'Citra/user/nand/00000000000000000000000000000000/title/00040030/00008f02/content/0000008a.app').read_bytes()
 records=[];skipped=[]
 for e in json.loads((ROOT/'romfs-inventario.json').read_text()):
  name=e['path'].lstrip('/')
  if '/' in name or not name.endswith('_LZ.bin'):continue
  mod=HOME/'Control-PS5'/name
  variants=[('original',app[e['offset']:e['offset']+e['size']])]
  if mod.exists():variants.append(('PS5',mod.read_bytes()))
  for variant,payload in variants:
   b=lz11(payload)
   if b[:4]!=b'darc':continue
   for path,o,size in darc(b):
    if not path.endswith('.bclim'):continue
    try:im,info=decode(b[o:o+size])
    except (ValueError,AssertionError) as ex:skipped.append([name,path,str(ex)]);continue
    dest=ROOT/'originales'/variant/Path(name).stem/Path(path).name.replace('.bclim','.png');dest.parent.mkdir(parents=True,exist_ok=True);im.save(dest)
    info.update(variant=variant,archive=name,name=Path(path).name,png=str(dest));records.append(info)
 (ROOT/'recursos.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 (ROOT/'omitidos.json').write_text(json.dumps(skipped,indent=2),encoding='utf-8')
 selected=[x for x in records if x['variant']=='original' and x['archive'] in ('launcher_LZ.bin','common_LZ.bin','hud_LZ.bin') and any(s in x['name'] for s in ['Pict','Arw','Csr_','Camera','Bat','Hud','IconBtn','Cnt','Arrow','Close'])]
 for page in range((len(selected)+35)//36):
  sheet=Image.new('RGB',(1050,900),(170,185,195));draw=ImageDraw.Draw(sheet)
  for i,rec in enumerate(selected[page*36:(page+1)*36]):
   im=Image.open(rec['png']);x=i%6*175;y=i//6*150
   # Nearest enlarged view is solely an inspection aid, never a replacement.
   scale=min(3,120/max(im.size));im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.NEAREST)
   if rec['format'] in (1,13):im.paste((255,255,255),(0,0,*im.size),im.getchannel('A'))
   sheet.paste(im,(x+5,y+5),im.getchannel('A'));draw.text((x+3,y+125),rec['name'][:26],fill=(0,0,0))
  dest=ROOT/'inspeccion'/f'recursos-{page}.png';dest.parent.mkdir(exist_ok=True);sheet.save(dest)
 print('Decoded',len(records),'textures; omitted',len(skipped),'inspection pages',(len(selected)+35)//36)
