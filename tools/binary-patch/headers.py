from pathlib import Path
import struct,zlib,lzma
b=Path(str(ORIGINAL)).read_bytes();p=0x47fbebd
for k in range(2):
 crc,n,comp=struct.unpack_from('<IQB',b,p);print('header',k,hex(p),n,comp); p+=13;end=p+n; data=bytearray()
 while p<end:
  c=struct.unpack_from('<I',b,p)[0];x=b[p+4:min(p+4+4096,end)];assert zlib.crc32(x)==c,(hex(p),len(x));data+=x;p+=4+len(x)
 print('compressed',len(data),data[:10].hex());prop,ds=struct.unpack_from('<BI',data);lc=prop%9;lp=prop//9%5;pb=prop//45
 z=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=ds,lc=lc,lp=lp,pb=pb)]);out=z.decompress(data[5:]);print('out',len(out),z.eof,hex(p));Path(str(WORK/f'h{k}.bin')).write_bytes(out)
