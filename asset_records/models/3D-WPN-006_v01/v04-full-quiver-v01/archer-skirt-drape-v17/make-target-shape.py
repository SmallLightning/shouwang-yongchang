"""Make the static editable shape endpoints from the fitted vertex map."""
import json
from pathlib import Path
import sys

neutral,output,*maps=map(Path,sys.argv[1:])
document=json.loads(neutral.read_bytes())
for config in maps:
    fit=json.loads(config.read_bytes())
    e=next(element for element in document["elements"] if element["name"]==fit["panel"])
    assert set(e["vertices"])==set(fit["local_target_delta_BB"])
    for key,delta in fit["local_target_delta_BB"].items():
        e["vertices"][key]=[round(a+b,8) for a,b in zip(e["vertices"][key],delta,strict=True)]
output.write_text(json.dumps(document,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")

