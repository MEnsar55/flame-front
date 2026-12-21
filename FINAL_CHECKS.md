# Final delivery checks / Son teslim kontrolleri

## English

- **Baseline:** the ten published prediction masks are binary and 512 × 256. The two-class mean IoU at threshold 0.382 is 0.73485; foreground-only IoU is 0.48537. These are distinct metrics.
- **PSI:** all 34 released ZIP sizes and SHA-256 hashes match the verified inventory. The manifest contains exactly 24,400 unique source frames and 48,800 unique outputs, with matching source CRCs across both variants. All six v2 synthetic geometry tests and both base preprocessing tests passed again. An independent public download of EXP11 (2,000 PNGs) was checked for SHA-256, archive CRC, grayscale, dimensions and full 8-bit range.
- **BLASTNet:** the released NPZ was downloaded again; it matches the published SHA-256 and contains 15 finite fields at five times, on the 651 × 401 center plane.
- **Reports:** both updated PDF summaries are one page; the actual 34 PSI ZIP sizes sum to 3.30 GB. The [repository inventory](psi/processed/file_inventory.csv) contains final public download links. The inventory inside the release was created before publication; its size/hash columns match, but the draft download URLs are stale.
- **Before curvature analysis:** use the per-experiment nominal pitch in [image_geometry.csv](psi/processed/image_geometry.csv) and avoid artificial crop boundaries. Across conditions, the sampled median fraction of positive background-subtracted signal omitted by cropping ranged from about 1.8% to 6.8%; the largest sampled value was 13.4% (EXP11). This includes camera noise and is not a measured flame-area loss. Compare results from the empirical and the geometry-matched control variants. Exact optical calibration, physical ROI and complete cross-dataset independence have not been established.

## Türkçe

- **Temel model:** 10 tahmin maskesi ikili ve 512 × 256 boyutundadır. 0,382 eşikte iki sınıflı ortalama IoU 0,73485; yalnız alev sınıfının IoU değeri 0,48537'dir.
- **PSI:** yayımlanan 34 ZIP'in boyutları ve SHA-256 değerleri envanterle eşleşmektedir. Kare listesinde 24.400 benzersiz kaynak kare ve 48.800 benzersiz çıktı vardır; iki varyantın kaynak CRC değerleri eşleşmektedir. Altı v2 geometri testi ve iki temel ön işleme testi tekrar başarılı oldu. EXP11 arşivi (2.000 PNG) Release üzerinden yeniden indirilip dosya bütünlüğü, PNG boyutu, gri ton ve 8 bit aralığı kontrol edildi.
- **BLASTNet:** yayımlanan NPZ yeniden indirildi; SHA-256 eşleşti. 651 × 401 orta düzlemde, beş zamana ait 15 alanın tüm değerleri sonlu.
- **Belgeler:** iki dilde güncel PDF raporları tek sayfadır. 34 PSI ZIP'in toplamı 3,30 GB'dır. [Depodaki envanter](psi/processed/file_inventory.csv) güncel indirme bağlantılarını içerir. Release içindeki taslak envanterin boyut ve özet değerleri doğru; bağlantı sütunu eski kalmıştır.
- **Eğrilik öncesinde:** [image_geometry.csv](psi/processed/image_geometry.csv) dosyasındaki deneye özgü nominal piksel aralığını kullanın ve yapay kırpma sınırlarını dışlayın. Örneklerde kırpılan pozitif arka planı çıkarılmış sinyalin deney bazında medyan oranı yaklaşık %1,8–%6,8, en büyük tek örnek %13,4'tür (EXP11). Bu değer kamera gürültüsünü de içerir; alev alanı kaybı olarak yorumlanmamalıdır. Ampirik düzeltmeli ve aynı geometrili kontrol setindeki sonuçları karşılaştırın. Özgün optik kalibrasyon, fiziksel ROI ve veri setlerinin tam bağımsızlığı henüz doğrulanmış değildir.
