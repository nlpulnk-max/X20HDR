import struct as S, hashlib as H, pathlib as P, lzma, zlib, csv
root=P.Path(str(WORK)); b=P.Path(str(ORIGINAL)).read_bytes(); d=bytearray((root/'solid.bin').read_bytes()); h0=(root/'h0.bin').read_bytes(); h1=bytearray((root/'h1.bin').read_bytes()); payload=root/'payload'
import sys
sys.path.insert(0,str(P.Path(__file__).resolve().parent))
from luminance import patch_wpf, patch_icons, pad_png
ASSETS=P.Path(__file__).resolve().parents[2]
ico=(ASSETS/"Assets/X20HDR.ico").read_bytes(); logo=(ASSETS/"X20HDR.png").read_bytes()
curve={int(r['Windows brightness']):int(r['HDR content brightness']) for r in csv.DictReader(open(str(PROFILE)))}; assert len(curve)==61 and curve[75]==59 and curve[89]==100

def rename(data):
 return data.replace(b'Go2HDR',b'X20HDR').replace('Go2HDR'.encode('utf-16le'),'X20HDR'.encode('utf-16le'))

def patch_dll(data):
 a=bytearray(data);off=0x7090;n=S.unpack_from('<I',a,off+4)[0];old=bytes(a[off+12:off+12+n]);assert n==1379 and old[:7]==bytes.fromhex('1f368d2700001b');split=old.index(bytes.fromhex('73fc01000a25026c23'));suffix=bytearray(old[split:]);assert suffix[:17]==bytes.fromhex('73fc01000a25026c230000000000000000')
 code=bytearray(bytes.fromhex('1f3d8d2700001b'))
 for i,(x,y) in enumerate(curve.items()):
  code+=b'\x25'+(bytes([0x16+i]) if i<=8 else bytes([0x1f,i]))+bytes([0x1f,x,0x1f,y,0x6c])+bytes.fromhex('737f01000aa42700001b')
 suffix[9:17]=S.pack('<d',3.0)
 code+=suffix;assert len(code)<=n
 a[off+12:off+12+n]=code+b'\x00'*(n-len(code));S.pack_into('<I',a,off+4,len(code))
 for start,length,count in [(0x3930+12,99,4),(0x75ff+1,60,2)]:
  x=bytes(a[start:start+length]);assert x.count(b'\x1f\x2f')==count;a[start:start+length]=x.replace(b'\x1f\x2f',b'\x1f\x28')
 p=0x75ff+1;x=bytes(a[p:p+60]);oldflag=bytes.fromhex('02177d19010004');assert x.count(oldflag)==1;a[p:p+60]=x.replace(oldflag,bytes.fromhex('02167d19010004'))
 p=0x6c58;assert a[p:p+2]==b'\x1b\x30';S.pack_into('<H',a,p,0x3013);S.pack_into('<I',a,p+4,7);a[p+12:p+12+105]=bytes.fromhex('14285100002b2a')+b'\x00'*98
 a=rename(bytes(a));a=a.replace(b'Assets/X20HDR.ico',b'Assets/Go2HDR.ico').replace(b'/X20HDR.png',b'/Go2HDR.png')
 a=a.replace(b'Lenovo Legion Go 2',b'ROG Xbox Ally X20 ');assert len(a)==len(data);return patch_wpf(a,ico,logo)
newfiles={11:patch_dll((payload/'Go2HDR.dll').read_bytes()),12:patch_icons(rename((payload/'Go2HDR.exe').read_bytes()),ico),10:rename((payload/'Go2HDR.deps.json').read_bytes())}
license_text=(P.Path(str(LICENSE)).read_text()+'\nX20HDR: unofficial modified build of Go2HDR 2.1.2.\nOriginal project: https://github.com/Rayekkk/Go2HDR\nOriginal WPF UI and runtime retained; X20 PQ profile and update behavior modified.\n').encode()
newfiles[13]=license_text.ljust((payload/'Go2HDR.pdb').stat().st_size,b' ')
for i,data in newfiles.items():
 q=i*89;off,n=S.unpack_from('<QQ',h1,q+16);assert len(data)==n;d[off:off+n]=data;h1[q+40:q+72]=H.sha256(data).digest();h1[q+88]&=~4
h0=rename(h0);h0=h0.replace('X20HDR.pdb'.encode('utf-16le'),'LICENSE.md'.encode('utf-16le'));h0=h0.replace('B3C7A1F2-94DE-4E58-A021-6D3F80C5E49A'.encode('utf-16le'),'98DD2842-E8A3-40D2-83C8-015020D0C389'.encode('utf-16le'));assert len(h0)==1550080
assert h0[127094:127102]==b"\x89PNG\r\n\x1a\n"
h0=h0[:127094]+pad_png(logo,1422970)+h0[127094+1422970:]

def frame(data):
 prop=b'\x5d\x00\x00\x20\x00';compressed=prop+lzma.compress(data,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=2**21,lc=3,lp=0,pb=2,preset=0)])
 pieces=b''.join(S.pack('<I',zlib.crc32(x))+x for p in range(0,len(compressed),4096) if (x:=compressed[p:p+4096]));header=S.pack('<QB',len(pieces),1);return S.pack('<I',zlib.crc32(header))+header+pieces
print('compressing payload',flush=True)
packed=lzma.compress(d,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA2,dict_size=2**20,preset=0,nice_len=16,depth=4)]);stream=b'zlb\x1a\x1c'+packed;print('packed',len(stream),flush=True)
for i in range(411):S.pack_into('<Q',h1,i*89+32,len(packed)+1)
assert 74496580==0x47fbe48-0xf0400-4
old0=0x47fbe48;oldh=0x47fbebd;oldtail=0x495fd24
new0=0xf0400+len(stream);headers=b[old0:oldh]+frame(h0)+frame(h1);newtail=new0+len(headers);delta=newtail-oldtail
prefix=bytearray(b[:0xf0400]);p=prefix.index(b'rDlPtS');assert zlib.crc32(prefix[p:p+60])==S.unpack_from('<I',prefix,p+60)[0]
S.pack_into('<Q',prefix,p+16,len(b)+delta);S.pack_into('<Q',prefix,p+24,oldtail+delta);S.pack_into('<Q',prefix,p+40,new0);S.pack_into('<I',prefix,p+60,zlib.crc32(prefix[p:p+60]));prefix=bytearray(patch_icons(rename(bytes(prefix)),ico))
pe=S.unpack_from('<I',prefix,60)[0];opt=pe+24;S.pack_into('<I',prefix,opt+64,0);assert S.unpack_from('<II',prefix,opt+96+4*8)==(0,0)
out=P.Path(str(OUTPUT));out.write_bytes(prefix+stream+headers+b[oldtail:]);print('output',out,len(out.read_bytes()),H.sha256(out.read_bytes()).hexdigest(),flush=True)
assert lzma.decompress(packed,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA2,dict_size=2**26)])==d
for i,x in newfiles.items():
 q=i*89;off,n=S.unpack_from('<QQ',h1,q+16);assert H.sha256(d[off:off+n]).digest()==h1[q+40:q+72]
print('verified new payload',flush=True)
