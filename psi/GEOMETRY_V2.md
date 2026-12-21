# PSI geometry-preserving preprocessing / Geometriyi koruyan PSI ön işlemesi

**Do not use the stretched v1 PSI images for curvature.** V2 uses the original signed B16 frames, condition-specific background means, an empirical vertical illumination correction, a centered integer 2:1 crop, isotropic bicubic resampling to 512×256, then per-frame grayscale scaling. The primary variant is `empirical_row_gain/`; `background_only/` is the geometry-matched control. The empirical profile is not measured optical flat-field calibration; low-support rows are left unchanged. The published laser profile and physical crop coordinates remain unavailable. This is a documented geometric crop, not a claim to recover the exact 2024 ROI.

**Birinci sürümü eğrilik hesabında kullanmayın.** V2, ham B16 kareleri ve deneye ait arka plan ortalamalarını kullanır. Ampirik dikey aydınlatma düzeltmesinden sonra merkezden 2:1 alan kırpılır, iki eksende eşit ölçekle 512×256 boyutuna getirilir. Düzeltilmiş ana set `empirical_row_gain/`; aynı geometrili kontrol `background_only/`. Düşük destekli satırlar düzeltilmez. Özgün ölçülmüş lazer profili ve fiziksel kırpma alanı bilinmediği için sonuçlar 2024 yönteminin birebir tekrarı değildir.

| Native W×H | Number of runs | Legacy x/y pitch difference | Crop W×H | Output nominal mm/pixel (x=y) |
|---|---:|---:|---|---:|
| 592×272 | 8 | 8.82% | 544×272 | 0.25755 |
| 592×256 | 3 | 15.625% | 512×256 | 0.25160 |
| 576×272 | 23 | 5.88% | 544×272 | 0.265625 |

Nominal square geometry assumes the documented scalar calibration and isotropic camera pixels; lens distortion is not independently calibrated. Cropping changes field of view. Per-run sampled positive signal outside the crop is reported, not used as a definitive segmentation criterion; curvature should not be computed along artificial crop boundaries. The targeted overlap screen is still limited.

```bash
cd psi
python -m pip install numpy==2.3.5 Pillow==13.0.0
python test_psi_geometry_v2.py
python download_zenodo_plif.py
python psi_geometry_v2.py process EXP_1_35_Plif.zip psi_background_means.npz Exp_conditions_database.csv release_processed_v2 --jobs 4
python psi_geometry_v2.py validate release_processed_v2
```

The full regeneration passed validation: 34 conditions, 24,400 paired frames, 48,800 PNGs, nonconstant grayscale images, CRC, nominal square pixels, crop geometry and archive sizes. The [published v2 release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2) contains 34 PSI ZIPs totaling 3.30 GB; actual published sizes and digests match the repository [inventory](processed/file_inventory.csv).

Six synthetic tests passed, including end-to-end signed B16 processing. A targeted range sample of 32 real EXP01 raw frames produced 64 validated PNGs. See `v2_samples/sample_checks.json` and `v2_samples/sample_comparison.png`; the sample is not a full archive validation.
