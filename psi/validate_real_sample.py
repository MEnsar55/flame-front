"""Optional real EXP01 sample test from a CRC-checked contiguous ZIP prefix.
Prefix does not establish the full archive MD5. Full release runs verify it.
"""
from pathlib import Path
import argparse
import io
import json
import numpy as np
from PIL import Image,ImageDraw
from psi_prepare import read_b16
from psi_empirical import row_profile
from preview_prefix import partial_members
from psi_geometry_v2 import square_geometry, corrected_frame, crop_boundary_qc, PRIMARY, CONTROL


def main():
    p=argparse.ArgumentParser()
    p.add_argument("prefix");p.add_argument("means");p.add_argument("out")
    args=p.parse_args()
    out=Path(args.out);out.mkdir(exist_ok=False,parents=True)
    with np.load(args.means,allow_pickle=False) as bg:
        background=bg["EXP_01"]
    h,w=background.shape
    geom=square_geometry(w,h,.2424)
    frames=[]
    with open(args.prefix,"rb") as f:
        for member,data,crc in partial_members(f):
            if member.startswith("EXP_1_Plif/") and member.lower().endswith(".b16"):
                frames.append((member,crc,read_b16(data,w,h)))
            if len(frames)==32:
                break
    assert len(frames)==32, f"Expected 32 CRC-checked frames; found {len(frames)}"
    samples=[raw.astype(np.float32)-background for _,_,raw in frames]
    gain,low=row_profile(samples)
    qc=crop_boundary_qc(samples,geom)
    checks=[]
    for i,(member,crc,raw) in enumerate(frames):
        for variant,profile in [(PRIMARY,gain),(CONTROL,np.ones(h))]:
            image,lo,hi=corrected_frame(raw,background,profile,geom)
            assert image.shape==(256,512) and image.dtype==np.uint8
            assert np.isfinite(lo) and np.isfinite(hi) and hi>lo and image.max()>image.min()
            name=f"{variant}_{i+1:04d}.png"
            Image.fromarray(image).save(out/name)
            with Image.open(out/name) as im:
                assert im.mode=="L" and im.size==(512,256)
                im.verify()
            checks.append(dict(member=member,source_crc32=crc,variant=variant,output=name,lo=lo,hi=hi))
    montage=Image.new("RGB",(1024,3*286),"#202020")
    dr=ImageDraw.Draw(montage)
    for row,i in enumerate((1,16,32)):
        for col,variant in enumerate((PRIMARY,CONTROL)):
            x=col*512;y=row*286
            dr.text((x+8,y+5),f"{variant} / sample {i}",fill="#FFFFFF")
            with Image.open(out/f"{variant}_{i:04d}.png") as im:
                montage.paste(im.convert("RGB"),(x,y+25))
    montage.save(out/"sample_comparison.png")
    info=dict(source_archive_md5_verified=False,source_sample_members_crc_verified=True,raw_frames=len(frames),
              png_count=len(checks),geometry=geom,profile_sample_scope="first 32 CRC-verified raw EXP01 frames; full release uses uniformly spaced 32 frames per run",
              low_support_rows=np.flatnonzero(low).tolist(),gain_min=float(gain.min()),gain_max=float(gain.max()),
              crop_boundary_qc=qc,checks=checks)
    (out/"sample_checks.json").write_text(json.dumps(info,indent=2))
    print({k:v for k,v in info.items() if k not in {"checks","crop_boundary_qc","low_support_rows"}})
    print("crop omitted signal, min/median/max:",*(qc[k] for k in ("omitted_positive_signal_fraction_min","omitted_positive_signal_fraction_median","omitted_positive_signal_fraction_max")))

if __name__=="__main__":
    main()
