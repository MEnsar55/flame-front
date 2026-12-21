"""Replace only draft-era URLs in the already validated PSI v2 metadata."""
import argparse
import csv
import copy
import hashlib
import io
import json
import pathlib
import zipfile

ROOT = "https://github.com/MEnsar55/flame-front/releases/download/phase1-data-v2/"
NAMES = {"file_inventory.csv", "PSI_v2_validation.zip"}
SOURCE = pathlib.Path("psi/processed/file_inventory.csv")

def digest(p):
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()

def assets(p):
    r = json.loads(p.read_text())
    assert r["tag_name"] == "phase1-data-v2" and not r["draft"] and r["id"] == 490809389
    a = {x["name"]: x for x in r["assets"]}
    assert len(a) == 42
    return a

def assert_asset(path, a):
    assert path.stat().st_size == a["size"] and digest(path) == a["digest"], path.name

def read_csv(bs):
    return list(csv.DictReader(io.StringIO(bs.decode("utf-8"))))

def prepare(a, old, new, source):
    assert all(n in a for n in NAMES)
    for n in NAMES:
        assert_asset(old / n, a[n])
    original = (old / "file_inventory.csv").read_bytes()
    corrected = source.read_bytes()
    rows, fixed = read_csv(original), read_csv(corrected)
    assert len(rows) == len(fixed) == 34
    for prior, row in zip(rows, fixed):
        assert {k:v for k,v in prior.items() if k != "release_url"} == {k:v for k,v in row.items() if k != "release_url"}
        n = row["file"]
        assert row["release_url"] == ROOT + n == a[n]["browser_download_url"]
        assert a[n]["digest"] == "sha256:" + row["sha256"] == "sha256:" + row["release_sha256"]
        assert a[n]["size"] == int(row["bytes"])
    assert {x["file"] for x in fixed} == {n for n in a if n.startswith("EXP_") and n.endswith(".zip")}
    assert sum(int(x["original_frames"]) for x in fixed) == 24400
    new.mkdir(exist_ok=True)
    (new / "file_inventory.csv").write_bytes(corrected)
    with zipfile.ZipFile(old / "PSI_v2_validation.zip") as src:
        assert src.testzip() is None
        assert src.read("file_inventory.csv") == original
        with zipfile.ZipFile(new / "PSI_v2_validation.zip", "w") as dst:
            for info in src.infolist():
                dst.writestr(copy.copy(info), corrected if info.filename == "file_inventory.csv" else src.read(info.filename))
        with zipfile.ZipFile(new / "PSI_v2_validation.zip") as dst:
            assert dst.testzip() is None and dst.namelist() == src.namelist()
            for n in src.namelist():
                assert dst.read(n) == (corrected if n == "file_inventory.csv" else src.read(n))
    print("Prepared two metadata assets; 34 ZIPs and all noninventory validation members unchanged.")

def verify(before, after, new):
    assert set(before) == set(after)
    for n in before:
        if n in NAMES:
            assert_asset(new / n, after[n])
        else:
            assert all(before[n][key] == after[n][key] for key in ("id", "size", "digest")), n
    print("All 42 assets present: 40 unchanged, both corrected metadata assets verified.")

p=argparse.ArgumentParser()
p.add_argument("before", type=pathlib.Path)
p.add_argument("old", type=pathlib.Path)
p.add_argument("new", type=pathlib.Path)
p.add_argument("--source", type=pathlib.Path, default=SOURCE)
p.add_argument("--after",type=pathlib.Path)
x=p.parse_args()
before=assets(x.before)
if x.after:
    verify(before,assets(x.after),x.new)
else:
    prepare(before,x.old,x.new,x.source)
