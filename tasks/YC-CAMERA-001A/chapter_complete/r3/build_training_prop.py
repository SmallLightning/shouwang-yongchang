"""Neutral, replaceable training prop. Units here are the ACT-R2 hand socket's model units."""
from pathlib import Path
import runpy
r=Path(__file__).resolve().parent
kit=runpy.run_path(str(r.parents[1]/'battle/make_units.py'))
export=kit['export'];box=kit['box'];out=r/'props';out.mkdir(exist_ok=True)
export.__globals__['OUT']=out
parts=[box(0,0,-.025,.075,.085,.29,'624533'),
       box(0,0,.15,.22,.08,.065,'a58454'),
       box(0,0,.64,.115,.052,.93,'a4afb0'),
       box(.012,0,1.16,.087,.048,.16,'b9c0b8'),
       box(.025,0,1.27,.047,.038,.065,'b9c0b8')]
export('PLACEHOLDER_hand_blade',parts)