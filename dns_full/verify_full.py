import hashlib,json,pathlib,zipfile
here=pathlib.Path(__file__).resolve().parent
inv=json.loads((here/"kaggle_inventory.json").read_text())
assert not inv.get("nextPageToken")
expected={x["name"]:x["totalBytes"] for x in inv["datasetFiles"]}
assert len(expected)==80
archive=here/"blastnet_phi05.zip"
assert archive.stat().st_size==11949180786, "official archive size"
sha=hashlib.sha256()
md5=hashlib.md5(usedforsecurity=False)
with archive.open("rb") as fp:
    for block in iter(lambda: fp.read(8*1024*1024),b""):
        sha.update(block); md5.update(block)
assert md5.hexdigest()=="dd2c166e78ab9b65505a5771e45d07bd", "official GCS Content-MD5"
archive_sha=sha.hexdigest()
with zipfile.ZipFile(archive) as z:
    entries=[x for x in z.infolist() if not x.is_dir()]
    assert len(entries)==len(expected)
    assert {x.filename:x.file_size for x in entries}==expected
    files=[]
    for entry in entries:
        with z.open(entry) as fp:
            sha=hashlib.file_digest(fp,"sha256").hexdigest()
        files.append({"name":entry.filename,"raw_bytes":entry.file_size,"compressed_bytes":entry.compress_size,"crc32":f"{entry.CRC:08x}","sha256":sha})
report={"dataset":"blastnet/premixed-flame-slot-burner-dns-h2air-phi05","version":1,"zip_bytes":archive.stat().st_size,"raw_bytes":sum(expected.values()),"zip_sha256":archive_sha,"zip_md5_matched_official_gcs":md5.hexdigest(),"verified_files":len(files),"files":files}
print(json.dumps(report,indent=2))
