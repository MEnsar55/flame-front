"""Reproduce Strässle et al. 2024 Table 6 with the authors' HDF5 and test split."""
import csv, json, zipfile, os
from pathlib import Path
os.environ.setdefault("TF_USE_LEGACY_KERAS","1")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS","2")
os.environ.setdefault("TF_NUM_INTEROP_THREADS","1")
import numpy as np
from PIL import Image
import tensorflow as tf

root = Path("Data_Models_Code")
def read(path):
    return np.asarray(Image.open(path).convert("L").resize((512,256),Image.Resampling.NEAREST))
with zipfile.ZipFile("supplement.zip") as z, open("baseline_splits.csv","w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["split","run","frame","path","crc32"])
    for info in z.infolist():
        p=Path(info.filename)
        if len(p.parts)!=6 or p.parts[2] not in {"train","val","test"} or p.parts[3]!="Raw" or p.suffix!=".png":
            continue
        frame=p.stem.rsplit("_",1)[1]
        w.writerow([p.parts[2],p.name.split("_",1)[0],int(frame),info.filename,f"{info.CRC:08x}"])
raws=sorted((root/"Data/test/Raw/test").glob("*.png"))
assert len(raws)==10, len(raws)
model=tf.keras.models.load_model(root/"Attention_UNet_VGG16.hdf5",compile=False)
results=[]
mask_dir=Path("baseline_masks")
mask_dir.mkdir(exist_ok=True)
for start in range(0,len(raws),10):
    ps=raws[start:start+10]
    x=np.asarray([read(p) for p in ps],dtype=np.float32)[...,None]/np.float32(255)
    x=(x-x.min())/(x.max()-x.min())
    prob=np.concatenate([model(frame[None],training=False).numpy()[...,1] for frame in x],axis=0)
    assert prob.shape==(len(ps),256,512) and np.isfinite(prob).all()
    for p,h in zip(ps,prob):
        y=read(root/"Data/test/HandLabel/test"/p.name.replace("_Raw_","_HandLabel_"))>0
        row=dict(file=p.name)
        for th in (.382,.5):
            pred=h>th
            if th == .382:
                Image.fromarray(pred.astype(np.uint8)*255).save(mask_dir / p.name.replace("_Raw_", "_Pred_"))
            tp=np.count_nonzero(y & pred)
            fp=np.count_nonzero(~y & pred)
            fn=np.count_nonzero(y & ~pred)
            tn=np.count_nonzero(~y & ~pred)
            fg=tp/(tp+fp+fn)
            bg=tn/(tn+fp+fn)
            row[f"miou_{th}"]=(fg+bg)/2
            row[f"fg_iou_{th}"]=fg
            row[f"dice_{th}"]=2*tp/(2*tp+fp+fn)
            row[f"precision_{th}"]=tp/(tp+fp)
            row[f"recall_{th}"]=tp/(tp+fn)
        results.append(row)
summary={"test_n":len(results),"tensorflow":tf.__version__,"paper_mean_iou":.735,
         "mean":{k:float(np.mean([r[k] for r in results])) for k in results[0] if k!="file"}}
Path("baseline_summary.json").write_text(json.dumps(summary,indent=2)+"\n")
with open("baseline_per_image.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=results[0])
    w.writeheader()
    w.writerows(results)
print(json.dumps(summary,indent=2))
