"""Author the vetted five-stage CrossArms path while preserving the asset rig."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from uuid import NAMESPACE_URL,uuid5

POSES={
    "UpperArmL":([69.05952,23.29699,-9.50250],[68.64157,-19.31330,5.79310]),
    "ForearmL":([16.19437,60.99521,-29.24383],[-16.70848,-45.44427,51.93349]),
    "UpperArmR":([70.69594,-29.13545,41.53393],[81.50924,21.81590,-12.13995]),
    "ForearmR":([15.33035,31.59484,-44.27595],[116.00904,-71.78680,-156.12725]),
}


def tracks(data):
    cross,=(clip for clip in data["animations"] if clip["name"]=="CrossArms")
    for name in POSES:
        track,=(n for n in cross["animators"].values() if n["name"]==name)
        yield name,track


def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    before=json.loads(args.source.read_bytes())
    model=deepcopy(before)
    for name,track in tracks(model):
        old=sorted(track["keyframes"],key=lambda frame:frame["time"])
        assert [frame["time"] for frame in old]==[0,.5,1]
        assert set(frame["channel"] for frame in old)=={"rotation"}
        lead,hold=POSES[name]
        first,last=deepcopy(old[0]),deepcopy(old[-1])
        if name.startswith("UpperArm"):
            amount="-1.4" if name.endswith("L") else "1.4"
            for frame in (first,last):
                assert frame["data_points"]==[{"x":"0","y":"0","z":"0"}]
                frame["data_points"][0]["z"]=amount
        updated=[first]
        for t,angles in ((.22,lead),(.44,hold),(.56,hold),(.78,lead)):
            new=deepcopy(old[1])
            new.update(time=t,interpolation="linear",
                       uuid=str(uuid5(NAMESPACE_URL,f"yongchang/enm004/v22/crossarms/{name}/{t}")))
            new["data_points"]=[dict(zip("xyz",map(str,angles)))]
            updated.append(new)
        track["keyframes"]=updated+[last]
    reverted=deepcopy(model)
    orig=dict(tracks(before))
    for name,t in tracks(reverted):
        t["keyframes"]=orig[name]["keyframes"]
    assert reverted==before
    args.output.write_text(json.dumps(model,ensure_ascii=False,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
