"""Exploratory raw-derived PSI normalization, not recovered 2024 optical calibration."""
import argparse,csv,io,json,re,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from psi_prepare import file_md5,members,read_b16,preprocess

def row_profile(samples):
    """Median of frame-wise row q90 signals, robust smoothing and low-support flags."""
    row=np.median(np.asarray([np.quantile(a,.90,axis=1) for a in samples]),axis=0)
    row=np.maximum(row,0)
    if len(row)<17 or not np.isfinite(row).all(): raise ValueError('Invalid row evidence')
    smooth=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(row,(8,8),mode='edge'),17),axis=1)
    ref=float(np.median(smooth))
    if ref<=0: raise ValueError('No positive median fluorescence; empirical correction refused')
    low=smooth<.20*ref
    if np.mean(low)>.4: raise ValueError('Insufficient illuminated rows; empirical correction refused')
    relative=smooth/ref
    strength=np.clip((relative-.20)/.25,0,1)
    gain=1+strength*(np.clip(relative,.20,5.0)-1)
    gain[low]=1.0
    return gain,low

def read_conditions(path):
    dec=lambda v:float(v.strip().replace(',','.'))
    cases={}
    with open(path,newline='',encoding='utf-8-sig',errors='replace') as f:
        for row in list(csv.reader(f,delimiter=';'))[1:]:
            if len(row)<8 or not row[0].strip().isdigit() or dec(row[6])<80:continue
            w,h=map(int,row[1].split('x'))
            pitch=re.search(r'cal\s*=\s*([0-9.,]+)',row[7])
            native=dec(pitch[1]) if pitch else None
            cases[int(row[0])]=dict(raw_shape_hw=[h,w],h2_pct_vol=dec(row[6]),pressure_bar=dec(row[2]),
                preheat_C=dec(row[3]),velocity_m_s=dec(row[4]),equivalence_ratio=dec(row[5]),
                nominal_raw_mm_per_pixel=native,
                nominal_output_mm_per_pixel_xy=[native*w/512,native*h/256] if native else None)
    return cases

def validated_stage(stage,run,frames,lookup,raw_zip,conditions):
    artifact=stage/f'EXP_{run:02d}.zip'
    if not artifact.is_file() or not (stage/'manifest.csv').is_file():return None
    try:
        with zipfile.ZipFile(artifact) as z:
            meta=json.loads(z.read('profile.json'))
            expected={str(j):[lookup[j],f'{raw_zip.getinfo(lookup[j]).CRC:08x}'] for j in frames}
            if meta.get('conditions')!=conditions or meta.get('source_members')!=expected:return None
            counts=meta['variant_counts']
            if 'background_only' not in counts or any(n!=len(frames) for n in counts.values()):return None
            required={f'{variant}/{j:04d}.png' for variant in counts for j in frames}
            if set(z.namelist())!=required|{'profile.json'} or len(z.namelist())!=len(required)+1:return None
            if z.testzip() is not None:return None
        with (stage/'manifest.csv').open(newline='') as f:
            rows=[r for r in csv.DictReader(f) if r['run']==str(run)]
        rowkeys=set()
        qc={variant:[float('inf'),float('-inf'),0] for variant in counts}
        for r in rows:
            j=r['frame'];v=r['variant'];key=f'{v}/{int(j):04d}.png'
            if key in rowkeys or key not in required or expected.get(j)!=[r['member'],r['crc32']]:return None
            rowkeys.add(key)
            lo,hi=float(r['min']),float(r['max'])
            if not np.isfinite(lo) or not np.isfinite(hi) or hi<lo:return None
            t=qc[v];t[0]=min(t[0],lo);t[1]=max(t[1],hi);t[2]+=int(lo==hi)
        if rowkeys!=required:return None
        return artifact,meta,rows,qc
    except (KeyError,ValueError,OSError,zipfile.BadZipFile):return None

