"""Screen FL vs EXP image matches, not a proof of non-overlap.
Input unscaled or background-corrected .npy stacks (N,H,W).
Use official PSI ZIP directly with --run/--conditions; no full extraction.
The leading axis is never assumed equivalent to FL frame index.
"""
import argparse, csv, sys, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

def feat(x):
    a=np.asarray(x,dtype=np.float32)
    a=gaussian_filter(a, .8)-gaussian_filter(a, 3)
    return a

def resized(a,w,h):
    return np.asarray(Image.fromarray(np.asarray(a,np.float32)).resize((w,h),Image.Resampling.BILINEAR))

def local_energy(im, shapes):
    # Summed area tables amortize mean/variance across all templates of a shape.
    s=np.pad(im.astype(np.float64).cumsum(0).cumsum(1),((1,0),(1,0)))
    q=np.pad((im.astype(np.float64)**2).cumsum(0).cumsum(1),((1,0),(1,0)))
    def rect(a,w,h): return a[h:,w:]-a[:-h,w:]-a[h:,:-w]+a[:-h,:-w]
    return {(w,h):np.asarray(np.sqrt(np.maximum(rect(q,w,h)-rect(s,w,h)**2/(w*h),1e-6)),dtype=np.float32) for w,h in shapes}

def template(a):
    z=a-a.mean()
    return z[::-1,::-1]/max(np.linalg.norm(z),1e-6)

def ncc(im,t,energy):
    return fftconvolve(im,t,mode="valid")/energy


p=argparse.ArgumentParser(description=__doc__)
p.add_argument('stack',type=Path)
p.add_argument('--run',type=int,help='PSI EXP identifier when reading an official ZIP')
p.add_argument('--conditions',type=Path,default=Path('../psi/Exp_conditions_database.csv'))
p.add_argument('--fl',required=True,choices=['FL144','FL174','FL218'])
p.add_argument('--output',type=Path,required=True)
p.add_argument('--indices',default='0:60',help='Python start:stop range on supplied stack')
p.add_argument('--controls',default='120:140',help='Different-frame control range; screened identically')
p.add_argument('--near-reference-ids',type=int,help='Screen PSI frame IDs within this distance of any FL reference suffix, plus controls')
p.add_argument('--scale-hint',help='Expected WxH template in 128 px view from documented pixel scales; restrict to ±15%% separately')
p.add_argument('--refs',type=Path,default=Path('Data_Models_Code/Data/All/Raw'))
args=p.parse_args()
if args.stack.suffix=='.zip':
    if args.run is None: p.error('--run is required for a PSI PLIF ZIP')
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'psi'))
    from psi_prepare import members, read_b16
    with args.conditions.open(encoding='utf-8',errors='replace') as f:
        dims={int(r[0]):tuple(map(int,r[1].split('x'))) for r in csv.reader(f,delimiter=';') if r and r[0].strip().isdigit()}
    w0,h0=dims[args.run]
    z=zipfile.ZipFile(args.stack)
    source=sorted(members(z,'Plif')[args.run].items())
    n=len(source)
    def read(i): return read_b16(z.read(source[i][1]),w0,h0)
    def label(i): return source[i][0]
elif args.stack.suffix=='.npy':
    frames=np.load(args.stack,mmap_mode='r',allow_pickle=False)
    if frames.ndim!=3: p.error('Expected N×H×W')
    n,h0,w0=frames.shape
    def read(i): return frames[i]
    def label(i): return i
else: p.error('Expected a .npy stack or official PLIF .zip')
sources=sorted(args.refs.glob(args.fl+'*.png'))
if len(sources)!=10: p.error('Expected 10 verified Springer reference PNGs')
refs=[np.asarray(Image.open(q),dtype=np.float32) for q in sources]
def indices(txt):
    a,b=map(int,txt.split(':'));return list(range(a,min(b,n)))
controls=set(indices(args.controls))
if args.near_reference_ids is not None:
    refs_ids=[int(q.stem.rsplit('_',1)[1]) for q in sources]
    ids=sorted(set(i for i in range(n) if min(abs(label(i)-r) for r in refs_ids)<=args.near_reference_ids)|controls)
else:
    ids=list(dict.fromkeys(indices(args.indices)+indices(args.controls)))
if not ids: p.error('Requested image indices absent')
w=128; h=round(h0*w/w0)
dims=[(tw,th) for tw in range(40,w+1,8) for th in range(16,h+1,6) if 1.5<=tw/th<=2.65]
if args.scale_hint:
    ew,eh=map(float,args.scale_hint.split('x'))
    dims=[(tw,th) for tw,th in dims if abs(tw-ew)<=.15*ew and abs(th-eh)<=.15*eh]
    if not dims: p.error('No geometry grid points within scale hint')
# Include non-isotropic templates to allow author crop-to-output resize.
templates=[[(tw,th,template(feat(resized(ref,tw,th)))) for tw,th in dims] for ref in refs]
tops=[[] for _ in refs]
for i in ids:
    im=feat(resized(read(i),w,h))
    views=[im,im[:,::-1],im[::-1,:],im[::-1,::-1]]
    candidates=[None]*len(refs)
    for k,v in enumerate(views):
        e=local_energy(v,dims)
        for j,tt in enumerate(templates):
            for tw,th,t in tt:
                m=ncc(v,t,e[tw,th])
                y,x=np.unravel_index(m.argmax(),m.shape)
                score=float(np.clip(m[y,x],-1,1))
                if candidates[j] is None or score>candidates[j][0]:
                    candidates[j]=(score,i,k,int(x),int(y),tw,th)
    for j,item in enumerate(candidates):tops[j].append(item)
with args.output.open('w',newline='') as f:
    wr=csv.writer(f)
    wr.writerow(['springer_png','rank','edge_ncc','stack_position','source_frame','flip_mask','x','y','w','h','is_control'])
    for q,rows in zip(sources,tops):
        for rank,(score,i,k,x,y,tw,th) in enumerate(sorted(rows,reverse=True),1):
            wr.writerow([q.name,rank,score,i,label(i),k,x,y,tw,th,i in controls])
print('Candidate scores only: confirm reciprocal uniqueness, consistent geometry, and manual overlays; unmatched is unresolved.')
