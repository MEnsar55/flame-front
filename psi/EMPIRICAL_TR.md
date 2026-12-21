# Arşiv: v1 isteğe bağlı PSI görsel denemesi (ampirik)

**Bu belge eski v1 yöntemini anlatır. Eğrilik hesabı için [geometrisi düzeltilmiş v2 yöntemini](GEOMETRY_V2.md) ve [v2 Release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2) dosyalarını kullanın.**

2024 çalışmasının kalibrasyon profili ve özgün ROI'si yayımlanan girdilerden çıkarılamadı. Bu nedenle önceki doğrulanmış kalibrasyon boru hattı değişmedi. Yeni komut, gerçek ham PLIF arşivi mevcut olduğunda yalnızca keşif için, bütün görüş alanını koruyarak 512×256 boyuta dönüştürür; ayrı **arka plan çıkarılmış** ve **ampirik satır kazancıyla düzeltilmiş** dosyaları yazar. Ampirik profil her deneyden eşit aralıklarla seçilen en çok 32 karenin, arka plan çıkarıldıktan sonraki satır içi %90'lık dilimlerinin medyanıdır; 17 satırlık medyanla yumuşatılır. Medyanın %20’sinin altındaki düşük destekli satırlar işaretlenir ve kazanç 1 (düzeltmesiz) bırakılır. %20–45 aralığında geçiş yumuşatılır. Yaygın zayıf destekte düzeltme üretilmez. Bu istatistik optik kazanç dışında fiziksel alev yapısını da yansıtabilir; doğrulanmış kalibrasyon yerine kullanılmamalıdır. Kırpma bilinmediğinden ampirik varyantta tam kamera alanı kullanılır; yayımlanan kırpma yeniden üretilmez.

`python psi_empirical.py EXP_1_35_Plif.zip psi_background_means.npz Exp_conditions_database.csv psi_exploratory --frames-per-run 10`

Arşivin DOI 10.5281/zenodo.19232160 ile aynı MD5 olması zorunludur. Önceki doğrulanmış NPZ kullanılmalıdır. Gerçek ham PLIF arşivi daha sonra tamamen indirildi ve yayımlanan MD5 ile doğrulandı. Komut 34 deneydeki 24.400 gerçek kareye uygulandı; 48.800 PNG bütünlük ve biçim denetimlerini geçti. 2024 makalesi ve PSI koşul tablolarında aynı tam nominal koşul bulunmadı; kare düzeyinde bağımsızlık iddiası yoktur.
