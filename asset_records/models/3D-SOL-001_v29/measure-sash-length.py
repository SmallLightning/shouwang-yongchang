
"""Record normalized projected skirt and sash landmarks for the front camera."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

root=Path(sys.argv[1])
low_belt=(550,729)
skirt_y=424
manual_sources={
    "main_v02_front":{"belt_ends_x":[213,298],"skirt_y":321,"short_tip_y":335,"long_tip_y":364},
    "clothing_v01_front":{"belt_ends_x":[131,266],"skirt_y":340,"short_tip_y":356,"long_tip_y":398},
}
def ratios(row):
    a,b=row["belt_ends_x"]
    return {part:round((row[part+"_tip_y"]-row["skirt_y"])/(b-a),4) for part in ("short","long")}
for row in manual_sources.values():
    row["relative_tip_below_skirt"]=ratios(row)
observed={}
for label in ("OLD","NEW"):
    path=root/"frames"/f"IDLE_FRONT_{label}.png"
    with Image.open(path) as img:
        rgb=np.asarray(img.convert("RGB")).astype(int)
    row={"belt_ends_x":list(low_belt),"skirt_y":skirt_y}
    row["lower_band_width_px"]={}
    for key,x0,x1 in (("short",604,669),("long",672,730)):
        y0,y1=365,577
        v=rgb[y0:y1,x0:x1]
        mask=(v[:,:,0]>=205)&(v[:,:,1]>=185)&(v[:,:,2]>=140)&(v[:,:,0]-v[:,:,1]<55)
        mask_rows=np.flatnonzero(np.count_nonzero(mask,axis=1)>=3)
        assert len(mask_rows)>8
        row[key+"_tip_y"]=int(mask_rows[-1]+y0)
        last=int(mask_rows[-1])
        widths=np.count_nonzero(mask[max(0,last-10):last-3],axis=1)
        row["lower_band_width_px"][key]=int(np.median(widths))
    row["relative_tip_below_skirt"]=ratios(row)
    row["image_sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
    observed["v28" if label=="OLD" else "v29"]=row
record={"method":"Signed pixel drop from the visible lower jacket hem to each tab tip, normalized by waist wrap width in the same frontal image.",
        "reference_landmarks":"Approximate visible endpoints in both candidate sheets, manually read.",
        "model_landmarks":"Hem and belt endpoints are annotated once on the same camera. Tab tips are found from linen-colored rows in fixed neighborhoods.",
        "reference":manual_sources,"runtime":observed}
(root/"LENGTH_LANDMARKS.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
