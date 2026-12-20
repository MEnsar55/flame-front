"""PSI DOI 10.5281/zenodo.19232160. The calibration profile and ROI must be supplied per run."""
import argparse,csv,hashlib,json,re,struct,zipfile
from pathlib import Path
import numpy as np
from PIL import Image

def read_b16(b,w,h):
    if len(b)<20 or b[:4]!=b'PCO-': raise ValueError('Not CamWare PCO B16')
    size,offset,x,y=struct.unpack_from('<4I',b,4)
    if (x,y)!=(w,h) or size!=len(b) or offset<20 or offset+2*w*h!=size:
        raise ValueError(f'Invalid B16 layout: {size,offset,x,y,len(b)}')
    return np.frombuffer(b,dtype='<i2',count=w*h,offset=offset).reshape(h,w)

def members(z,kind):
    out={}
    for p in z.namelist():
        m=re.fullmatch(rf'(?:.*/)?EXP_(\d+)_{kind}/{kind}_(\d+)\.b16',p,re.I)
        if m:
            run,frame=map(int,m.groups())
            if frame in out.setdefault(run,{}): raise ValueError(f'Duplicate frame {run,frame}')
            out[run][frame]=p
    return out

def background(z,frames,w,h):
    if not frames: raise ValueError('Missing background')
    total=np.zeros((h,w),dtype=np.float64)
    for frame in sorted(frames): total+=read_b16(z.read(frames[frame]),w,h)
    return (total/len(frames)).astype(np.float32)

def preprocess(raw,bkg,profile,roi):
    h,w=raw.shape
    if bkg.shape!=raw.shape or not np.isfinite(bkg).all(): raise ValueError('Invalid background')
    p=np.asarray(profile,dtype=np.float32)
    if p.shape!=(h,) or not np.isfinite(p).all() or np.any(p<=0): raise ValueError('Invalid vertical profile')
    x0,y0,x1,y1=roi
    if not (0<=x0<x1<=w and 0<=y0<y1<=h): raise ValueError('Invalid ROI')
    corrected=((raw.astype(np.float32)-bkg)/(p[:,None]/np.median(p)))[y0:y1,x0:x1]
    y=np.asarray(Image.fromarray(corrected).resize((512,256),Image.Resampling.BICUBIC))
    lo,hi=float(y.min()),float(y.max())
    result=np.zeros(y.shape,dtype=np.uint8) if lo==hi else np.clip(np.rint((y-lo)*255/(hi-lo)),0,255).astype(np.uint8)
    return result,lo,hi

def file_md5(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'md5').hexdigest()

def run(a):
    with open(a.conditions,newline='',encoding='utf-8-sig',errors='replace') as f:
        cases={int(r[0]):(tuple(map(int,r[1].split('x'))),float(r[6].replace(',','.'))) for r in list(csv.reader(f,delimiter=';'))[1:] if len(r)>=7 and r[0].strip().isdigit()}
    chosen={k:d for k,(d,h2) in cases.items() if h2>=80 and (not a.run or k in a.run)}
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if file_md5(a.background)!='c1995f7c26fcd4ba77a0f0f075a9470a':raise ValueError('BKG ZIP MD5 differs from Zenodo')
    with zipfile.ZipFile(a.background) as bz:
        bidx=members(bz,'Bkg')
        if a.audit:
            audit=[]
            for k,(w,h) in chosen.items():
                frames=bidx[k]; bg=background(bz,frames,w,h)
                audit.append(dict(run=k,width=w,height=h,frames=len(frames),mean_min=float(bg.min()),mean_max=float(bg.max())))
            (out/'background_audit.json').write_text(json.dumps(audit,indent=2))
            print(f'Background verified in {len(audit)} cases, {sum(v["frames"] for v in audit)} signed B16 frames')
            return
        if not a.raw or not a.calibration: raise ValueError('Provide verified PLIF ZIP and run-specific calibration JSON')
        if file_md5(a.raw)!='cc575dd110b4e8c7688504ee5c5bff03':raise ValueError('PLIF ZIP MD5 differs from Zenodo')
        cal=json.loads(Path(a.calibration).read_text())
        with zipfile.ZipFile(a.raw) as rz,(out/'manifest.csv').open('w',newline='') as mf:
            ridx=members(rz,'Plif'); writer=csv.writer(mf);writer.writerow(['run','frame','status','path','min','max','raw_member'])
            for k,(w,h) in chosen.items():
                c=cal[str(k)]; bg=background(bz,bidx[k],w,h)
                # Only physically verified frame correspondence may set this exclusion.
                excludes=set(c.get('verified_baseline_frames',[]))
                if excludes and not c.get('verified_baseline_evidence'): raise ValueError('Missing baseline exclusion evidence')
                profile=c['vertical_profile']; roi=c['roi_xyxy']
                for j,p in sorted(ridx[k].items()):
                    image,lo,hi=preprocess(read_b16(rz.read(p),w,h),bg,profile,roi)
                    split='excluded_verified_overlap' if j in excludes else 'unverified_overlap'
                    dest=out/split/f'EXP_{k:02d}'/f'Plif_{j:04d}.png';dest.parent.mkdir(parents=True,exist_ok=True)
                    Image.fromarray(image).save(dest)
                    writer.writerow([k,j,split,dest.relative_to(out),lo,hi,p])

def main():
    p=argparse.ArgumentParser(); p.add_argument('--conditions',required=True);p.add_argument('--background',required=True)
    p.add_argument('--raw');p.add_argument('--calibration');p.add_argument('--out',required=True)
    p.add_argument('--audit',action='store_true');p.add_argument('--run',type=int,action='append')
    run(p.parse_args())

if __name__=='__main__':main()
