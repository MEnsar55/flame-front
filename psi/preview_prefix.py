"""CRC-verified members from an incomplete public ZIP; whole archive checksum not implied."""
from pathlib import Path
import argparse,io,json,struct,zlib
import numpy as np
from PIL import Image
from psi_prepare import read_b16,preprocess
from psi_empirical import row_profile

def partial_members(f):
    while True:
        h=f.read(30)
        if len(h)!=30 or h[:4]!=b'PK\x03\x04':return
        _,_,flags,method,_,_,crc,n,usize,l,x=struct.unpack('<IHHHHHIIIHH',h)
        name=f.read(l).decode('utf-8' if flags&2048 else 'cp437');f.read(x)
        if flags&8:
            if method!=8:return
            d=zlib.decompressobj(-15); out=bytearray(); count=0
            while not d.eof:
                b=f.read(65536)
                if not b:return
                out.extend(d.decompress(b)); count+=len(b)
                if len(out)>2_000_000:return
            unused=len(d.unused_data)
            if unused:f.seek(-unused,1)
            b=f.read(4)
            if b==b'PK\x07\x08': b=f.read(4)
            tail=f.read(8)
            if len(b)!=4 or len(tail)!=8:return
            crc=int.from_bytes(b,'little'); n,usize=struct.unpack('<II',tail)
            if n!=count-unused:return
            out=bytes(out)
        else:
            b=f.read(n)
            if len(b)!=n:return
            out=zlib.decompress(b,-15) if method==8 else b if method==0 else None
            if out is None:return
        if len(out)!=usize or zlib.crc32(out)!=crc:raise ValueError(f'CRC/size mismatch on {name}')
        yield name,out,f'{crc:08x}'

def main():
    p=argparse.ArgumentParser();p.add_argument('prefix');p.add_argument('means');p.add_argument('out');p.add_argument('--max-bytes',type=int,default=26*1024*1024)
    a=p.parse_args();res=Path(a.out);res.mkdir(parents=True,exist_ok=True)
    with np.load(a.means,allow_pickle=False) as m:bkg=m['EXP_01']
    h,w=bkg.shape; images=[]
    with open(a.prefix,'rb') as f:
        prefix=f.read(a.max_bytes)
    consumed=0
    with io.BytesIO(prefix) as f:
        for name,b,c in partial_members(f):
            consumed=f.tell()
            if name=='EXP_1_Plif/Plif.rec':
                (res/'EXP_01_Plif.rec').write_bytes(b)
            if name.startswith('EXP_1_Plif/') and name.lower().endswith('.b16'):
                images.append((name,read_b16(b,w,h),c))
            if len(images)==32:break
    if len(images)<8:raise ValueError(f'Only {len(images)} CRC-verified foregrounds; at least 8 required')
    gain,low=row_profile(a.astype(np.float32)-bkg for _,a,_ in images)
    audit=[]
    for k,(name,raw,crc) in enumerate(images):
        for variant,profile in [('background_only',np.ones(h)),('empirical_row_gain',gain)]:
            image,lo,hi=preprocess(raw,bkg,profile,[0,0,w,h]); out=f'{variant}_{Path(name).stem}.png'
            Image.fromarray(image).save(res/out)
            audit.append(dict(source_member=name,crc32=crc,variant=variant,range=[lo,hi],image=out,shape_hw=list(image.shape)))
    (res/'audit.json').write_text(json.dumps(dict(source_doi='10.5281/zenodo.19232160',source_archive_md5_verified=False,
        sample_count=len(images), source_prefix_bytes_consumed=consumed, source_prefix_limit=a.max_bytes, profile=gain.tolist(),low_support_rows=np.flatnonzero(low).tolist(),rows=audit),indent=2))
    print(f'{len(images)} actual CRC-verified source frames, {len(audit)} PNGs')
if __name__=='__main__':main()
