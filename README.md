# Flame Front Extraction — Phase 1

**[Corrected PSI v2 release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2):** 34 archives (3.30 GB), 48,800 verified PNGs. The original v1 images are retained for provenance only; do not use them for curvature. [Revision methods and tests](psi/GEOMETRY_V2.md).

[Turkish / Türkçe](README.tr.md)

This phase reproduces the published baseline, prepares experimental OH-PLIF images and checks the simulation dataset before subsequent flame-front analysis.

| Step | Result |
|---|---|
| 1. Baseline | Published Attention U-Net VGG16 evaluated on 10 official test images; two-class mean IoU 0.73485 (published: 0.735); foreground-only IoU 0.48537. |
| 2. Experimental data | 24,400 raw images from 34 PSI conditions reprocessed; 48,800 PNGs verified with nominal square-pixel geometry. V1 must not be used for curvature. |
| 3. Simulation | Full BLASTNet φ = 0.5 archive downloaded and all 80 files verified; all 15 physical fields at five center-plane snapshots retained as a compact working dataset. |

## Results and reproduction
- Reports: [English](Phase1_Report_EN.pdf) and [Türkçe](Faz1_Teslim_Raporu.pdf).
- `baseline/`: evaluation, masks, metrics and the official split manifest.
- `psi/`: preprocessing code, background means, image manifest and quality checks.
- `overlap/`: operating-condition comparison and targeted image overlap screen.
- `dns_full/`: validation of the complete archive and center-plane extraction code.
- [Final delivery checks](FINAL_CHECKS.md)
- [Technical guide](TECHNICAL_GUIDE_EN.md) | [Source links](SOURCES.md)

In v1, background-subtracted images were primary and row-gain images exploratory. V2 uses geometry-matched empirical correction and background-only control. The published material does not provide the exact laser-sheet profile or crop coordinates, so this is not a pixel-identical reproduction of the 2024 preprocessing. The targeted overlap screen found no verified duplicate, but does not establish complete independence.

The processed image archives and BLASTNet center-plane NPZ are available in the [v2 release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2), not stored in Git history. The [repository inventory](psi/processed/file_inventory.csv) has verified final download URLs. The [release inventory](https://github.com/MEnsar55/flame-front/releases/download/phase1-data-v2/file_inventory.csv) was updated and verified to match. The original datasets are available through SOURCES.md and can be regenerated using the technical guide.

[Data sources, attribution and licenses](DATA_LICENSES.md).
