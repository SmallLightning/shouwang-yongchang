"""Measure a single front-view landmark using the same rule in each image; not a pass score."""
from pathlib import Path
import sys,json
from PIL import Image
import numpy as np
ref,work=map(Path,sys.argv[1:])
e_ref=[(178,236,203,257),(260,236,285,257)]
e_game=[(536,391,570,417),(712,391,748,417)]
m={}
def measure(path,x,eyes,window):
 a=np.array(Image.open(path).convert('RGB')).astype(int)
 eye=[]
 for x0,y0,x1,y1 in eyes:
  r,g,b=a[y0:y1,x0:x1].transpose(2,0,1)
  py,px=np.where((r<75)&(g<61)&(b<65))
  eye.append([float(px.mean()+x0),float(py.mean()+y0)])
 # Follow the connected forehead skin up from the middle of the forehead. A separately exposed
 # skin slit farther up within the hair cannot set this landmark.
 r,g,b=a[:,x].T
 skin=(r>145)&(r-g>22)&(g-b>13)
 top=window[1]
 assert skin[top]
 while top>window[0] and skin[top-1]:top-=1
 eye_y=(eye[0][1]+eye[1][1])/2
 distance=abs(eye[1][0]-eye[0][0])
 return {'center_x':x,'eye_dark_regions_xyxy':eyes,'eye_dark_centroids_xy':eye,'first_contiguous_forehead_row':top,'eye_midline_y':eye_y,'eye_horizontal_distance_px':distance,'forehead_to_eye_in_eye_spans':(eye_y-top)/distance}
m['reference']=measure(ref,233,e_ref,(110,196))
m['v32']=measure(work/'frames'/'HEAD_FRONT_OLD.png',640,e_game,(142,337))
m['intermediate_v33']=measure(work/'INTERMEDIATE_FRONT.png',640,e_game,(142,337))
m['final_v33']=measure(work/'frames'/'HEAD_FRONT_NEW.png',640,e_game,(142,337))
(work/'FRONT_LANDMARKS.json').write_text(json.dumps({'method':'Central forehead to eye-line expressed in horizontal distance between dark eye-region centroids. Hand-defined front crop, threshold-dependent. No formal tolerance and no full similarity inference.','measurements':m},indent=2)+'\n',encoding='utf-8')
print({k:round(z['forehead_to_eye_in_eye_spans'],3) for k,z in m.items()})
