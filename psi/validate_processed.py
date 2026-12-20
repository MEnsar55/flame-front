"""Validate all processed PSI archives against their per-image manifest."""
import argparse,csv,io,json,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from PIL import Image

def main():
    p=argparse.ArgumentParser();p.add_argument('out');a=p.parse_args();root=Path(a.out)
    audit=json.loads((root/'audit.json').read_text());by=defaultdict(list)
    with (root/'manifest.csv').open(newline='') as f:
        for r in csv.DictReader(f):by[int(r['run'])].append(r)
    if len(audit)!=34 or len(by)!=34 or 17 in by:raise ValueError('Expected all 34 eligible conditions')
    per=[]
    for run in audit:
        k=run['run']; names={}; variants=Counter();constant=Counter()
        for r in by[k]:
            archive,member=r['output'].split('/',1)
            if archive!=run['archive'] or member in names:raise ValueError('Wrong or duplicate manifest path')
            names[member]=r; variants[r['status'] if 'status' in r else member.split('/')[0]]+=1
            if float(r['min'])==float(r['max']):constant[member.split('/')[0]]+=1
        if dict(variants)!=run['variant_counts']:raise ValueError(f'Variant count mismatch for {k}')
        with zipfile.ZipFile(root/run['archive']) as z:
            all_names=z.namelist()
            if len(all_names)!=len(names)+1 or set(all_names)!=set(names)|{'profile.json'}:raise ValueError(f'Member list mismatch for {k}')
            z.read('profile.json')
            for name in names:
                im=Image.open(io.BytesIO(z.read(name)))
                if im.mode!='L' or im.size!=(512,256) or im.format!='PNG':raise ValueError(f'Invalid PNG {name}')
                im.verify()
        per.append(dict(experiment=k,frames=run['processed_frames'],variants=dict(variants),constant=dict(constant)))
        print(f'EXP_{k:02d}: {len(names)} valid PNGs',flush=True)
    qc=dict(experiments=len(per),raw_frame_count=sum(r['frames'] for r in per),
        png_count=sum(sum(r['variants'].values()) for r in per),all_png_crc_mode_size_ok=True,per_condition=per)
    (root/'quality_checks.json').write_text(json.dumps(qc,indent=2))
    print({k:v for k,v in qc.items() if k!='per_condition'})
if __name__=='__main__':main()
