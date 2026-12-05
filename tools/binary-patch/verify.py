import struct as S, pathlib as P, hashlib as H, zlib, lzma, re, collections, json
f=P.Path(str(OUTPUT));b=f.read_bytes();p=b.index(b'rDlPtS');assert S.unpack_from('<Q',b,p+16)[0]==len(b);assert zlib.crc32(b[p:p+60])==S.unpack_from('<I',b,p+60)[0];e=S.unpack_from('<Q',b,p+24)[0];h=S.unpack_from('<Q',b,p+40)[0];s=S.unpack_from('<Q',b,p+48)[0];assert b[s:s+5]==b'zlb\x1a\x1c';d=lzma.decompress(b[s+5:h],format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA2,dict_size=2**26)]);p=h+117;headers=[]
for _ in range(2):
 crc,n,comp=S.unpack_from('<IQB',b,p);assert zlib.crc32(b[p+4:p+13])==crc and comp==1;p+=13;end=p+n;a=bytearray()
 while p<end:
  c=S.unpack_from('<I',b,p)[0];x=b[p+4:min(p+4100,end)];assert zlib.crc32(x)==c;a+=x;p+=4+len(x)
 headers.append(lzma.decompress(a[5:],format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=2**21,lc=3,lp=0,pb=2)]))
assert p==e;h0,h1=headers;assert len(h1)==411*89;old=(P.Path(str(WORK/'h1.bin'))).read_bytes();original=(P.Path(str(WORK/'solid.bin'))).read_bytes();changed=[]
for i in range(411):
 q=i*89;o,n,c=S.unpack_from('<QQQ',h1,q+16);assert c==h-s-4;rec=h1[q:q+89];before=old[q:q+89]
 if d[o:o+n]==original[o:o+n]:assert rec[40:72]==before[40:72];continue
 assert H.sha256(d[o:o+n]).digest()==rec[40:72];assert rec[88]&4==0;changed.append(i)
assert changed==[10,11,12,13]
o,n=S.unpack_from('<QQ',h1,11*89+16);dll=d[o:o+n];o,n=S.unpack_from('<QQ',h1,12*89+16);exe=d[o:o+n];assert b'X20HDR.dll' in exe and b'Go2HDR.dll' not in exe
p=0x7090+12;assert dll[p:p+7]==bytes.fromhex('1f3d8d2700001b');p+=7;curve=[]
for i in range(61):
 assert dll[p]==0x25;p+=1
 if i<=8:assert dll[p]==0x16+i;p+=1
 else:assert dll[p:p+2]==bytes([0x1f,i]);p+=2
 assert dll[p]==0x1f and dll[p+2]==0x1f and dll[p+4]==0x6c;curve.append((dll[p+1],dll[p+3]));p+=5;assert dll[p:p+10]==bytes.fromhex('737f01000aa42700001b');p+=10
import csv
expected=[(int(x['Windows brightness']),int(x['HDR content brightness'])) for x in csv.DictReader(open(str(PROFILE)))];assert curve==expected
print('PASS: loader size/offsets/CRC; compressed headers; 411 payload records; 407 byte-identical encoded payload records; 4 new file hashes; 61 exact curve points; apphost binding.')
print('sha256',H.sha256(b).hexdigest());print('settings path / mutex',b'X\x002\x000\x00H\x00D\x00R\x00' in dll)
for x in ['X20HDR.exe','X20HDR.dll','X20HDR.deps.json','X20HDR.runtimeconfig.json','LICENSE.md','98DD2842-E8A3-40D2-83C8-015020D0C389']:
 assert x.encode('utf-16le') in h0,x
print('PASS: renamed installer paths and unique AppId')
# Verify all new luminance entries and resource images in installer and installed app.
import sys
sys.path.insert(0,str(P.Path(__file__).resolve().parent))
from luminance import LUT, EXACT, resources, ico_entries, pad_png
assets=P.Path(__file__).resolve().parents[2];ico=(assets/'Assets/X20HDR.ico').read_bytes();logo=(assets/'X20HDR.png').read_bytes()
imgs={x[0] or 256:ico[x[-1]:x[-1]+x[-2]] for x,_ in ico_entries(ico)}
for file in [b,dll,exe]:
 count=0
 for k,_,o,n in resources(file):
  if k[0]==3:
   w=S.unpack_from('>I',file,o+16)[0];assert file[o:o+n]==pad_png(imgs[w],n);count+=1
 assert count==10
