import re,struct,hashlib, pathlib,collections
P=pathlib.Path(str(WORK)); h=(P/'h0.bin').read_bytes(); r=(P/'h1.bin').read_bytes(); d=(P/'solid.bin').read_bytes(); dest=P/'payload';dest.mkdir(exist_ok=True)
paths={}
for m in re.finditer(rb'\{\x00(?:a\x00p\x00p|t\x00m\x00p)\x00\}\x00\\\x00',h):
 p=m.start();n=struct.unpack_from('<I',h,p-4)[0];end=p+n
 if n>1000 or n<14 or n%2:continue
 try: name=h[p:end].decode('utf-16le')
 except UnicodeError:continue
 if not re.fullmatch(r'\{(?:app|tmp)\}\\[\w. /\\+()@-]+',name):continue
 if h[end:end+4]!=b'\0'*4:continue
 # fixed location field after 64? locate marker
 marker=h.find(bytes.fromhex('f465000a'),end,end+110)
 if marker<0:continue
 i=struct.unpack_from('<I',h,marker+16)[0]
 if i>=411:continue
 paths[i]=name
print('paths',len(paths),'missing',set(range(411))-paths.keys(), 'sample',list(paths.items())[:20])
# filter adapted from innoextract exefilter.hpp, copyright Daniel Scharrer, zlib license.
def decode(data):
 a=bytearray(data);p=0
 while True:
  m=re.search(rb'[\xe8\xe9]',a[p:]) if False else pat.search(a,p)
  if not m:break
  i=m.start();p=i+1
  if i%65536>65531 or i+5>len(a):continue
  p=i+5
  if a[i+4] in (0,255):
   x=(int.from_bytes(a[i+1:i+4],'little')-p)&0xffffff
   a[i+1:i+4]=x.to_bytes(3,'little')
   if x&0x800000:a[i+4]^=255
 return bytes(a)
pat=re.compile(rb'[\xe8\xe9]');fails=[]
for i in range(411):
 rec=r[i*89:(i+1)*89];off,n=struct.unpack_from('<QQ',rec,16);data=d[off:off+n];sha=rec[40:72]
 if hashlib.sha256(data).digest()!=sha:data=decode(data)
 if hashlib.sha256(data).digest()!=sha:fails.append(i);continue
 if i not in paths:continue
 path=dest/paths[i].split('\\',1)[1].replace('\\','/');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
assert not fails, fails
print('failed hashes',fails,'files',len(list(dest.rglob('*'))))
