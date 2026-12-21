"""Known-registration QA using three distinct official PNGs, not PSI data."""
from pathlib import Path
import csv
import subprocess
import sys
from tempfile import TemporaryDirectory
from PIL import Image
import numpy as np

import os
os.chdir(Path(__file__).resolve().parent)
ps=sorted(Path('Data_Models_Code/Data/All/Raw').glob('FL144*.png'))
if len(ps)<6:
    raise SystemExit('Original Springer supplementary PNGs are required; extract Data_Models_Code/Data/All/Raw/ into overlap/ as described in OVERLAP_TR.md.')
rng=np.random.default_rng(901)
stack=rng.normal(20,.4,(3,64,128)).astype('float32')
for i,j in enumerate((2,0,5)):
    patch=np.asarray(Image.open(ps[j]).convert('L').resize((80,40),Image.Resampling.BICUBIC),dtype='float32')
    stack[i,10:50,20:100]+=patch*np.linspace(.82,1.18,40)[:,None]
with TemporaryDirectory() as wd:
    f=Path(wd)/'input.npy'
    np.save(f,stack)
    subprocess.run([sys.executable,'candidate_check.py',str(f),'--fl','FL144',
                    '--indices','0:3','--controls','3:3','--output','planted_test_scores.csv'],check=True)
with open('planted_test_scores.csv') as f: rows=list(csv.DictReader(f))
for i,j in enumerate((2,0,5)):
    row=next(r for r in rows if r['springer_png']==ps[j].name and r['rank']=='1')
    assert [int(row[k]) for k in ('stack_position','flip_mask','x','y','w','h')]==[i,0,20,10,80,40],row
    print(ps[j].name, 'correct target and exact planted geometry, NCC=',row['edge_ncc'])
