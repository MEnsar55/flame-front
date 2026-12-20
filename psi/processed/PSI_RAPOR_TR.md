# PSI OH-PLIF: gerçek ham veri işleme raporu

[Resmî PSI/Zenodo kaydındaki](https://doi.org/10.5281/zenodo.19232160) 3.703.067.811 baytlık ham PLIF arşivi tamamen indirildi. Yayımlanan MD5 ile eşleşti: cc575dd110b4e8c7688504ee5c5bff03. Ayrı 356.471.459 baytlık arka plan arşivinin yayımlanan MD5’i önceki aşamada doğrulandı: c1995f7c26fcd4ba77a0f0f075a9470a. Her uygun koşul için aynı koşula ait 100 arka plan karesinin ortalaması kullanıldı.

Koşul tablosunda **H₂ ≥ %80** olan **34 koşulda 24.400 gerçek ham B16 karesi** işlendi. EXP 17 (%70) hariç tutuldu. Sonuç **48.800 adet 512×256, 8-bit gri PNG**: 24.400 yalnızca arka plan çıkarılmış ana çıktı ve 24.400 ampirik satır kazancı karşılaştırması. Tüm sonuç PNG'leri açma, CRC, biçim, bit modu ve boyut denetiminden geçti; 0 sabit sonuç kare var. Arşivlenmiş toplam çıktı 3.30 GiB.

**Ana çıktı** (background_only): eşleşen arka planın çıkarılması, tam kamera görüş alanında bikübik 512×256 yeniden örnekleme ve kare başı min–maks ölçekleme. **Duyarlılık çıktısı** (empirical_row_gain): üst satır kuantillerinden kestirilen, yumuşatılmış kazanç; düşük destekli satırlarda düzeltme yapılmadı. Bu keşifsel yöntem zayıf sinyalde görüntü dokusunu yükseltebilir ve optik kalibrasyon yerine geçmez. Tam kırpma koordinatları ve ölçülmüş lazer profili yayımlı girdilerde bulunmadığı için [2024 yönteminin](https://doi.org/10.1007/s00348-024-03814-z) birebir tekrarı değildir. Ölçüm veya model değerlendirmesi için kare düzeyinde bağımsızlık doğrulanmış değildir; nominal koşul tablolarında tam eşleşme bulunmadı.

Her deney ZIP'indeki profile.json ve ortak manifest.csv kaynak kareleri, ölçek uçlarını ve koşulları taşır. quality_checks.json denetim sonucu; file_inventory.csv kesin arşiv boyutlarıdır. Kaynak PSI verisi CC BY-SA 4.0, Paul Scherrer Institute.

| Deney | Ham kare | H₂ (% hacim) | Arşiv (MiB) |
|---|---:|---:|---:|
| EXP 01 | 800 | 95 | 116.1 |
| EXP 02 | 800 | 100 | 88.6 |
| EXP 03 | 1000 | 85 | 132.3 |
| EXP 04 | 1000 | 100 | 105.1 |
| EXP 05 | 1000 | 85 | 117.1 |
| EXP 06 | 1000 | 100 | 110.1 |
| EXP 07 | 1000 | 100 | 114.0 |
| EXP 08 | 1000 | 100 | 151.6 |
| EXP 09 | 1000 | 100 | 136.2 |
| EXP 10 | 1000 | 100 | 169.1 |
| EXP 11 | 1000 | 100 | 127.4 |
| EXP 12 | 600 | 100 | 82.3 |
| EXP 13 | 600 | 100 | 83.1 |
| EXP 14 | 600 | 100 | 84.9 |
| EXP 15 | 600 | 90 | 87.8 |
| EXP 16 | 600 | 80 | 90.5 |
| EXP 18 | 600 | 100 | 76.3 |
| EXP 19 | 600 | 100 | 79.7 |
| EXP 20 | 600 | 90 | 86.3 |
| EXP 21 | 600 | 90 | 84.1 |
| EXP 22 | 600 | 80 | 86.6 |
| EXP 23 | 600 | 80 | 82.6 |
| EXP 24 | 600 | 80 | 81.9 |
| EXP 25 | 600 | 90 | 83.0 |
| EXP 26 | 600 | 90 | 80.5 |
| EXP 27 | 600 | 80 | 97.9 |
| EXP 28 | 600 | 80 | 92.5 |
| EXP 29 | 600 | 90 | 90.1 |
| EXP 30 | 600 | 100 | 87.7 |
| EXP 31 | 600 | 100 | 87.7 |
| EXP 32 | 600 | 100 | 90.5 |
| EXP 33 | 600 | 80 | 103.2 |
| EXP 34 | 600 | 100 | 90.8 |
| EXP 35 | 600 | 100 | 96.9 |
