# Alev Cephesi Çıkarımı — Faz 1

**[Düzeltilmiş PSI v2 Release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2):** 34 arşiv (3,30 GB), 48.800 doğrulanmış PNG. Birinci sürüm görüntüleri yalnızca izlenebilirlik içindir; eğrilik hesabında kullanılmamalıdır. [Yeni yöntem ve testler](psi/GEOMETRY_V2.md).

[English](README.md)

Bu aşamada yayımlanmış temel model tekrar çalıştırıldı, deneysel OH-PLIF görüntüleri hazırlandı ve sonraki alev cephesi analizi için simülasyon verileri kontrol edildi.

| Adım | Sonuç |
|---|---|
| 1. Temel model | Attention U-Net VGG16, 10 resmî test karesi; iki sınıflı ortalama IoU 0,73485 (makale: 0,735); yalnızca alev sınıfı IoU 0,48537. |
| 2. Deney verisi | 34 PSI deneyinden 24.400 ham kare yeniden işlendi; nominal kare piksel geometrisine sahip 48.800 gri tonlu 512 × 256 PNG doğrulandı. |
| 3. Simülasyon | BLASTNet φ = 0,5 tam arşivi indirildi ve 80 dosyanın tamamı doğrulandı. Beş ana ait 15 fiziksel alanın orta düzlem kesitleri hazırlandı. |

## Dosyalar
- Rapor: [Türkçe](Faz1_Teslim_Raporu.pdf) ve [İngilizce](Phase1_Report_EN.pdf).
- `baseline/`: değerlendirme kodu, maskeler ve metrikler.
- `psi/`: işleme kodu, arka plan ortalamaları, kare listesi ve kalite kontrolleri.
- `overlap/`: koşul karşılaştırması ve hedefli kare örtüşme taraması.
- `dns_full/`: tam arşiv denetimi ve orta düzlem kesit kodu.
- [Son teslim kontrolleri](FINAL_CHECKS.md)
- [Teknik kılavuz](TECHNICAL_GUIDE_EN.md) | [Kaynak bağlantıları](SOURCES.md).

Birinci sürümde arka plan çıkarımı ana çıktıydı. Yeni sürüm, aynı geometriye sahip ampirik düzeltmeli ana set ve yalnızca arka planı çıkarılmış kontrol seti kullanır. Özgün lazer profili ve kırpma koordinatları yayımlanmadığından 2024 ön işlemesi birebir tekrarlanmış değildir. Hedefli taramada doğrulanmış ortak kare bulunmamış olsa da tam bağımsızlık kanıtlanmamıştır.

İşlenmiş görüntü arşivleri ve BLASTNet orta düzlem verileri [v2 Release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2) üzerinden sunulur; Git geçmişine eklenmez. [Depodaki dosya envanteri](psi/processed/file_inventory.csv) güncel indirme bağlantılarını içerir. [Release içindeki envanter](https://github.com/MEnsar55/flame-front/releases/download/phase1-data-v2/file_inventory.csv) de güncellenip doğrulandı. Özgün veri setleri SOURCES.md bağlantılarında bulunur. İşlenmiş çıktılar teknik kılavuzla yeniden üretilebilir.

[Veri kaynakları, atıflar ve lisanslar](DATA_LICENSES.md).
