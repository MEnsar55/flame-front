# PSI OH-PLIF: geometry-preserving revision

All 24,400 raw frames from 34 conditions (H₂ ≥ 80%) were reprocessed. After condition-specific background subtraction, an empirical vertical illumination profile was applied to the primary set; the geometry-matched background-only set is the control. A centered maximal 2:1 crop was applied before isotropic resize to 512 × 256. The prior 5.88–15.63% pitch anisotropy is removed under the source's nominal scalar calibration assumption. Each run's crop and physical sampling are listed in image_geometry.csv.

All 48,800 PNGs passed archive CRC, PNG, grayscale, size, nonconstant and geometry checks. The original measured laser-sheet calibration and physical ROI remain unavailable; this empirical correction and geometric crop are not the exact 2024 procedure. Excluding the crop boundary when computing curvature is recommended. The earlier targeted overlap screen found no verified duplicate but was not exhaustive.

The [published release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2) contains 34 PSI ZIP archives totaling **3.30 GB**. The inventory was reconciled against actual uploaded asset sizes and digests.

| Experiment | Raw frames | Corrected PNGs | Control PNGs | ZIP (MiB) |
|---|---:|---:|---:|---:|
| EXP 01 | 800 | 800 | 800 | 103.1 |
| EXP 02 | 800 | 800 | 800 | 89.7 |
| EXP 03 | 1000 | 1000 | 1000 | 135.4 |
| EXP 04 | 1000 | 1000 | 1000 | 106.5 |
| EXP 05 | 1000 | 1000 | 1000 | 130.4 |
| EXP 06 | 1000 | 1000 | 1000 | 125.6 |
| EXP 07 | 1000 | 1000 | 1000 | 132.5 |
| EXP 08 | 1000 | 1000 | 1000 | 139.6 |
| EXP 09 | 1000 | 1000 | 1000 | 126.2 |
| EXP 10 | 1000 | 1000 | 1000 | 159.7 |
| EXP 11 | 1000 | 1000 | 1000 | 116.7 |
| EXP 12 | 600 | 600 | 600 | 72.9 |
| EXP 13 | 600 | 600 | 600 | 73.6 |
| EXP 14 | 600 | 600 | 600 | 75.2 |
| EXP 15 | 600 | 600 | 600 | 77.8 |
| EXP 16 | 600 | 600 | 600 | 80.2 |
| EXP 18 | 600 | 600 | 600 | 66.8 |
| EXP 19 | 600 | 600 | 600 | 70.3 |
| EXP 20 | 600 | 600 | 600 | 76.3 |
| EXP 21 | 600 | 600 | 600 | 74.3 |
| EXP 22 | 600 | 600 | 600 | 76.4 |
| EXP 23 | 600 | 600 | 600 | 72.5 |
| EXP 24 | 600 | 600 | 600 | 71.9 |
| EXP 25 | 600 | 600 | 600 | 73.2 |
| EXP 26 | 600 | 600 | 600 | 70.8 |
| EXP 27 | 600 | 600 | 600 | 87.4 |
| EXP 28 | 600 | 600 | 600 | 81.9 |
| EXP 29 | 600 | 600 | 600 | 80.0 |
| EXP 30 | 600 | 600 | 600 | 77.9 |
| EXP 31 | 600 | 600 | 600 | 77.8 |
| EXP 32 | 600 | 600 | 600 | 80.4 |
| EXP 33 | 600 | 600 | 600 | 93.3 |
| EXP 34 | 600 | 600 | 600 | 80.5 |
| EXP 35 | 600 | 600 | 600 | 86.9 |

Source: Paul Scherrer Institute, https://doi.org/10.5281/zenodo.19232160 (CC BY-SA 4.0).
