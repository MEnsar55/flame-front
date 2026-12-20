"""Read only Plif.rec from a checksum-verified, complete PSI archive."""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('archive',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
if a.archive.suffix!='.zip': p.error('Only a complete .zip may be audited')
with a.archive.open('rb') as f:
    digest=hashlib.file_digest(f,'md5').hexdigest()
if digest!='cc575dd110b4e8c7688504ee5c5bff03': p.error('Archive does not match published Zenodo MD5')
runs={}
with zipfile.ZipFile(a.archive) as z:
    for name in z.namelist():
        m=re.search(r'(?:^|/)EXP_(\d+)_Plif/Plif\.rec$',name,re.I)
        if m:
            run=int(m[1])
            if run in runs: raise ValueError(f'duplicate metadata for run {run}')
            data=z.read(name)
            txt=data.decode('utf-8',errors='replace')
            obj={'member':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),
                 'possible_provenance_lines':[s.strip()[:240] for s in txt.splitlines()
                  if re.search(r'date|(?:creation )?time|serial|^\s*(?:x|y)\s*=|width|height|resolut|calibrat|roi|profile|sheet|\bFL\d+\b|acquisition|camera',s,re.I)][:60]}
            runs[run]=obj
a.output.write_text(json.dumps({'md5':digest,'record_count':len(runs),'records':dict(sorted(runs.items()))},indent=2)+'\n')
print('Verified PLIF metadata records:',len(runs))