def main():
    p=argparse.ArgumentParser()
    p.add_argument('raw');p.add_argument('means');p.add_argument('conditions');p.add_argument('out')
    p.add_argument('--frames-per-run',type=int,default=0,help='0 means all frames, otherwise uniformly sampled')
    p.add_argument('--run',action='append',type=int); p.add_argument('--jobs',type=int,default=4); a=p.parse_args()
    if not 1<=a.jobs<=8: p.error('--jobs must be in 1..8')
    if a.frames_per_run<0: p.error('--frames-per-run must be >=0')
    if file_md5(a.raw)!='cc575dd110b4e8c7688504ee5c5bff03':raise ValueError('PLIF ZIP MD5 differs from Zenodo')
    cases=read_conditions(a.conditions)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if a.run and not set(a.run)<=set(cases):raise ValueError('Requested run absent or H2 below 80%')
    with zipfile.ZipFile(a.raw) as z,np.load(a.means,allow_pickle=False) as bg,(out/'manifest.csv').open('w',newline='') as m:
        writer=csv.writer(m);writer.writerow(['run','frame','source_b16','variant','min','max','output','overlap'])
        idx=members(z,'Plif')
        audit=[]
        for k in sorted(set(a.run or cases)):
            h,w=cases[k]['raw_shape_hw']; name=f'EXP_{k:02d}';bkg=bg[name]
            frames=sorted(idx[k]);roi=[0,0,w,h] # Don't guess physical crop; resize full camera field.
            staged=(validated_stage(Path(a.raw).parent/'processed_stage',k,frames,idx[k],z,cases[k])
                    if not a.frames_per_run else None)
            if staged:
                artifact,meta,rows,qc=staged
                target=out/artifact.name;artifact.replace(target)
                for r in rows:
                    writer.writerow([k,r['frame'],r['member'],r['variant'],r['min'],r['max'],r['output'],'unverified_at_frame_level'])
                meta.pop('source_members',None)
                audit.append(dict(run=k,h2_eligible=True,archive=target.name,bytes=target.stat().st_size,
                    shape_hw=[256,512],source_frames=len(frames),processed_frames=len(frames),
                    staged_source_members_verified=True,qc_pre_min_max_constant_count=qc,**meta))
                m.flush()
                (out/'audit.json').write_text(json.dumps(audit,indent=2))
                print(f'{name}: {len(frames)}/{len(frames)} staged frame outputs verified against final ZIP',flush=True)
                continue
            sample_indices=np.unique(np.linspace(0,len(frames)-1,min(32,len(frames)),dtype=int))
            sample_frames=[frames[j] for j in sample_indices]
            def read(j): return read_b16(z.read(idx[k][j]),w,h)
            try:
                gain,low=row_profile(read(j).astype(np.float32)-bkg for j in sample_frames)
                variants={'background_only':np.ones(h),'empirical_row_gain':gain}
                metadata=dict(gain=gain.tolist(),low_support_rows=np.flatnonzero(low).tolist(),profile_frames=sample_frames,roi_xyxy=roi)
            except ValueError as e:
                variants={'background_only':np.ones(h)}
                metadata=dict(empirical_skipped=str(e),roi_xyxy=roi,profile_frames=sample_frames)
            full_count=len(frames)
            if a.frames_per_run:
                frames=[frames[j] for j in np.unique(np.linspace(0,len(frames)-1,min(a.frames_per_run,len(frames)),dtype=int))]
            metadata.update(conditions=cases[k],source_frames=full_count,processed_frames=len(frames),variant_counts={v:len(frames) for v in variants})
            extrema={v:[float('inf'),float('-inf'),0] for v in variants}
            dz=out/f'{name}.zip'
            def encode_frame(j):
                raw=read(j)
                entries=[]
                for variant,profile in variants.items():
                    image,lo,hi=preprocess(raw,bkg,profile,roi)
                    member=f'{variant}/{j:04d}.png'
                    with io.BytesIO() as buf:
                        Image.fromarray(image).save(buf,format='PNG',compress_level=6)
                        entries.append((variant,member,lo,hi,buf.getvalue()))
                return j,entries
            with zipfile.ZipFile(dz,'w',compression=zipfile.ZIP_STORED) as dst, ThreadPoolExecutor(max_workers=a.jobs) as pool:
                window=max(8,4*a.jobs)
                for offset in range(0,len(frames),window):
                    for j,entries in pool.map(encode_frame,frames[offset:offset+window]):
                        for variant,member,lo,hi,data in entries:
                            ex=extrema[variant];ex[0]=min(ex[0],lo);ex[1]=max(ex[1],hi);ex[2]+=int(lo==hi)
                            dst.writestr(member,data)
                            writer.writerow([k,j,idx[k][j],variant,lo,hi,dz.name+'/'+member,'unverified_at_frame_level'])
                metadata['qc_pre_min_max_constant_count']=extrema
                dst.writestr('profile.json',json.dumps(metadata,indent=2),compress_type=zipfile.ZIP_DEFLATED)
            audit.append(dict(run=k,h2_eligible=True,archive=dz.name,bytes=dz.stat().st_size,
                              shape_hw=[256,512],**metadata))
            m.flush()
            (out/'audit.json').write_text(json.dumps(audit,indent=2))
            print(f'{name}: {len(frames)}/{full_count} frames; {list(variants)}; {dz.stat().st_size/1e6:.1f} MB',flush=True)
if __name__=='__main__':main()
