"""Create compact central z-plane arrays directly from official ZIP; no raw extraction."""
import pathlib, zipfile, numpy as np, json
here=pathlib.Path(__file__).resolve().parent
j=json.loads((here/"official_metadata.json").read_text())
g=j["global"]; dims=tuple(g["Nxyz"]); center=dims[2]//2
fields={}; qc={}
with zipfile.ZipFile(here/"blastnet_phi05.zip") as z:
    coord={f"{k}_m": np.frombuffer(z.read(n.removeprefix("./")),dtype="<f4") for k,n in g["grid"].items()}
    assert tuple(len(coord[f"{k}_m"]) for k in "xyz")==dims
    for k,a in coord.items():
        assert np.isfinite(a).all() and (np.diff(a)>0).all()
    coord["z_m"]=coord["z_m"][center]
    coord["time_s"]=np.array([s["time [s]"] for s in j["local"]])
    for v in g["variables"]:
        planes=[]
        for s in j["local"]:
            p=s[v+" filename"].removeprefix("./")
            a=np.frombuffer(z.read(p),dtype="<f4").reshape(dims)
            assert np.isfinite(a).all(), p
            plane=a[:,:,center].copy()
            qc[p]={"raw_shape":dims,"raw_min":float(a.min()),"raw_max":float(a.max()),"raw_nonfinite":0,"slice_min":float(plane.min()),"slice_max":float(plane.max())}
            planes.append(plane)
            del a
        fields[v]=np.stack(planes)
    assert len(fields)==15 and len(qc)==75
    out=here/"BLASTNet_phi05_15_alan_merkez_kesitler.npz"
    part=out.with_suffix(".part")
    with part.open("wb") as fp:
        np.savez_compressed(fp,**coord,**fields)
    with np.load(part,allow_pickle=False) as reread:
        assert set(reread.files)==set(coord|fields)
        for k,a in (coord|fields).items():
            assert np.array_equal(reread[k],a) and reread[k].dtype==a.dtype,k
    part.replace(out)
    (here/"all_fields_qc.json").write_text(json.dumps({"shape_time_xy":list(next(iter(fields.values())).shape),"z_index":center,"z_m":float(coord["z_m"]),"fields":qc},indent=2))
    print(out,out.stat().st_size)
