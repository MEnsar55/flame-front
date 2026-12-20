from pathlib import Path
import csv
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
root=Path(__file__).parent
rawdir=root/'Data_Models_Code/Data/test/Raw/test'
gtdir=root/'Data_Models_Code/Data/test/HandLabel/test'
pred=root/'baseline_masks'
rows=list(csv.DictReader((root/'baseline_per_image.csv').open()))
sel=[rows[0],rows[4],rows[-1]]
fig,ax=plt.subplots(3,3,figsize=(14,9),layout='constrained')
for i,row in enumerate(sel):
 p=row['file']; im=np.asarray(Image.open(rawdir/p).convert('L'))
 gt=np.asarray(Image.open(gtdir/p.replace('_Raw_','_HandLabel_')).convert('L'))>0
 pr=np.asarray(Image.open(pred/p.replace('_Raw_','_Pred_')).convert('L'))>0
 for j,(arr,title) in enumerate([(im,'OH-PLIF'),(gt,'El etiketi'),(pr,'Attention U-Net (tahmin)')]):
  ax[i,j].imshow(arr,cmap='gray',vmin=0,vmax=255 if j==0 else 1)
  ax[i,j].axis('off');ax[i,j].set_title(title if i==0 else '')
 ax[i,0].text(.02,-.09,p,transform=ax[i,0].transAxes,fontsize=8)
 ax[i,2].text(.02,-.09,f"İki sınıf mIoU: {float(row['miou_0.382']):.3f} | Cephe IoU: {float(row['fg_iou_0.382']):.3f}",transform=ax[i,2].transAxes,fontsize=8)
fig.suptitle('2024 temel modelinin tekrarı | Resmî test seti (3/10)',fontsize=17)
fig.savefig(root/'Baseline_2024_test_onizleme.png',dpi=140)
