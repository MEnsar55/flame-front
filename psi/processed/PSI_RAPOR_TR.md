# PSI OH-PLIF: birinci sürüm (tarihsel)

**Eğrilik analizinde kullanılmamalıdır.** Bu sürüm tam görüntüyü eşit olmayan ölçeklerle 512×256 boyutuna dönüştürdü. Yeni geometriyi koruyan işleme hattı ayrı sürüm için hazırlanmaktadır.

[Resmî PSI/Zenodo kaydındaki](https://doi.org/10.5281/zenodo.19232160) 3.703.067.811 baytlık ham PLIF arşivi tamamen indirildi. Yayımlanan MD5 ile eşleşti: cc575dd110b4e8c7688504ee5c5bff03. Ayrı 356.471.459 baytlık arka plan arşivinin yayımlanan MD5’i önceki aşamada doğrulandı: c1995f7c26fcd4ba77a0f0f075a9470a. Her uygun koşul için aynı koşula ait 100 arka plan karesinin ortalaması kullanıldı.

Koşul tablosunda **H₂ ≥ %80** olan **34 koşulda 24.400 gerçek ham B16 karesi** işlendi. EXP 17 (%70) hariç tutuldu. Sonuç **48.800 adet 512×256, 8-bit gri PNG**: 24.400 yalnızca arka plan çıkarılmış ana çıktı ve 24.400 ampirik satır kazancı karşılaştırması. Tüm sonuç PNG'leri açma, CRC, biçim, bit modu ve boyut denetiminden geçti; 0 sabit sonuç kare var. GitHub Release’te yayımlanan 34 arşivin toplamı 3,20 GB (2,98 GiB). Envanter gerçek yayımlanan dosya boyutlarına göre düzeltildi; önceki yerel denetim kayıtları tarihsel olarak korunmuştur.

**Ana çıktı** (background_only): eşleşen arka planın çıkarılması, tam kamera görüş alanında bikübik 512×256 yeniden örnekleme ve kare başı min–maks ölçekleme. **Duyarlılık çıktısı** (empirical_row_gain): üst satır kuantillerinden kestirilen, yumuşatılmış kazanç; düşük destekli satırlarda düzeltme yapılmadı. Bu keşifsel yöntem zayıf sinyalde görüntü dokusunu yükseltebilir ve optik kalibrasyon yerine geçmez. Tam kırpma koordinatları ve ölçülmüş lazer profili yayımlı girdilerde bulunmadığı için [2024 yönteminin](https://doi.org/10.1007/s00348-024-03814-z) birebir tekrarı değildir. Ölçüm veya model değerlendirmesi için kare düzeyinde bağımsızlık doğrulanmış değildir; nominal koşul tablolarında tam eşleşme bulunmadı.

Her deney ZIP'indeki profile.json ve ortak manifest.csv kaynak kareleri, ölçek uçlarını ve koşulları taşır. quality_checks.json denetim sonucu; file_inventory.csv kesin arşiv boyutlarıdır. Kaynak PSI verisi CC BY-SA 4.0, Paul Scherrer Institute.

| Deney | Ham kare | H₂ (% hacim) | Arşiv (MiB) |
|---|---:|---:|---:|
| EXP 01 | 800 | 95 | 102.1 |
| EXP 02 | 800 | 100 | 88.6 |
| EXP 03 | 1000 | 85 | 132.3 |
| EXP 04 | 1000 | 100 | 105.1 |
| EXP 05 | 1000 | 85 | 117.1 |
| EXP 06 | 1000 | 100 | 110.1 |
| EXP 07 | 1000 | 100 | 114.0 |
| EXP 08 | 1000 | 100 | 133.1 |
| EXP 09 | 1000 | 100 | 119.4 |
| EXP 10 | 1000 | 100 | 152.8 |
| EXP 11 | 1000 | 100 | 110.3 |
| EXP 12 | 600 | 100 | 72.3 |
| EXP 13 | 600 | 100 | 73.0 |
| EXP 14 | 600 | 100 | 74.6 |
| EXP 15 | 600 | 90 | 77.3 |
| EXP 16 | 600 | 80 | 79.7 |
| EXP 18 | 600 | 100 | 66.1 |
| EXP 19 | 600 | 100 | 69.7 |
| EXP 20 | 600 | 90 | 75.8 |
| EXP 21 | 600 | 90 | 73.8 |
| EXP 22 | 600 | 80 | 75.9 |
| EXP 23 | 600 | 80 | 72.0 |
| EXP 24 | 600 | 80 | 71.4 |
| EXP 25 | 600 | 90 | 72.7 |
| EXP 26 | 600 | 90 | 70.2 |
| EXP 27 | 600 | 80 | 87.0 |
| EXP 28 | 600 | 80 | 81.6 |
| EXP 29 | 600 | 90 | 79.4 |
| EXP 30 | 600 | 100 | 77.4 |
| EXP 31 | 600 | 100 | 77.3 |
| EXP 32 | 600 | 100 | 79.9 |
| EXP 33 | 600 | 80 | 92.8 |
| EXP 34 | 600 | 100 | 80.0 |
| EXP 35 | 600 | 100 | 86.4 |
