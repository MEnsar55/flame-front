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

## 2. PSI processing
The original archive came from Zenodo and matched its published MD5. All 34 H₂ ≥ 80% conditions were processed; EXP17 was excluded because its H₂ fraction was 70%. The background means were computed from 100 recorded background frames per eligible condition.

Install NumPy and Pillow, place the official raw archive alongside the included background means and conditions, then run:
```bash
cd psi
python psi_empirical.py EXP_1_35_Plif.zip psi_background_means.npz Exp_conditions_database.csv processed --jobs 4
```
Each run archive has two image variants: background subtraction (primary) and optional empirical row gain (sensitivity comparison). Low-support rows remain unchanged. Full camera field of view is resized using bicubic interpolation and each image is min-max scaled to 8-bit. `psi_prepare.py` is the separate calibrated pipeline when measured vertical profiles and per-run crop coordinates become available.

All 48,800 PNGs passed integrity, grayscale and dimension checks. See processed/quality_checks.json, audit.json, manifest.csv and file_inventory.csv.

## 3. Overlap screen
The six baseline operating conditions were compared with all 35 PSI conditions, using H₂ percentage, pressure, equivalence ratio, preheat and flow velocity; none matched on every parameter. Recording comments corroborated differences in the three closest pairs. A targeted scale-constrained visual screen compared 30 Springer references with 61 PSI frames; no duplicate was confirmed. This sample is not an exhaustive proof that the datasets are independent. The screen scripts and scores are in overlap/.

## 4. BLASTNet verification
Download the original public ZIP using SOURCES.md; retain it as `blastnet_phi05.zip` inside dns_full/. All 80 archive members were verified against the official inventory, CRCs and recorded hashes. All 75 field arrays contained finite values. The center-plane NPZ contains 15 fields across five snapshots, each with shape (5,651,401), float32 and z index 100 (z = 0). Grid coordinates and time values are provided.

Use `verify_full.py` and `make_full_slices.py` with their documented input arguments; NumPy is required for extraction. The JSON files record field ranges and hashes. Raw small negative mass-fraction values were preserved, not clipped.
