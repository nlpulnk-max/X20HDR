from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from io import BytesIO
import struct as S
ROOT=Path(__file__).resolve().parents[2]
# Original, high-contrast geometric branding for the X20 fork.
N=768; im=Image.new('RGBA',(N,N),(0,0,0,0)); bg=Image.new('RGBA',(N,N)); p=bg.load()
for y in range(N):
 for x in range(N):
  t=(x+y)/(2*N);p[x,y]=(int(10+10*t),int(22+46*t),int(42+53*t),255)
mask=Image.new('L',(N,N));d=ImageDraw.Draw(mask);d.rounded_rectangle((13,13,N-14,N-14),radius=128,fill=255)
im.paste(bg,(0,0),mask);d=ImageDraw.Draw(im)
d.rounded_rectangle((24,24,N-25,N-25),radius=118,outline='#4D9EAF',width=8)
# Abstract luminous horizon / panel outline, distinct from original art.
d.line([(104,235),(104,139),(664,139),(664,235)],fill='#46E7D0',width=18,joint='curve')
d.line([(104,529),(104,624),(664,624),(664,529)],fill='#49A5FF',width=18,joint='curve')
f='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def centered(txt,y,size,color):
 ft=ImageFont.truetype(f,size);bb=d.textbbox((0,0),txt,font=ft);d.text(((N-(bb[2]-bb[0]))/2-bb[0],y-bb[1]),txt,font=ft,fill=color)
centered('X20',247,222,'#F4FDFF');centered('HDR',450,99,'#6EF1DD')
logo=im.resize((512,512),Image.Resampling.LANCZOS);logo.save(ROOT/'X20HDR.png',optimize=True)
# Generate PNG ICO frames; compact palette at tiny sizes to fit original PE slots.
sizes=[16,20,24,32,40,48,64,96,128,256];bounds=[850,1261,1712,2788,3975,5341,8563,16392,25942,78742];frames=[]
for n,limit in zip(sizes,bounds):
 pic=im.resize((n,n),Image.Resampling.LANCZOS)
 for colors in [None,128,96,64,48,32,24,16,12,8]:
  out=BytesIO();(pic if colors is None else pic.quantize(colors=colors,method=Image.Quantize.FASTOCTREE)).save(out,format='PNG',optimize=True);png=out.getvalue()
  if len(png)<=limit-12:break
 else:raise RuntimeError((n,len(png),limit))
 frames.append(png)
head=bytearray(S.pack('<HHH',0,1,len(sizes)));offset=6+16*len(sizes)
for n,png in zip(sizes,frames):
 head+=S.pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(png),offset);offset+=len(png)
(ROOT/'Assets'/'X20HDR.ico').write_bytes(head+b''.join(frames))
print('icon sizes',list(map(len,frames)), 'logo', (ROOT/'X20HDR.png').stat().st_size)
