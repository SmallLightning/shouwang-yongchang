"""Reuse the unit generator's palette/mesh format for the staged sword silhouette."""
from pathlib import Path
import runpy
R=Path(__file__).resolve().parent
source=R.parents[1]/'battle/make_units.py'
tools=runpy.run_path(str(source))
export=tools['export']
export.__globals__['OUT']=R/'memory_props'
export.__globals__['OUT'].mkdir(exist_ok=True)
box=tools['box']
export('stage-blade',[box(0,.06,0,.066,.18,.063,'71573d'),box(0,.15,0,.19,.04,.09,'a88e65'),
                      box(0,.45,0,.094,.57,.05,'c6c7b6'),box(.016,.75,0,.061,.11,.05,'d8d4bf')])
