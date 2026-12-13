import struct,pathlib,json
from PIL import Image,ImageDraw
class Font:
 def __init__(self,b):
  self.b=bytearray(b);assert b[:4]==b'CFNT';self.map={}
  t=b.find(b'TGLP');self.cw,self.ch,self.baseline,self.maxw=struct.unpack_from('<4B',b,t+8)
  self.ss,self.n,self.fmt,self.cols,self.rows,self.w,self.h,self.data=struct.unpack_from('<I6HI',b,t+12)
  o=struct.unpack_from('<I',b,44)[0]-8
  while o>=0:
   assert b[o:o+4]==b'CMAP';start,end,kind,res,next=struct.unpack_from('<4HI',b,o+8)
   if kind==0:
    first=struct.unpack_from('<H',b,o+20)[0];self.map.update({c:first+c-start for c in range(start,end+1)})
   elif kind==1:
    vals=struct.unpack_from('<'+'H'*(end-start+1),b,o+20);self.map.update({c:v for c,v in zip(range(start,end+1),vals) if v!=65535})
   elif kind==2:
    count=struct.unpack_from('<H',b,o+20)[0]
    for j in range(count):c,v=struct.unpack_from('<HH',b,o+22+4*j);self.map[c]=v
   else:raise ValueError(kind)
   if not next:break
   o=next-8
 def locate(self,code):
  g=self.map[code];s=g//(self.cols*self.rows);col=g%self.cols;row=(g//self.cols)%self.rows
  return s,col*(self.cw+1)+1,row*(self.ch+1)+1
 def pixeloffset(self,s,x,y):
  i=((x>>3)+(y>>3)*(self.w>>3))*64
  for bit in range(3):i|=((x>>bit)&1)<<(2*bit);i|=((y>>bit)&1)<<(2*bit+1)
  if self.fmt==9:return self.data+s*self.ss+i,0
  return self.data+s*self.ss+i//2,(i&1)*4
 def read(self,code):
  assert self.fmt in (9,11)
  s,x,y=self.locate(code);im=Image.new('L',(self.cw,self.ch))
  for py in range(self.ch):
   for px in range(self.cw):o,shift=self.pixeloffset(s,x+px,y+py);im.putpixel((px,py),((self.b[o]>>shift)&15)*17)
  return im
if __name__=='__main__':
 f=Font(pathlib.Path('work/home-assets/cbf_std.bcfnt').read_bytes());print(vars(f)|{'b':len(f.b),'map':{hex(c):f.map.get(c) for c in range(0xe000,0xe006)}})
 im=Image.new('RGB',(520,180),(240,240,240));d=ImageDraw.Draw(im)
 for j,c in enumerate(range(0xe000,0xe006)):
  icon=f.read(c).resize((f.cw*3,f.ch*3),Image.Resampling.NEAREST);im.paste((35,35,35),(j*85+7,30,j*85+7+icon.width,30+icon.height),icon)
  d.text((j*85+10,135),hex(c),fill=(30,30,30))
 im.save('work/font-buttons-original.png')