assert h0[127094:127094+1422970]==pad_png(logo,1422970)
assert dll[118481:118481+len(ico)]==ico and S.unpack_from('<I',dll,118477)[0]==len(ico)
assert dll[264218:264218+len(logo)]==logo and S.unpack_from('<I',dll,264214)[0]==len(logo)
for row in [0xc734,0xb9f8,0xba06]:
 p=S.unpack_from('<I',dll,row)[0]-8192+512
 assert 264218+len(logo)<=p<264218+1422970
 flags,stack,sz,locals=S.unpack_from('<HHII',dll,p);assert flags==0x3003 and locals==0
 if row==0xc734:
  code=dll[p+12:p+12+sz];sw=code.index(b'\x45'+S.pack('<I',101));offset=sw+5+404
  for i,n in enumerate(LUT):
   target=offset+S.unpack_from('<i',code,sw+5+i*4)[0]
   assert code[target:target+6]==b'\x20'+S.pack('<i',n)+b'\x2a'
 if row==0xba06:
  code=dll[p+12:p+12+sz];sw=code.index(b'\x45'+S.pack('<I',651));offset=sw+5+651*4
  for i in range(651):
   target=offset+S.unpack_from('<i',code,sw+5+i*4)[0];level=min(range(101),key=lambda j:abs(EXACT[j]-i))
   assert code[target:target+12]==b'\x20'+S.pack('<i',level)+b'\x6c\x73\xce\x00\x00\x0a\x2a'
# Verify dashboard constructor and brightness-event method use screen brightness.
assert bytes.fromhex('02027b7a00000428590100067d7c000004') in dll[0x3080+12:0x3080+12+289]
assert bytes.fromhex('28b10000062859010006') in dll[0x7a20+12:0x7a20+12+90]
assert dll[0x6f54+1:0x6f54+14]==bytes.fromhex('0228830100066928590100062a')
for off in [0x796e,0x7976]:assert dll[off+1:off+8]==bytes.fromhex('036f830100062a')
def get_baml(ptr):
 entry=0x1c90b+S.unpack_from('<I',dll,ptr)[0]
 assert dll[entry]==33
 n=S.unpack_from('<I',dll,entry+1)[0]
 return dll[entry+5:entry+5+n]
dashboard=get_baml(0x1c889);table=get_baml(0x1c8c8);nav=get_baml(0x1c7c4)
assert b'HDR Content Brightness' in dashboard and b'SDR White Level' not in dashboard
assert b'Screen Luminance Curve' in dashboard and b'X20 screen brightness LUT' in dashboard
assert b'HDR Content Brightness' in table and b'\x2a\x10\x0c\x0aBrightness\x2b\x20\x16' in table
assert b'HDR Curve' in nav and b'SDR Curve' not in nav
assert LUT[40]==91 and LUT[75]==329 and LUT[89]==482 and LUT[90]==494 and LUT[100]==634
assert EXACT[89]==__import__('decimal').Decimal('482.3')
print('PASS: screen-brightness IL input in constructor, event handler, curve points, min/max; active BAML records and table binding; anchors 40=91, 75=329, 89=482.3, 100=634; all icons preserved.')

settings_baml=get_baml(0x1c907)
for label in [b'Check for updates on startup',b'Software Updates',b'Check for Updates',b'CheckUpdatesOnStartup',b'CheckForUpdatesCommand',b'AppVersionLabel']:
 assert label not in settings_baml,label
for label in [b'Start with Windows',b'Minimize to Tray',b'Start Minimized',b'About',b'v1.0',b'Automatic HDR content brightness compensation for HDR displays']:
 assert label in settings_baml,label
assert b'\x24\x0a\x92\xff\x04v1.0\x99\xfd' in settings_baml
print('PASS: Settings update siblings removed; global BAML declarations retained; About literal v1.0; other behavior controls retained.')
