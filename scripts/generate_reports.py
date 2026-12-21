"""Render bilingual Phase 1 summaries after the new release inventory is verified."""
import argparse, csv
from pathlib import Path
from docx import Document

p=argparse.ArgumentParser()
p.add_argument('--root', type=Path, required=True, help='repository root with the original bilingual DOCX templates')
p.add_argument('--inventory', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--tag', default='phase1-data-v2')
a=p.parse_args()
rows=list(csv.DictReader(a.inventory.open(newline='')))
assert {int(x['experiment']) for x in rows}==set(range(1,36))-{17}
assert len(rows)==34 and sum(int(x['original_frames']) for x in rows)==24400
assert all(int(x['bytes'])>0 for x in rows)
gb=sum(int(x['bytes']) for x in rows)/1e9
gb_tr=f'{gb:.2f}'.replace('.',',')
link=f'https://github.com/MEnsar55/flame-front/releases/tag/{a.tag}'
a.output.mkdir(parents=True,exist_ok=True)
replacements={
 'Phase1_Report_EN.docx':{
  1:'Phase 1 | Data preparation and baseline validation (revised)',
  4:'The original 2024 Attention U-Net VGG16 checkpoint was evaluated on ten official test images. At threshold 0.382, the two-class mean IoU was 0.73485, reproducing 0.735 in the paper. Foreground-only IoU was 0.48537. Prediction masks and evaluation code are included.',
  6:f'All 24,400 raw OH-PLIF frames from 34 conditions were reprocessed. After background subtraction, a centered 2:1 crop and isotropic resize to 512 × 256 preserve nominal square pixels. All 48,800 PNGs were verified, covering the empirical vertical illumination correction and a geometry-matched background-only control.',
  7:'The original optical laser profile and crop coordinates are not available. The empirical correction and geometric crop are not the exact 2024 procedure; actual flat-field calibration and the intended physical ROI still need independent confirmation. The limited overlap screen found no confirmed duplicate but does not establish complete independence.',
  11:f'Baseline validation and masks, 34 PSI archives ({gb:.2f} GB, actual published ZIP sizes), BLASTNet center-plane data, code, geometry and quality records. The corrected release supersedes the stretched PSI images.',
  },
 'Faz1_Teslim_Raporu.docx':{
  1:'Faz 1 | Veri hazırlığı ve temel model doğrulaması (güncel)',
  4:'2024 Attention U-Net VGG16 modeli, özgün ağırlıklarıyla 10 resmî test görüntüsünde çalıştırıldı. 0,382 eşikte iki sınıflı ortalama IoU 0,73485 olarak hesaplandı; makaledeki 0,735 sonucu yeniden elde edildi. Yalnız alev sınıfının IoU değeri 0,48537’dir. Tahmin maskeleri ve değerlendirme kodu teslimdedir.',
  6:'Hidrojen oranı en az %80 olan 34 deneydeki 24.400 ham OH-PLIF karesi yeniden işlendi. Arka plan çıkarıldı; merkezden 2:1 kırpma ve eşit ölçekle 512 × 256 boyutlandırma sonucunda nominal kare piksel geometrisi korundu. Ampirik dikey aydınlatma düzeltmeli ana set ve aynı geometrili kontrol setinde toplam 48.800 PNG doğrulandı.',
  7:'Özgün lazer profili ve fiziksel kırpma koordinatları yayımlanmamıştır. Ampirik düzeltme ve geometrik kırpma 2024 yönteminin birebir tekrarı değildir; gerçek optik kalibrasyon ve fiziksel ROI ayrıca doğrulanmalıdır. Sınırlı örtüşme taramasında doğrulanmış ortak kare bulunmadı; bu sonuç tüm arşiv için bağımsızlığı kanıtlamaz.',
  11:f'Model doğrulaması ve maskeler, 34 PSI arşivi ({gb_tr} GB, Release’teki gerçek ZIP boyutları), BLASTNet kesitleri, kodlar, geometri ve kalite kayıtları. Yeni Release, eski geometrisi bozulmuş PSI görüntülerinin yerine kullanılmalıdır.',
  }
}
for name,changes in replacements.items():
    doc=Document(a.root/name)
    for i,txt in changes.items():
        assert len(doc.paragraphs[i].runs)==1
        doc.paragraphs[i].runs[0].text=txt
    doc.save(a.output/name)
print(f'{len(rows)} ZIPs, {gb:.2f} GB, {link}')
