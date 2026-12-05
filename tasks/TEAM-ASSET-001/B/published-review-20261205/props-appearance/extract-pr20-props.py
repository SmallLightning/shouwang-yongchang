"""Extract the first-round independent props and exact reference boards from PR #20."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys

HEAD = "5094230a73f653a0e32413176f2a62206837d970"
ITEMS = ["WPN002", "WPN003", "WPN004", "WPN005", "WPN006", "WPN007", "WPN008", "BAT003"]

def main(repo, stage):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])
    records = {}
    for key in ITEMS:
        identifier = "3D-" + key[:3] + "-" + key[3:]
        rpath = f"asset_records/models/{identifier}_v01"
        files = git("ls-tree", "--name-only", f"{HEAD}:{rpath}").decode().splitlines()
        model, = [n for n in files if n.endswith(".glb")]
        refs = [n for n in files if n.startswith("REFERENCE_") and n.endswith(".png")]

        def extract(relative,label):
            data = git("cat-file", "blob", f"{HEAD}:{rpath}/{relative}")
            dest = stage / label
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return sha256(data).hexdigest()

        assert refs and any(f.startswith("REFERENCE_DRAFT") for f in refs)
        records[key] = {
            "id": identifier, "directory": rpath, "model_file": model,
            "glb_sha256": extract(model, f"{key}.glb"),
            "reference_sha256": {n: extract(n, f"references/{key}/{n}") for n in refs},
        }
        path=stage/(key+".glb")
        g=path.read_bytes()
        assert g[:4]==b"glTF"
        n=struct.unpack_from("<I",g,12)[0]
        metadata=json.loads(g[20:20+n])
        records[key]["mesh_names"]=[m.get("name","") for m in metadata["meshes"]]
        records[key]["root_nodes"]=[metadata["nodes"][i].get("name","") for i in metadata["scenes"][0]["nodes"]]
        print(key, len(metadata["meshes"]), records[key]["root_nodes"], records[key]["mesh_names"])
    (stage/"PR20_PROP_INPUTS.json").write_text(json.dumps({"commit":HEAD,"objects":records},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
