import struct,pathlib,json
def lz11(b):
 assert b[0]==0x11
 size=int.from_bytes(b[1:4],'little'); pos=4
 if not size:size=int.from_bytes(b[4:8],'little');pos=8
 out=bytearray()
 while len(out)<size:
  flag=b[pos];pos+=1
  for bit in range(7,-1,-1):
   if len(out)>=size:break
   if not flag&(1<<bit):out.append(b[pos]);pos+=1;continue
   a=b[pos];pos+=1; kind=a>>4
   if kind==0:
    c,d=b[pos:pos+2];pos+=2;length=((a&15)<<4)+(c>>4)+0x11;disp=((c&15)<<8)+d+1
   elif kind==1:
    c,d,e=b[pos:pos+3];pos+=3;length=((a&15)<<12)+(c<<4)+(d>>4)+0x111;disp=((d&15)<<8)+e+1
   else:
    c=b[pos];pos+=1;length=kind+1;disp=((a&15)<<8)+c+1
   assert 0<disp<=len(out)
   for _ in range(min(length,size-len(out))):out.append(out[-disp])
 return bytes(out)
def darc(b):
 assert b[:4]==b'darc'
 table=struct.unpack_from('<I',b,16)[0];count=struct.unpack_from('<I',b,table+8)[0];names=table+count*12;result=[]
 def name(n):
  off=names+(n&0xffffff);end=off
  while b[end:end+2]!=b'\0\0':end+=2
  return b[off:end].decode('utf-16le')
 def visit(i,end,path):
  while i<end:
   n,o,s=struct.unpack_from('<III',b,table+12*i);p=path+name(n)
   if n>>24:visit(i+1,s,p+'/');i=s
   else:result.append((p,o,s));i+=1
 visit(1,count,'')
 return result
if __name__=='__main__':
 src=pathlib.Path(r'F:\Seagate\3ds\HOME-original\Citra\user\nand\00000000000000000000000000000000\title\00040030\00008f02\content\0000008a.app').read_bytes()
 entries=json.loads(pathlib.Path('work/home-romfs-files.json').read_text(encoding='utf8'))
 target=pathlib.Path('work/home-assets');target.mkdir(exist_ok=True)
 for e in entries:
  if e['path'] not in ['/common_LZ.bin','/hud_LZ.bin','/launcher_LZ.bin','/font/Hud_JP.bcfnt']:continue
  b=src[e['offset']:e['offset']+e['size']]
  if b[0]==0x11:
   b=lz11(b); (target/(pathlib.Path(e['path']).stem+'.darc')).write_bytes(b)
   for p,o,s in darc(b):
    print(e['path'],p,s)
    dest=target/pathlib.Path(e['path']).stem/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b[o:o+s])
  else:(target/pathlib.Path(e['path']).name).write_bytes(b)
