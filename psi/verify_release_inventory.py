"""Reconcile the validated local PSI archive inventory against GitHub release metadata."""
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('inventory',type=Path)
p.add_argument('assets',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--tag',default='phase1-data-v2')
a=p.parse_args()
rows=list(csv.DictReader(a.inventory.open(newline='')))
assets={x['name']:x for x in json.loads(a.assets.read_text())}
assert len(rows)==34 and {int(r['experiment']) for r in rows}==set(range(1,36))-{17}
assert {r['file'] for r in rows}=={n for n in assets if n.startswith('EXP_') and n.endswith('.zip')}
for r in rows:
    asset=assets[r['file']]
    assert int(r['bytes'])==asset['size'] and asset['size']>0,r['file']
    assert asset['digest']=='sha256:'+r['sha256'],r['file']
    r['bytes']=asset['size']
    r['release_sha256']=asset['digest'].removeprefix('sha256:')
    r['release_url']=f'https://github.com/MEnsar55/flame-front/releases/download/{a.tag}/{r["file"]}'
assert sum(int(r['original_frames']) for r in rows)==24400
assert sum(int(r['background_only_png'])+int(r['empirical_png']) for r in rows)==48800
a.output.mkdir(parents=True,exist_ok=True)
with (a.output/'file_inventory.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
total=sum(r['bytes'] for r in rows)
gb=total/1e9
tr_gb=f'{gb:.2f}'.replace('.',',')
url=f'https://github.com/MEnsar55/flame-front/releases/tag/{a.tag}'
table='\n'.join(f"| EXP {int(r['experiment']):02d} | {int(r['original_frames'])} | {int(r['empirical_png'])} | {int(r['background_only_png'])} | {r['bytes']/2**20:.1f} |" for r in rows)
headers="| Experiment | Raw frames | Corrected PNGs | Control PNGs | ZIP (MiB) |\n|---|---:|---:|---:|---:|"
text_en=f"""# PSI OH-PLIF: geometry-preserving revision

All 24,400 raw frames from 34 conditions (H₂ ≥ 80%) were reprocessed. After condition-specific background subtraction, an empirical vertical illumination profile was applied to the primary set; the geometry-matched background-only set is the control. A centered maximal 2:1 crop was applied before isotropic resize to 512 × 256. The prior 5.88–15.63% pitch anisotropy is removed under the source's nominal scalar calibration assumption. Each run's crop and physical sampling are listed in image_geometry.csv.

All 48,800 PNGs passed archive CRC, PNG, grayscale, size, nonconstant and geometry checks. The original measured laser-sheet calibration and physical ROI remain unavailable; this empirical correction and geometric crop are not the exact 2024 procedure. Excluding the crop boundary when computing curvature is recommended. The earlier targeted overlap screen found no verified duplicate but was not exhaustive.

The [published release]({url}) contains 34 PSI ZIP archives totaling **{gb:.2f} GB**. The inventory was reconciled against actual uploaded asset sizes and digests.

{headers}
{table}

Source: Paul Scherrer Institute, https://doi.org/10.5281/zenodo.19232160 (CC BY-SA 4.0).
"""
text_tr=f"""# PSI OH-PLIF: geometriyi koruyan güncel sürüm

H₂ oranı en az %80 olan 34 deneyde 24.400 ham kare yeniden işlendi. Deneye ait arka plan çıkarıldı; ana sete ampirik dikey aydınlatma profili düzeltmesi uygulandı. Aynı geometriye sahip yalnızca arka planı çıkarılmış set kontrol olarak ayrıldı. Merkezden en büyük 2:1 alan kırpıldı ve iki eksende eşit ölçekle 512 × 256 boyutuna getirildi. Kaynağın nominal skaler kalibrasyonu varsayımıyla önceki %5,88–%15,63 piksel ölçeği farkı giderildi. Her deneyin kırpma koordinatları ve fiziksel piksel aralığı image_geometry.csv dosyasında yer alır.

48.800 PNG'nin tümü arşiv CRC, PNG biçim, gri ton, boyut, sabit olmayan görüntü ve geometri kontrollerini geçti. Özgün ölçülmüş lazer profili ve fiziksel ROI halen mevcut değildir; ampirik düzeltme ile geometrik kırpma, 2024 yönteminin birebir tekrarı değildir. Eğrilik hesabında kırpma sınırına temas eden bölümlerin dikkate alınmaması önerilir. Önceki hedefli örtüşme taraması doğrulanmış ortak kare bulmamıştır, ancak kapsamı sınırlıdır.

[Yayımlanan Release]({url}) içindeki 34 PSI ZIP arşivinin toplamı **{tr_gb} GB**'tır. Envanter, yüklenen dosyaların gerçek boyut ve özet değerleriyle karşılaştırıldı.

| Deney | Ham kare | Düzeltilmiş PNG | Kontrol PNG | ZIP (MiB) |
|---|---:|---:|---:|---:|
{table}

Kaynak: Paul Scherrer Institute, https://doi.org/10.5281/zenodo.19232160 (CC BY-SA 4.0).
"""
(a.output/'PSI_REPORT_EN.md').write_text(text_en)
(a.output/'PSI_RAPOR_TR.md').write_text(text_tr)
print(f'{len(rows)} verified published PSI assets ({gb:.2f} GB)')
