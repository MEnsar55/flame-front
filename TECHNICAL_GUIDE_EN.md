# Technical guide

## 1. Published baseline
Use Python 3.12 and the original Springer supplementary archive (SOURCES.md). Extract the checkpoint and official test folders from `supplement.zip` inside `baseline/`. The original 40/10/10 train/validation/test split is documented in `baseline_splits.csv`.

```bash
cd baseline
python -m venv .venv
.venv/bin/python -m pip install tensorflow-cpu==2.16.2 pillow==13.0.0
.venv/bin/python -m pip install --no-deps tf-keras==2.16.0
.venv/bin/python baseline_eval.py
```

On Windows use the corresponding `.venv\Scripts\python.exe`. See Baseline_README.md for extraction details. The publication's threshold is 0.382; the reported two-class mean IoU was reproduced as 0.73485054. Foreground-only IoU was 0.48537357.

## 2. PSI processing (geometry revision)

The source is the original Zenodo archive, verified against its published MD5. There are 34 eligible H₂ ≥ 80% experiments (EXP17 excluded) and 24,400 source frames. Each run's background mean came from 100 recorded backgrounds. The earlier full-FOV resized v1 images introduced direction-dependent pixel pitch; they are historical and must not be used for curvature.

The revised pipeline estimates a robust, gated empirical vertical fluorescence profile, applies it after background subtraction, then crops the largest centered integer 2:1 native-grid ROI and resizes isotropically. The primary corrected images and the geometry-matched background-only control are separate variants. See [methods and tests](psi/GEOMETRY_V2.md) and [nominal per-run geometry](psi/expected_image_geometry.csv). The nominal physical pitch is equal along x and y; the measured laser profile and exact physical crop are still unavailable. Boundary-touching flame segments must not be interpreted as physical endpoints.

Run from the repository:
```bash
cd psi
python -m pip install numpy==2.3.5 Pillow==13.0.0
python test_psi_geometry_v2.py
python download_zenodo_plif.py
python psi_geometry_v2.py process EXP_1_35_Plif.zip psi_background_means.npz Exp_conditions_database.csv release_processed_v2 --jobs 4
python psi_geometry_v2.py validate release_processed_v2
```

The previous public release's actual sizes are recorded in psi/v1_release/v1_release_inventory.csv. V2 regeneration passed full validation and the [published release](https://github.com/MEnsar55/flame-front/releases/tag/phase1-data-v2) contains 34 PSI ZIPs totaling 3.30 GB. The repository inventory at psi/processed/file_inventory.csv matches all actual published sizes and SHA-256 digests and contains the final download URLs.

## 3. Overlap screen
The six baseline operating conditions were compared with all 35 PSI conditions, using H₂ percentage, pressure, equivalence ratio, preheat and flow velocity; none matched on every parameter. Recording comments corroborated differences in the three closest pairs. A targeted scale-constrained visual screen compared 30 Springer references with 61 PSI frames; no duplicate was confirmed. This sample is not an exhaustive proof that the datasets are independent. The screen scripts and scores are in overlap/.

## 4. BLASTNet verification
Download the original public ZIP using SOURCES.md; retain it as `blastnet_phi05.zip` inside dns_full/. All 80 archive members were verified against the official inventory, CRCs and recorded hashes. All 75 field arrays contained finite values. The center-plane NPZ contains 15 fields across five snapshots, each with shape (5,651,401), float32 and z index 100 (z = 0). Grid coordinates and time values are provided.

Use `verify_full.py` and `make_full_slices.py` with their documented input arguments; NumPy is required for extraction. The JSON files record field ranges and hashes. Raw small negative mass-fraction values were preserved, not clipped.
