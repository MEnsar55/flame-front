"""Recover CRC-checked complete members strictly within a trusted contiguous byte prefix."""
import argparse,csv,io,json,re,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from preview_prefix import partial_members
from psi_prepare import read_b16,preprocess
from psi_empirical import read_conditions,row_profile

def index_ranges(f,count):
    class Limited:
        def read(self,n):return f.read(max(0,min(n,count-f.tell())))
        def seek(self,n,whence=0):return f.seek(n,whence)
    lim=Limited()
    grouped={}
    gen=partial_members(lim)
    while True:
        offset=f.tell()
        try:name,b,crc=next(gen)
        except StopIteration:break
        m=re.fullmatch(r'EXP_(\d+)_Plif/Plif_(\d+)\.b16',name,re.I)
        if m:
            run,j=map(int,m.groups())
            dest=grouped.setdefault(run,{})
            if j in dest:raise ValueError('Duplicate frame')
            dest[j]=(offset,name,crc,len(b))
    return lim,grouped

def main():
    ap=argparse.ArgumentParser();ap.add_argument('raw');ap.add_argument('contiguous_bytes',type=int)
    ap.add_argument('means');ap.add_argument('conditions');ap.add_argument('out')
    a=ap.parse_args(); out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
    cases=read_conditions(a.conditions); records=[]
    with open(a.raw,'rb') as f,np.load(a.means,allow_pickle=False) as means,(out/'manifest.csv').open('w',newline='') as fcsv:
        if not 30<a.contiguous_bytes<=Path(a.raw).stat().st_size:raise ValueError('Invalid byte bound')
        bounded,runs=index_ranges(f,a.contiguous_bytes)
        wr=csv.writer(fcsv);wr.writerow(['run','frame','crc32','member','variant','min','max','output'])
        for run in sorted(set(runs)&set(cases)):
            case=cases[run];h,w=case['raw_shape_hw'];key=f'EXP_{run:02d}'; idx=runs[run]
            frames=sorted(idx); bg=means[key]; roi=[0,0,w,h]
            def read(j):
                off,name,crc,size=idx[j];f.seek(off)
                n,b,c=next(partial_members(bounded))
                if (n,c,len(b))!=(name,crc,size):raise ValueError('Member changed since indexing')
                return read_b16(b,w,h)
            sample=[frames[i] for i in np.unique(np.linspace(0,len(frames)-1,min(32,len(frames)),dtype=int))]
            variants={'background_only':np.ones(h)}
            d=dict(conditions=case,source_member_count=len(frames),first_frame=frames[0],last_frame=frames[-1])
            if len(sample)>=8:
                try:
                    gain,low=row_profile(read(j).astype(np.float32)-bg for j in sample)
                    variants['empirical_row_gain']=gain
                    d.update(profile=gain.tolist(),low_support_rows=np.flatnonzero(low).tolist(),profile_frames=sample)
                except ValueError as e:d['empirical_skipped']=str(e)
            else:d['empirical_skipped']='Fewer than eight CRC-verified frames'
            d['variant_counts']={k:len(frames) for k in variants}
            zname=f'{key}_prefix.zip'
            with zipfile.ZipFile(out/zname,'w',compression=zipfile.ZIP_STORED) as z:
                for j in frames:
                    raw=read(j);_,name,crc,_=idx[j]
                    for variant,p in variants.items():
                        image,lo,hi=preprocess(raw,bg,p,roi); member=f'{variant}/{j:04d}.png'
                        with io.BytesIO() as b:
                            Image.fromarray(image).save(b,format='PNG',compress_level=1)
                            z.writestr(member,b.getvalue())
                        wr.writerow([run,j,crc,name,variant,lo,hi,zname+'/'+member])
                z.writestr('profile.json',json.dumps(d,indent=2),compress_type=zipfile.ZIP_DEFLATED)
            print(f'{key}: {len(frames)} actual frames, {zname}',flush=True);records.append(dict(run=run,archive=zname,**d))
    (out/'audit.json').write_text(json.dumps(dict(source_doi='10.5281/zenodo.19232160',
        contiguous_bytes=a.contiguous_bytes,archive_md5_verified=False,records=records),indent=2))
if __name__=='__main__':main()
