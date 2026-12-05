import lzma,struct,pathlib
b=pathlib.Path(str(ORIGINAL)).read_bytes(); p=b.index(b'zlb\x1a')+4; prop=b[p]; d=(2|(prop&1))<<(prop//2+11); print('prop',prop,'dict',d)
z=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[{'id':lzma.FILTER_LZMA2,'dict_size':d}]); out=z.decompress(b[p+1:]);print('decoded',len(out),'eof',z.eof,'end',hex(len(b)-len(z.unused_data)));pathlib.Path(str(WORK/'solid.bin')).write_bytes(out)
for off in [0x47fbe48,0x47fbe48+64,0x47fbe48+64+9]:print(hex(off),b[off:off+100].hex(' '))
print(out[:100])
