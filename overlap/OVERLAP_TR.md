# PSI ↔ 2024 etiketli veri örtüşme kontrolü

Kaynaklar: [2024 makale ve ekler](https://doi.org/10.1007/s00348-024-03814-z), ek PDF Tablo I; [PSI Zenodo kaydı](https://zenodo.org/records/19232160), Exp_conditions_database.csv ve README.txt. 6 FL koşulu × 35 EXP koşulu karşılaştırıldı: H₂ yüzde, basınç (bar), eşdeğerlik oranı, ön ısıtma (°C), akış hızı alanlarının tamamında eşleşen çift yok. Koşul karşılaştırması görüntü kimliği/eşitliği testi değildir. Yakın koşullar: FL144↔EXP16, FL174↔EXP25, FL218↔EXP4. Bu çiftler de en az bir sütunda farklı. Zenodo MD5 toplamı eşleşen gerçek PLIF arşivindeki 35 `Plif.rec` kaydı denetlendi. Üç yakın çiftin çekim yorumları deney farklarını doğruluyor. Kamera sensör ROI'si yayınlanan yazılım kırpması değildir; optik düz-alan profili ve FL↔EXP eşlemesi kayıtlarda yok.

Gerçek B16 karelerle yapılan sınırlı, belgelenmiş piksel ölçeğine göre kısıtlı tarama (hedef/kontrol en yüksek kenar korelasyonu):

| FL ↔ EXP | Hedef + kontrol kare | Hedef / kontrol |
|---|---:|---:|
| FL144 ↔ EXP16 | 14 + 7 | 0,554 / 0,563 |
| FL174 ↔ EXP25 | 10 + 7 | 0,552 / 0,551 |
| FL218 ↔ EXP4 | 16 + 7 | 0,637 / 0,643 |

10 Springer referansı/çift; hedefler referans kare numaralarının ±1 komşuluğundan, kontroller ayrı konumlardan seçildi. Yakın koşullarda ve taranan indekslerde ikna edici aynı-kare adayı bulunmadı. Hiçbir kare kanıtlanmış örtüşme olarak dışlanmadı. Bu, tüm arşiv için örtüşme olmadığına dair bir kanıt değildir.

`condition_crosswalk_6x35.csv`: tüm 210 karşılaştırma. Yeniden üretim: `python compare_conditions.py ../psi/Exp_conditions_database.csv condition_crosswalk_6x35.csv`.

`candidate_check.py` bir **aday taraması**, eşleşme kararı değildir. Springer ek ZIP'inden yalnızca `Data_Models_Code/Data/All/Raw/*.png` çıkarılır (60 kaynak PNG; daha önce makaledeki ön işlem uygulanmış). NumPy, SciPy ve Pillow gerekir. Zenodo PLIF ZIP doğrulandıktan sonra örnek:
```bash
python candidate_check.py /path/EXP_1_35_Plif.zip --run 16 --fl FL144 --indices 0:60 --controls 120:140 --output FL144_EXP16.csv
```
Görüntü konumu, ölçeği ve çevirme/orientasyon seçenekleri boyunca farklı bulanıklıklardan elde edilen yerel yapı korelasyonunu tarar. Çıktıdaki koordinatlar 128 piksele küçültülmüş yönlendirilmiş görüntüye aittir; fiziksel ölçüm değildir. Benzer yüksek skorlar oluşabilir; geometri tutarlılığı, karşılıklı benzersiz en iyi aday ve orijinal çözünürlükte bindirme ile doğrulamadan dışlama uygulanmaz. Aday bulunamaması, sınırlı aralık/ölçek taramasından dolayı örtüşme olmadığını kanıtlamaz. Ham data gelirse Plif.rec dosyaları ayrıca kamera koşulları ve çekim geçmişi işaretleri için incelenmelidir.

Arşiv kayıt özeti: `plif_record_audit.json` ve `plif_record_comments.csv`. Hedefli taramaları yeniden çalıştırmak için `bash run_psi_screen.sh`, `bash run_psi_scaled_screen.sh`, sonra `python finalize_overlap.py`.


Bilinen konumlu QA testi: Özgün Springer PNG'lerini yukarıdaki konuma çıkardıktan sonra `python test_candidate_check.py` çalıştırın. Bu test veri ekini gerektirir; sonuçları `planted_test_scores.csv` dosyasında bulunmaktadır.
