"""X20 measured screen brightness LUT and in-place WPF / PE resource patch.
Only for the original Go2HDR 2.1.2 PE layout verified by run.py.
"""
from pathlib import Path
import struct as S, zlib, csv, bisect
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[2] if '__file__' in globals() else None
ANCHORS=['5.6','14.64','30','55','91','139','202','281','377','494','634']
ANCHORS=list(map(Decimal,ANCHORS))
EXACT=[ANCHORS[min(i//10,9)]+(ANCHORS[min(i//10,9)+1]-ANCHORS[min(i//10,9)])*Decimal(i-min(i//10,9)*10)/10 for i in range(101)]
LUT=[int(v.quantize(Decimal('1'),rounding=ROUND_HALF_UP)) for v in EXACT]

def resources(b):
 u16=lambda p:S.unpack_from('<H',b,p)[0];u32=lambda p:S.unpack_from('<I',b,p)[0]
 pe=u32(60);op=pe+24;sh=op+u16(pe+20);secs=[]
 for i in range(u16(pe+6)):
  q=sh+i*40;secs.append((u32(q+12),u32(q+8),u32(q+20),u32(q+16)))
 def rva(x):
  for va,vs,raw,rs in secs:
   if va<=x<va+max(vs,rs):return raw+x-va
  raise ValueError(hex(x))
 base=rva(u32(op+(112 if u16(op)==0x20b else 96)+16))
 def walk(p,keys):
  for i in range(u16(p+12)+u16(p+14)):
   k,v=S.unpack_from('<II',b,p+16+8*i)
   if k>>31:
    a=base+(k&0x7fffffff);k=bytes(b[a+2:a+2+2*u16(a)]).decode('utf-16le')
   a=base+(v&0x7fffffff)
   if v>>31:yield from walk(a,keys+[k])
   else:
    o,n,cp,_=S.unpack_from('<IIII',b,a);yield keys+[k],a,rva(o),n
 return list(walk(base,[]))

def pad_png(png,size):
 assert png.endswith(b'\x00\x00\x00\x00IEND\xaeB`\x82')
 gap=size-len(png)
 if gap==0:return png
 assert gap>=12,(len(png),size)
 data=b'\0'*(gap-12); chunk=b'npAd'+data
 return png[:-12]+S.pack('>I',len(data))+chunk+S.pack('>I',zlib.crc32(chunk))+png[-12:]

def ico_entries(ico):
 return [(S.unpack_from('<BBBBHHII',ico,6+16*i),6+16*i) for i in range(S.unpack_from('<H',ico,4)[0])]

def patch_icons(data,ico):
 a=bytearray(data); entries=ico_entries(ico); imgs={e[0] or 256:ico[e[-1]:e[-1]+e[-2]] for e,_ in entries}
 count=0
 for k,_,o,n in resources(a):
  if k[0]!=3:continue
  assert a[o:o+8]==b'\x89PNG\r\n\x1a\n';w=S.unpack_from('>I',a,o+16)[0];a[o:o+n]=pad_png(imgs[w],n);count+=1
 assert count==10,count
 return bytes(a)

def patch_wpf(data,ico,logo):
 a=bytearray(patch_icons(data,ico)); oldico=118481;oldn=145732;oldpng=264218;oldpn=1422970
 assert S.unpack_from('<I',a,oldico-4)[0]==oldn and S.unpack_from('<I',a,oldpng-4)[0]==oldpn
 assert a[oldpng:oldpng+8]==b'\x89PNG\r\n\x1a\n'
 # Resource entries are offset indexed; shorter stream lengths leave unused space.
 # The original large logo allocation is in .text, and can hold relocated IL bodies.
 S.pack_into('<I',a,oldico-4,len(ico));a[oldico:oldico+oldn]=ico+b'\0'*(oldn-len(ico))
 S.pack_into('<I',a,oldpng-4,len(logo));a[oldpng:oldpng+oldpn]=logo+b'\0'*(oldpn-len(logo))
 cursor=(oldpng+len(logo)+3)&~3
 def relocate(row,code,maxstack=8):
  nonlocal cursor
  assert cursor+12+len(code)<oldpng+oldpn
  # Fat IL header with no locals, no exception handlers.
  body=S.pack('<HHII',0x3003,maxstack,len(code),0)+code
  a[cursor:cursor+len(body)]=body
  S.pack_into('<I',a,row,cursor-512+8192)
  cursor=(cursor+len(body)+3)&~3
 def switch_code(index,count,targets,blocks,tail=b''):
  # switch falls through to the first (default) block. Each index maps to a block.
  start=0; offsets=[]
  for block in blocks:offsets.append(start);start+=len(block)
  return index+b'\x45'+S.pack('<I',count)+b''.join(S.pack('<i',offsets[t]) for t in targets)+b''.join(blocks)+tail
 def intop(v):return b'\x20'+S.pack('<i',v)
 # Clamp outside [0,100] (original setting already clamped by application).
 # ldarg.0; ldc.i4.0; bge.s +6; ldc.i4 6; ret; ldarg.0; ldc.i4.s 100; ble.s +6; ldc.i4 634; ret; ldarg.0
 index=b'\x02\x16\x2f\x06'+intop(LUT[0])+b'\x2a'+b'\x02\x1f\x64\x31\x06'+intop(LUT[100])+b'\x2a\x02'
 blocks=[intop(v)+b'\x2a' for v in LUT]
 relocate(0xc734,switch_code(index,101,list(range(101)),blocks),2)
 call=b'\x28\x59\x01\x00\x06' # MethodDef 345 = 0x159
 # CurvePoint.Nits: same body length, no need relocation.
 off=0x6f54;old=bytes.fromhex('361f50022885010006691a5a582a');assert a[off:off+len(old)]==old
 new=b'\x02\x28\x83\x01\x00\x06\x69'+call+b'\x2a';assert len(new)==13;a[off+1:off+14]=new
 # Converter and tick text; preserve branch offsets and local slots.
 def replace_region(off,n,old,new):
  assert len(old)==len(new);v=bytes(a[off:off+n]);assert v.count(old)==1,(hex(off),old.hex());a[off:off+n]=v.replace(old,new)
 replace_region(0x77c8+12,64,bytes.fromhex('1f5006691a5a58'),b'\x06\x69'+call)
 # Linear physical-luminance graph, with 0,130,...650-nit labels.
 replace_region(0x206c+12,720,bytes.fromhex('1f5011081a5a58'),bytes.fromhex('11081f0d5a185b'))
 # ToCanvas: map SDR level to measured integer nits on a 0..650 linear axis.
 off=0x1538+12;body=bytes(a[off:off+88]);old=bytes.fromhex('036f850100062300000000000059405b');assert body.count(old)==1
 new=bytes.fromhex('036f800100066c')+b'\x23'+S.pack('<d',650.0)+b'\x5b' # actual get_Nits method 384=0x180
 relocate(0xb9f8,body.replace(old,new),5)
 # FromCanvas: inverse map physical nits to closest level; preserve X stack value.
 off=0x159c+12;body=bytes(a[off:off+151]);tail=bytes.fromhex('73ce00000a2a');assert body.endswith(tail)
 ystart=body.index(bytes.fromhex('0f0128cd00000a'));pre=body[:ystart];y=body[ystart:-len(tail)];assert y.count(b'\x23'+S.pack('<d',100.0))==2;y=y.replace(b'\x23'+S.pack('<d',100.0),b'\x23'+S.pack('<d',650.0))
 # Convert rounded nits to table index. Each switch arm leaves an SDR double, then returns tuple.
 targets=[min(range(101),key=lambda j:abs(EXACT[j]-i)) for i in range(651)]
 blocks=[intop(j)+b'\x6c'+tail for j in range(101)]
 relocate(0xba06,switch_code(pre+y+b'\x23'+S.pack('<d',0.5)+b'\x58\x69',651,targets,blocks),5)
 # Dashboard's initial and live readouts use screen brightness, not HDR level.
 replace_region(0x3080+12,289,bytes.fromhex("021f507d7c000004"),bytes.fromhex("021f067d7c000004"))
 replace_region(0x3080+12,289,bytes.fromhex('02027b7b00000428590100067d7c000004'),bytes.fromhex('02027b7a00000428590100067d7c000004'))
 replace_region(0x7a20+12,90,bytes.fromhex('28b30000062859010006'),bytes.fromhex('28b10000062859010006'))
 # Min/max range selectors use CurvePoint.Brightness.
 for off in [0x796e,0x7976]:
  replace_region(off,8,bytes.fromhex('036f850100062a'),bytes.fromhex('036f830100062a'))
 # The resource directory has fixed data offsets; relocate the edited BAML streams into
 # unused bytes of the original logo allocation, after the relocated IL methods.
 def edit_resource(ptr, entry, replacements):
  nonlocal cursor
  ds=0x1c90b
  assert S.unpack_from('<I',a,ptr)[0]+ds==entry and a[entry]==33
  n=S.unpack_from('<I',a,entry+1)[0]; content=bytes(a[entry+5:entry+5+n])
  for before,after in replacements:
   assert content.count(before)==1,(hex(entry),before,content.count(before))
   content=content.replace(before,after)
  new=b'\x21'+S.pack('<I',len(content))+content
  assert cursor+len(new)<oldpng+oldpn
  a[cursor:cursor+len(new)]=new; S.pack_into('<I',a,ptr,cursor-ds)
  cursor=(cursor+len(new)+3)&~3
 def prop(old,new,attr=b'\x92\xff'):
  def rec(text):
   t=text.encode('utf-8');assert len(t)+6<128
   return b'\x24'+bytes([len(t)+6])+attr+bytes([len(t)])+t+b'\x99\xfd'
  return rec(old),rec(new)
 # The original BAML's PropertyWithConverter record includes the variable record
 # length and BinaryReader string length. Change both, never overwrite following records.
 edit_resource(0x1c889,0x19d5ad,[
  prop('SDR White Level','HDR Content Brightness'),
  prop('Automatic SDR white level adjustment','Automatic HDR content brightness adjustment'),
  prop('Active SDR Curve','Screen Luminance Curve'),
  prop('nits = 80 + level × 4','X20 screen brightness LUT'),
  (b'\x02'+b'80',b'\x02'+b'06'),(b'\x03'+b'480',b'\x03'+b'634'),
 ])
 edit_resource(0x1c8c8,0x19e8b4,[
  prop('SDR Level','HDR Content Brightness'),
  prop('SDR Brightness Curve','HDR Content Brightness Curve'),
  prop('SDR Curve','HDR Curve',b'\x00\x00'),
  prop('% → SDR 0 (80 nits)','% → HDR 0'),
  prop('Map every brightness level to an SDR white level. Edit values in the table — the graph updates live.',
       'Edit HDR content brightness in the table. The graph shows estimated screen luminance.'),
  (b'\x2a\x10\x0a\x08SdrValue\x2b\x20\x16', b'\x2a\x10\x0c\x0aBrightness\x2b\x20\x16'),
 ])
 # Navigation content uses a different property ID.
 edit_resource(0x1c7c4,0x19be94,[prop('SDR Curve','HDR Curve',b'\xf2\xff')])
 # Remove three update UI siblings, retaining global BAML declarations.
 entry=0x19fbfc
 assert S.unpack_from('<I',a,0x1c907)[0]+0x1c90b==entry
 assert S.unpack_from('<I',a,entry+1)[0]==4370
 settings=bytes(a[entry+5:entry+5+4370])
 start,end=0xa07,0xeb2
 header=b'\x03\x82\xfd\x00'+prop('Updates','Updates')[0]
 assert settings[start:start+len(header)]==header
 assert settings[end:end+4]==b'\x03\x82\xfd\x00' and settings[end+9:end+14]==b'About'
 declarations=[]
 for offset,kind,identifier in [(0xc83,0x1d,3),(0xcbc,0x1f,7),(0xccb,0x1d,4),(0xd67,0x1f,8),(0xd85,0x1f,9),(0xd9d,0x1f,10),(0xdbb,0x1f,11),(0xdd2,0x1f,12),(0xdfe,0x1f,13),(0xe55,0x1f,14)]:
  assert settings[offset]==kind and S.unpack_from('<H',settings,offset+2)[0]==identifier
  declarations.append(settings[offset:offset+1+settings[offset+1]])
 version_binding=b'\x07\x92\xff\x03\xec\xff\x00\x2a\x10\x11\x0fAppVersionLabel\x2b\x04\x08'
 edit_resource(0x1c907,entry,[
  (settings[start:end],b''.join(declarations)),
  (version_binding,prop('v1.0','v1.0')[0]),
  prop('Automatic SDR brightness compensation for HDR displays','Automatic HDR content brightness compensation for HDR displays'),
 ])
 # Status message is a fixed-width #US heap entry; shorter text padded with spaces.
 def userstr(old,new):
  assert len(new)<=len(old),(old,new)
  before=old.encode('utf-16le');after=new.ljust(len(old)).encode('utf-16le')
  assert a.count(before)==1,(old,a.count(before));a[:]=a.replace(before,after)
 userstr('HDR is active — SDR white level is being adjusted automatically.','HDR is active — HDR content brightness auto-adjustment is on.')
 userstr('Export SDR Curve','Export HDR Curve');userstr('Import SDR Curve','Import HDR Curve')
 # Keep the WPF resource's long info text at the same size to preserve its record framing.
 old='HDR state is detected instantly via Windows display events. When HDR is active, screen brightness is read via WMI and mapped to the SDR white level using your custom curve.'
 new='HDR state is detected via Windows display events. Screen brightness is read via WMI and mapped to HDR content brightness using your custom curve.'
 before=old.encode();after=new.ljust(len(old)).encode()
 # Edit the relocated dashboard resource, not the dormant original copy.
 assert a.count(before)==2
 d=0x1c90b+S.unpack_from('<I',a,0x1c889)[0];n=S.unpack_from('<I',a,d+1)[0];replace_region(d+5,n,before,after)
 # Short tooltip fragment lives in #US. Keep its length and metadata unchanged.
 before='   SDR: '.encode('utf-16le');after='   HDR: '.encode('utf-16le')
 if a.count(before)==1:a[:]=a.replace(before,after)
 return bytes(a)
