# Faz 1 / Adım 1: 2024 temel modelinin tekrarı

Strässle, Faldella ve Doll (2024), https://doi.org/10.1007/s00348-024-03814-z .
Makale ekindeki değişiklik yapılmamış Attention U-Net VGG16 HDF5 ağı kullanıldı; yeniden eğitim yapılmadı. Resmî bölümler: 40 eğitim, 10 doğrulama, 10 test. Asıl görüntü/maskeler ve ağı [Springer ek arşivinden](https://static-content.springer.com/esm/art:10.1007%2Fs00348-024-03814-z/MediaObjects/348_2024_3814_MOESM2_ESM.zip) indirin; arşivi supplement.zip olarak kaydedin. Arşivdeki Demo_Script.ipynb ön işlemine uygun gri ton, 512×256 boyut ve test grubu başına MinMax ölçekleme kullanılır. Pozitif sınıf, modelin ikinci çıkış kanalıdır. Makale Tablo 6 eşiği 0,382 (test setinde en iyi sonucu göstermek için seçilmiş); ileri bağımsız testlerde yeniden ayarlanmamalı.

Python 3.12 ve CPU kullanan örnek (Linux):
~~~bash
unzip -o supplement.zip '*/Attention_UNet_VGG16.hdf5' '*/Data/test/*'
python -m venv .venv
.venv/bin/python -m pip install tensorflow-cpu==2.16.2 pillow==13.0.0
.venv/bin/python -m pip install --no-deps tf-keras==2.16.0
.venv/bin/python baseline_eval.py
~~~

Çıktılar: eşik 0,382 ile 10 tahmin maskesi, kare başına metrikler, özet JSON ve sızıntı kontrolü için bölümlere ayrılmış 60 karelik kaynak dizini. 0,735 makalenin arka plan ve alev cephesi sınıflarını eşit ağırlıkla ortalayan MeanIoU metriğidir, yalnız alev cephesinin IoU değeri değildir.

Windows PowerShell (arşiv baseline klasöründe):

~~~powershell
Expand-Archive -Path .\supplement.zip -DestinationPath . -Force
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install tensorflow-cpu==2.16.2 pillow==13.0.0
.\.venv\Scripts\python.exe -m pip install --no-deps tf-keras==2.16.0
.\.venv\Scripts\python.exe baseline_eval.py
~~~

Önizleme için `matplotlib` yükleyip `python make_baseline_preview.py` çalıştırın. Kaynak ve etiketler yazarların makale ekindendir; görsel karşılaştırma bu çalışma sırasında hesaplanan tahminleri kullanır (Strässle vd., 2024, DOI yukarıda).
