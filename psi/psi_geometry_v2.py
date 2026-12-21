"""PSI v2: background, empirical vertical illumination correction, square-pixel crop.

Put this file beside psi_prepare.py and psi_empirical.py in the repository's psi/
directory. Original, signed B16 inputs and verified background means are required.
The empirical signal profile is not a measured laser-sheet calibration.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

import numpy as np
from PIL import Image
from psi_prepare import file_md5, members, read_b16, preprocess
from psi_empirical import read_conditions, row_profile

SOURCE_DOI = "10.5281/zenodo.19232160"
SOURCE_URL = "https://doi.org/" + SOURCE_DOI
SOURCE_MD5 = "cc575dd110b4e8c7688504ee5c5bff03"
OUT_W, OUT_H = 512, 256
EXPECTED_CASES = set(range(1, 36)) - {17}
EXPECTED_FRAMES = 24400
PRIMARY = "empirical_row_gain"
CONTROL = "background_only"
GEOMETRY_VERSION = "psi-square-v2"
GEOMETRY_FIELDS = [
    "experiment", "native_width", "native_height", "native_nominal_mm_per_pixel",
    "crop_x0", "crop_y0", "crop_x1_exclusive", "crop_y1_exclusive", "crop_width",
    "crop_height", "output_width", "output_height", "source_pixels_per_output_x",
    "source_pixels_per_output_y", "output_nominal_mm_per_pixel_x",
    "output_nominal_mm_per_pixel_y", "legacy_pitch_x_over_y",
    "legacy_pitch_anisotropy_percent", "corrected_pitch_x_over_y",
    "crop_mode", "pixel_pitch_assumption",
]


def square_geometry(w: int, h: int, pitch: float) -> dict:
    """Largest centered integer 2:1 crop; half-open raw-camera coordinates.

    The documented scalar nominal calibration is used in both source directions
    (camera binning is 2×2). Thus exact equal index scaling preserves nominally
    square physical sampling; unknown lens distortion is not calibrated here.
    """
    if not (w > 1 and h > 0 and math.isfinite(pitch) and pitch > 0):
        raise ValueError("Invalid camera shape or scalar calibration")
    crop_h = min(h, w // 2)
    crop_w = 2 * crop_h
    x0 = (w - crop_w) // 2
    y0 = (h - crop_h) // 2
    x1, y1 = x0 + crop_w, y0 + crop_h
    sx, sy = crop_w / OUT_W, crop_h / OUT_H
    if sx != sy:
        raise AssertionError("Non-isotropic resampling")
    old_ratio = (w / OUT_W) / (h / OUT_H)
    return dict(
        native_width=w, native_height=h, native_nominal_mm_per_pixel=pitch,
        crop_x0=x0, crop_y0=y0, crop_x1_exclusive=x1, crop_y1_exclusive=y1,
        crop_width=crop_w, crop_height=crop_h, output_width=OUT_W, output_height=OUT_H,
        source_pixels_per_output_x=sx, source_pixels_per_output_y=sy,
        output_nominal_mm_per_pixel_x=pitch * sx, output_nominal_mm_per_pixel_y=pitch * sy,
        legacy_pitch_x_over_y=old_ratio, legacy_pitch_anisotropy_percent=100 * abs(old_ratio - 1),
        corrected_pitch_x_over_y=1.0, crop_mode="centered_maximal_integer_2_to_1",
        pixel_pitch_assumption="nominal scalar calibration; isotropic source pixels assumed",
    )


def crop_boundary_qc(samples, g):
    """Descriptive positive background-subtracted signal fraction cropped away.

    Positive camera noise can contribute; this is NOT a segmented-flame measure
    or an exclusion test. The primary data must not be interpreted as capturing
    the entire flame at a cropped image boundary.
    """
    x0, y0, x1, y1 = crop_roi(g)
    lost = []
    for signal in samples:
        if signal.shape != (g["native_height"], g["native_width"]):
            raise ValueError("QC sample has inconsistent geometry")
        pos = np.maximum(signal, 0).astype(np.float64)
        total = pos.sum()
        if total > 0:
            omitted = total - pos[y0:y1, x0:x1].sum()
            lost.append(max(0.0, min(1.0, float(omitted / total))))
    if not lost:
        raise ValueError("No positive sample intensity for crop boundary QC")
    return dict(
        sampled_frames=len(samples), positive_signal_frames=len(lost),
        omitted_positive_signal_fraction_min=min(lost),
        omitted_positive_signal_fraction_median=float(np.median(lost)),
        omitted_positive_signal_fraction_max=max(lost),
        omitted_positive_signal_fraction_per_sample=lost,
        interpretation="descriptive signal loss only; positive camera noise contributes; exclude boundary-touching flame segments from curvature analysis",
    )


def crop_roi(g: dict) -> list[int]:
    return [g["crop_x0"], g["crop_y0"], g["crop_x1_exclusive"], g["crop_y1_exclusive"]]


def corrected_frame(raw, bkg, profile, g):
    if raw.shape != (g["native_height"], g["native_width"]):
        raise ValueError("Camera shape differs from crop geometry")
    x0, y0, x1, y1 = crop_roi(g)
    if (x1 - x0) != 2 * (y1 - y0):
        raise ValueError("Refusing non-2:1 ROI")
    return preprocess(raw, bkg, profile, (x0, y0, x1, y1))


def expected_count(run):
    return 800 if run <= 2 else 1000 if run <= 11 else 600


def write_zip_member(z, member, content):
    # Stable metadata; no host time embedded in archives.
    info = zipfile.ZipInfo(member, date_time=(2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_STORED
    z.writestr(info, content)


def encode_png(im):
    with io.BytesIO() as buf:
        Image.fromarray(im).save(buf, format="PNG", compress_level=6)
        return buf.getvalue()


def process(a):
    if not 1 <= a.jobs <= 8 or a.frames_per_run < 0:
        raise ValueError("Invalid jobs or frames-per-run")
    if file_md5(a.raw) != SOURCE_MD5:
        raise ValueError("Source archive MD5 differs from published Zenodo value")
    cases = read_conditions(a.conditions)
    if set(cases) != EXPECTED_CASES:
        raise ValueError("Condition list does not match 34 eligible experiments")
    selected = sorted(set(a.run or cases))
    if not set(selected) <= set(cases):
        raise ValueError("Ineligible conditions selected")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Output directory must be new/empty; no legacy archive reuse")
    all_audit = []
    with zipfile.ZipFile(a.raw) as src, np.load(a.means, allow_pickle=False) as means, \
            (out / "manifest.csv").open("w", newline="") as m, \
            (out / "image_geometry.csv").open("w", newline="") as geom:
        wr = csv.writer(m)
        wr.writerow(["run", "frame", "source_b16", "source_crc32", "variant", "min", "max",
                     "output", "overlap", "geometry_version", "output_nominal_mm_per_pixel"])
        gw = csv.DictWriter(geom, GEOMETRY_FIELDS)
        gw.writeheader()
        idx = members(src, "Plif")
        for k in selected:
            case = dict(cases[k])
            h, w = case["raw_shape_hw"]
            geometry = square_geometry(w, h, case["nominal_raw_mm_per_pixel"])
            case["nominal_output_mm_per_pixel_xy"] = [
                geometry["output_nominal_mm_per_pixel_x"],
                geometry["output_nominal_mm_per_pixel_y"],
            ]
            gw.writerow(dict(experiment=k, **geometry))
            name = f"EXP_{k:02d}"
            bkg = means[name]
            frames = sorted(idx[k])
            if len(frames) != expected_count(k) or frames != list(range(1, expected_count(k) + 1)):
                raise ValueError(f"Unexpected source frame IDs for {name}: {len(frames)}")
            if bkg.shape != (h, w) or not np.isfinite(bkg).all():
                raise ValueError(f"Invalid background for {name}")
            sample_indices = np.unique(np.linspace(0, len(frames) - 1, min(32, len(frames)), dtype=int))
            sample_frames = [frames[j] for j in sample_indices]
            def read(j):
                return read_b16(src.read(idx[k][j]), w, h)
            # Estimate a robust full-native-field profile and correct first, crop second.
            # Empirical row profile is based on fluorescence, not an independent flat field.
            # A failed estimate stops the run rather than labelling an uncorrected output as corrected.
            samples = [read(j).astype(np.float32) - bkg for j in sample_frames]
            gain, low = row_profile(samples)
            boundary_qc = crop_boundary_qc(samples, geometry)
            variants = {PRIMARY: gain, CONTROL: np.ones(h)}
            if a.frames_per_run:
                frames = [frames[j] for j in np.unique(np.linspace(0, len(frames) - 1, min(a.frames_per_run, len(frames)), dtype=int))]
            extrema = {v: [float("inf"), float("-inf"), 0] for v in variants}
            meta = dict(
                geometry_version=GEOMETRY_VERSION, conditions=case, geometry=geometry,
                source_doi=SOURCE_DOI, source_archive_md5=SOURCE_MD5, gain=gain.tolist(),
                low_support_rows=np.flatnonzero(low).tolist(), profile_frames=sample_frames,
                crop_boundary_qc=boundary_qc,
                roi_xyxy=crop_roi(geometry), source_frames=expected_count(k), processed_frames=len(frames),
                variant_counts={v: len(frames) for v in variants}, primary_variant=PRIMARY, control_variant=CONTROL,
                profile_kind="empirical row q90; not independent optical flat-field",
                crop_kind="geometry-only centered crop; not recovered 2024 physical ROI",
                verified_frame_overlap=False,
            )
            dz = out / f"{name}.zip"
            def encode(j):
                raw = read(j)
                result = []
                for variant, profile in variants.items():
                    image, lo, hi = corrected_frame(raw, bkg, profile, geometry)
                    if not (np.isfinite(lo) and np.isfinite(hi) and hi > lo and image.min() != image.max()):
                        raise ValueError(f"Constant or nonfinite image {name}/{j}/{variant}")
                    result.append((variant, f"{variant}/{j:04d}.png", lo, hi, encode_png(image)))
                return j, result
            with zipfile.ZipFile(dz, "w") as dst, ThreadPoolExecutor(max_workers=a.jobs) as pool:
                for offset in range(0, len(frames), max(8, 4*a.jobs)):
                    for j, entries in pool.map(encode, frames[offset:offset + max(8, 4*a.jobs)]):
                        for variant, member, lo, hi, data in entries:
                            ex = extrema[variant]
                            ex[0], ex[1] = min(ex[0], lo), max(ex[1], hi)
                            write_zip_member(dst, member, data)
                            wr.writerow([k, j, idx[k][j], f"{src.getinfo(idx[k][j]).CRC:08x}", variant, lo, hi,
                                         dz.name + "/" + member, "unverified_at_frame_level", GEOMETRY_VERSION,
                                         geometry["output_nominal_mm_per_pixel_x"]])
                meta["qc_pre_min_max_constant_count"] = extrema
                write_zip_member(dst, "profile.json", json.dumps(meta, indent=2).encode())
            all_audit.append(dict(run=k, archive=dz.name, bytes=dz.stat().st_size, shape_hw=[OUT_H, OUT_W], **meta))
            m.flush()
            geom.flush()
            (out / "audit.json").write_text(json.dumps(all_audit, indent=2))
            print(f"{name}: {len(frames)} frames, {2*len(frames)} square-pixel PNGs; {dz.stat().st_size/1e6:.1f} MB", flush=True)
    if not a.run and not a.frames_per_run and sum(r["processed_frames"] for r in all_audit) != EXPECTED_FRAMES:
        raise ValueError("Unexpected total source frame count")
    return out


def validate(out, require_complete=True):
    out = Path(out)
    audit = json.loads((out/"audit.json").read_text())
    geometries = {}
    by = {}
    with (out/"manifest.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            k = int(row["run"])
            by.setdefault(k, []).append(row)
    with (out/"image_geometry.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            k = int(row["experiment"])
            if k in geometries:
                raise ValueError("Duplicate geometry")
            geometries[k] = row
    runs = {r["run"] for r in audit}
    if len(runs) != len(audit) or runs != set(by) or runs != set(geometries):
        raise ValueError("Audit/manifest/geometry run mismatch")
    if require_complete and runs != EXPECTED_CASES:
        raise ValueError("Full validation requires all 34 eligible experiments")
    csv_fields = ["experiment","file","bytes","original_frames","background_only_png","empirical_png","flagged_rows","sha256"]
    per = []
    with (out/"file_inventory.csv").open("w", newline="") as inv:
        iw = csv.DictWriter(inv, csv_fields)
        iw.writeheader()
        for row in audit:
            k, name, g = row["run"], row["archive"], row["geometry"]
            if g != square_geometry(g["native_width"], g["native_height"], g["native_nominal_mm_per_pixel"]):
                raise ValueError("Geometry differs from isotropic crop specification")
            if any(str(g[f]) != geometries[k][f] for f in GEOMETRY_FIELDS if f!="experiment"):
                raise ValueError("Geometry CSV differs from archive geometry")
            if row["geometry_version"] != GEOMETRY_VERSION or row["primary_variant"] != PRIMARY:
                raise ValueError("Wrong dataset revision or primary variant")
            gain, low = np.asarray(row["gain"]), row["low_support_rows"]
            if len(gain) != g["native_height"] or not np.isfinite(gain).all() or np.any(gain <= 0) or np.allclose(gain, 1):
                raise ValueError("Missing nontrivial empirical correction")
            if any(j < 0 or j >= len(gain) or gain[j] != 1 for j in low):
                raise ValueError("Incorrect low-support correction")
            if require_complete and row["processed_frames"] != expected_count(k):
                raise ValueError("Incomplete source frame count")
            required = {}
            counts = Counter()
            srcs = {}
            for x in by[k]:
                archive, member = x["output"].split("/",1)
                j, variant = int(x["frame"]), x["variant"]
                if archive != name or variant not in {PRIMARY, CONTROL} or member != f"{variant}/{j:04d}.png" or member in required:
                    raise ValueError("Invalid manifest member")
                if x["geometry_version"] != GEOMETRY_VERSION or float(x["output_nominal_mm_per_pixel"]) != g["output_nominal_mm_per_pixel_x"]:
                    raise ValueError("Wrong manifest geometry")
                if not (math.isfinite(float(x["max"])) and math.isfinite(float(x["min"])) and float(x["max"]) > float(x["min"])):
                    raise ValueError("Constant manifest image")
                source = (x["source_b16"], x["source_crc32"])
                if j in srcs and srcs[j] != source:
                    raise ValueError("Paired variants have differing source frames")
                srcs[j] = source
                required[member] = x
                counts[variant] += 1
            if counts != Counter({PRIMARY:row["processed_frames"], CONTROL:row["processed_frames"]}) or len(srcs) != row["processed_frames"]:
                raise ValueError("Missing paired variants")
            if require_complete and set(srcs) != set(range(1, expected_count(k)+1)):
                raise ValueError("Wrong source frame IDs")
            path = out/name
            size = path.stat().st_size
            if size != row["bytes"]:
                raise ValueError("Archive size differs from producer audit")
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                if len(names) != len(required)+1 or set(names) != set(required)|{"profile.json"}:
                    raise ValueError("Wrong archive member set")
                meta = json.loads(z.read("profile.json"))
                if meta != {key:value for key,value in row.items() if key not in {"run","archive","bytes","shape_hw"}}:
                    raise ValueError("Archive profile differs from audit")
                for member in required:
                    # zipfile.read checks CRC. PIL verifies structure; loading confirms nonconstant image.
                    data = z.read(member)
                    with Image.open(io.BytesIO(data)) as im:
                        if im.mode != "L" or im.format != "PNG" or im.size != (OUT_W,OUT_H):
                            raise ValueError("Wrong image format, mode or dimensions")
                        im.verify()
                    with Image.open(io.BytesIO(data)) as im:
                        lo, hi = im.getextrema()
                        if lo == hi:
                            raise ValueError("Constant output")
            with path.open("rb") as f:
                sha = hashlib.file_digest(f, "sha256").hexdigest()
            info = dict(experiment=k,file=name,bytes=size,original_frames=row["processed_frames"],
                        background_only_png=counts[CONTROL],empirical_png=counts[PRIMARY],
                        flagged_rows=len(low),sha256=sha)
            iw.writerow(info)
            per.append(dict(info,geometry=g,crop_boundary_qc=row["crop_boundary_qc"]))
            print(f"EXP_{k:02d}: validated {len(required)} PNGs, geometry and ZIP member set",flush=True)
    q = dict(
        geometry_version=GEOMETRY_VERSION, experiments=len(per), raw_frame_count=sum(x["original_frames"] for x in per),
        png_count=sum(x["background_only_png"]+x["empirical_png"] for x in per),
        all_png_crc_mode_size_ok=True, all_output_nominal_square_pixels=True,
        primary_variant=PRIMARY, control_variant=CONTROL, independent_optical_calibration=False,
        exact_published_roi_recovered=False, per_condition=per,
        total_zip_bytes=sum(x["bytes"] for x in per),
    )
    if require_complete and (q["raw_frame_count"],q["png_count"]) != (EXPECTED_FRAMES,2*EXPECTED_FRAMES):
        raise ValueError("Dataset totals differ from expected")
    (out/"quality_checks.json").write_text(json.dumps(q,indent=2))
    print({k:v for k,v in q.items() if k!="per_condition"})
    return q


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest="command",required=True)
    a=commands.add_parser("process")
    a.add_argument("raw");a.add_argument("means");a.add_argument("conditions");a.add_argument("out")
    a.add_argument("--run",type=int,action="append");a.add_argument("--frames-per-run",type=int,default=0)
    a.add_argument("--jobs",type=int,default=4)
    b=commands.add_parser("validate");b.add_argument("out");b.add_argument("--allow-subset",action="store_true")
    ns=p.parse_args()
    if ns.command=="process":
        process(ns)
    else:
        validate(ns.out,not ns.allow_subset)

if __name__=="__main__":
    main()
