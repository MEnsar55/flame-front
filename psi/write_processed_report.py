"""Summarize the verified complete PSI outputs."""
from pathlib import Path
import csv,json
p=Path('processed')
a=json.loads((p/'audit.json').read_text()); q=json.loads((p/'quality_checks.json').read_text())
with (p/'file_inventory.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['experiment','file','bytes','original_frames','background_only_png','empirical_png','flagged_rows'])
 for r in a:
  w.writerow([r['run'],r['archive'],r['bytes'],r['processed_frames'],r['variant_counts']['background_only'],
             r['variant_counts'].get('empirical_row_gain',0),len(r.get('low_support_rows',[]))])
nbytes=sum(r['bytes'] for r in a)
nb=sum(x['variants'].get('background_only',0) for x in q['per_condition'])
ne=sum(x['variants'].get('empirical_row_gain',0) for x in q['per_condition'])
nconst=sum(sum(x['constant'].values()) for x in q['per_condition'])
status='\n'.join(f'| EXP {x["run"]:02d} | {x["processed_frames"]} | {x["conditions"]["h2_pct_vol"]:g} | {x["bytes"]/1048576:.1f} |' for x in a)
(p/'PSI_RAPOR_TR.md').write_text(f'''# PSI OH-PLIF: gerçek ham veri işleme raporu

[Resmî PSI/Zenodo kaydındaki](https://doi.org/10.5281/zenodo.19232160) 3.703.067.811 baytlık ham PLIF arşivi tamamen indirildi. Yayımlanan MD5 ile eşleşti: cc575dd110b4e8c7688504ee5c5bff03. Ayrı 356.471.459 baytlık arka plan arşivinin yayımlanan MD5’i önceki aşamada doğrulandı: c1995f7c26fcd4ba77a0f0f075a9470a. Her uygun koşul için aynı koşula ait 100 arka plan karesinin ortalaması kullanıldı.

Koşul tablosunda **H₂ ≥ %80** olan **{q['experiments']} koşulda {q['raw_frame_count']:,} gerçek ham B16 karesi** işlendi. EXP 17 (%70) hariç tutuldu. Sonuç **{q['png_count']:,} adet 512×256, 8-bit gri PNG**: {nb:,} yalnızca arka plan çıkarılmış ana çıktı ve {ne:,} ampirik satır kazancı karşılaştırması. Tüm sonuç PNG'leri açma, CRC, biçim, bit modu ve boyut denetiminden geçti; {nconst} sabit sonuç kare var. Arşivlenmiş toplam çıktı {nbytes/1073741824:.2f} GiB.

**Ana çıktı** (background_only): eşleşen arka planın çıkarılması, tam kamera görüş alanında bikübik 512×256 yeniden örnekleme ve kare başı min–maks ölçekleme. **Duyarlılık çıktısı** (empirical_row_gain): üst satır kuantillerinden kestirilen, yumuşatılmış kazanç; düşük destekli satırlarda düzeltme yapılmadı. Bu keşifsel yöntem zayıf sinyalde görüntü dokusunu yükseltebilir ve optik kalibrasyon yerine geçmez. Tam kırpma koordinatları ve ölçülmüş lazer profili yayımlı girdilerde bulunmadığı için [2024 yönteminin](https://doi.org/10.1007/s00348-024-03814-z) birebir tekrarı değildir. Ölçüm veya model değerlendirmesi için kare düzeyinde bağımsızlık doğrulanmış değildir; nominal koşul tablolarında tam eşleşme bulunmadı.

Her deney ZIP'indeki profile.json ve ortak manifest.csv kaynak kareleri, ölçek uçlarını ve koşulları taşır. quality_checks.json denetim sonucu; file_inventory.csv kesin arşiv boyutlarıdır. Kaynak PSI verisi CC BY-SA 4.0, Paul Scherrer Institute.

| Deney | Ham kare | H₂ (% hacim) | Arşiv (MiB) |
|---|---:|---:|---:|
{status}
'''.replace(f"{q['raw_frame_count']:,}",f"{q['raw_frame_count']:,}".replace(',','.')).replace(f"{q['png_count']:,}",f"{q['png_count']:,}".replace(',','.')).replace(f"{nb:,}",f"{nb:,}".replace(',','.')).replace(f"{ne:,}",f"{ne:,}".replace(',','.')))
print(q['experiments'],q['raw_frame_count'],q['png_count'],nbytes,nb,ne,nconst)
