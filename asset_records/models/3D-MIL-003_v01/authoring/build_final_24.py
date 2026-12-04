"""Reference-specific C package component candidates; unsigned dimensions are art samples."""
from voxel_author import *
from geometry_checks import audit,vertices
import ast,sys
ROOT=Path(__file__).resolve().parent
CUSTOM['cloth_olive']=('#7A7955','#686849','#8D8C65');CUSTOM_UV['cloth_olive']=[0,620,16,636]

def B(g,n,lo,hi,r='wood',rot=(0,0,0),pivot=None):return m.box(g,g['name']+'_'+n,lo,hi,r,rot,pivot)
def C(g,n,c,s,r='wood',rot=(0,0,0)):return m.cube(g,g['name']+'_'+n,c,s,r,rot)
def G(name):return m.group(name,(len(m.groups)*6.,0,0))
def beam(g,n,a,b,w=.10,r='wood'):return beam_between(m,g,g['name']+'_'+n,a,b,w,r)
def ring(g,n,cx,cy,z,w=.14,h=.16,t=.025,r='iron'):
 B(g,n+'L',[cx-w/2,cy-h/2,z],[cx-w/2+t,cy+h/2,z+t],r);B(g,n+'R',[cx+w/2-t,cy-h/2,z],[cx+w/2,cy+h/2,z+t],r)
 for k,s in enumerate([-1,1]):B(g,n+str(k),[cx-w/2+t,cy+s*(h-t)/2-t/2,z],[cx+w/2-t,cy+s*(h-t)/2+t/2,z+t],r)
def platform(g,W=2.4,D=1.8,H=.4,wood=False):
 for x in [-W/2+.12,W/2-.12]:
  for z in [-D/2+.12,D/2-.12]:
   fz=min(.11,D/4-.02);B(g,f'foot{x}{z}',[x-.11,0,z-fz],[x+.11,min(.12,max(.04,H-.12)),z+fz],'stone')
   if H>.25:B(g,f'leg{x}{z}',[x-.07,.12,z-.07],[x+.07,H-.12,z+.07])
 for z in [-D/2+.07,D/2-.07]:B(g,'rim'+str(z),[-W/2,H-.12,z-.06],[W/2,H-.055,z+.06],'wood_dark' if wood else 'stone_dark')
 for i in range(7):
  x=-W/2+i*W/7;B(g,'deck'+str(i),[x,H-.055,-D/2],[x+W/7-.008,H,D/2],'wood' if wood else 'floor')
 for i in range(3):
  z=-D/2+.17+i*(D-.34)/2;B(g,'joist'+str(i),[-W/2+.23,H-.12,z-.025],[W/2-.23,H-.055,z+.025],'wood_dark')
def post(g,x,z,H=2.):
 n=str(x)+str(z);B(g,'base'+n,[x-.11,0,z-.11],[x+.11,.12,z+.11],'stone');B(g,'post'+n,[x-.07,.12,z-.07],[x+.07,H-.12,z+.07]);B(g,'cap'+n,[x-.1,H-.12,z-.1],[x+.1,H,z+.1],'wood_endgrain')
def timber_frame(g,W=2.8,D=1.8,H=2.):
 for x in [-W/2,W/2]:
  for z in [-D/2,D/2]:post(g,x,z,H)
 for z in [-D/2,D/2]:
  B(g,'header'+str(z),[-W/2+.1,H-.14,z-.055],[W/2-.1,H,z+.055])
  for x in [-1,1]:beam(g,f'brace{x}{z}',[x*(W/2-.07),H-.43,z],[x*(W/2-.38),H-.16,z],.075)
 for x in [-W/2,W/2]:B(g,'sideheader'+str(x),[x-.055,H-.14,-D/2+.1],[x+.055,H,D/2-.1])
def simple_roof(g,W=3.,D=2.,E=0.,H=.7,cloth=False):
 length=math.hypot(D/2,H-.10);pitch=math.degrees(math.atan2(H-.10,D/2))
 for side in [-1,1]:
  centre=np.array([0,E+(H-.1)/2,side*D/4]);normal=np.array([0,math.cos(math.radians(pitch)),side*math.sin(math.radians(pitch))])
  C(g,'pan'+str(side),centre,[W,.045,length-.08],'cloth' if cloth else 'tile_pan',[side*pitch,0,0])
  for i in range(max(5,round(W/.28))):
   x=-W/2+.06+i*(W-.12)/(max(5,round(W/.28))-1)
   if not cloth:
    for j in range(4):
     # Long local Z axis split into distinct raised tiles, all ends inset.
     a=-length/2+j*length/4+(.075 if j==0 else .015);b=-length/2+(j+1)*length/4-(.075 if j==3 else .015);cc=centre+normal*.045
     B(g,f'tile{side}_{i}_{j}',[x-.04,cc[1]-.016,cc[2]+a],[x+.04,cc[1]+.016,cc[2]+b],'tile_cap',[side*pitch,0,0],[x,cc[1],cc[2]])
  for i in range(5):C(g,f'rafter{side}_{i}',centre-normal*.073+np.array([-W/2+.1+i*(W-.2)/4,-.12*math.sin(math.radians(pitch)),side*.12*math.cos(math.radians(pitch))]),[.08,.08,length-.36],'wood_dark',[side*pitch,0,0])
 B(g,'ridge',[-W/2,E+H-.07,-.065],[W/2,E+H,.065],'cloth_blue' if cloth else 'ridge')
def wall(g,W=2.8,H=1.6,D=.22,corner=False):
 B(g,'stone_base',[-W/2,0,-D/2],[W/2,.16,D/2],'stone')
 B(g,'plaster',[-W/2+.16,.16,-D/2+.03],[W/2-.16,H-.16,D/2-.03],'plaster')
 for x in [-W/2+.08,W/2-.08]:B(g,'pier'+str(x),[x-.08,.16,-D/2],[x+.08,H-.16,D/2])
 B(g,'beam',[-W/2,H-.16,-D/2],[W/2,H-.08,D/2]);B(g,'tile_edge',[-W/2,H-.08,-D/2],[W/2,H,D/2],'tile_edge')
 if corner:
  B(g,'return_base',[-W/2,0,D/2],[-W/2+D,.16,W/2],'stone');B(g,'return_plaster',[-W/2+.03,.16,D/2],[-W/2+D-.03,H-.16,W/2-.16],'plaster');B(g,'return_end',[-W/2,.16,W/2-.16],[-W/2+D,H-.16,W/2]);B(g,'return_beam',[-W/2,H-.16,D/2],[-W/2+D,H-.08,W/2]);B(g,'return_cap',[-W/2,H-.08,D/2],[-W/2+D,H,W/2],'tile_edge')
def railing(g,W=2.2,H=.85):
 for x in [-W/2,W/2]:post(g,x,0,H)
 for y in [.18,H-.14]:B(g,'rail'+str(y),[-W/2+.1,y,-.055],[W/2-.1,y+.08,.055])
 for i in range(5):
  x=-W/2+.28+i*(W-.56)/4;B(g,'baluster'+str(i),[x-.025,.26,-.025],[x+.025,H-.14,.025])
def stair(g,N=8,W=1.1,rise=.18,tread=.26,stone=False):
 for i in range(N):
  z=i*tread;y=i*rise;B(g,'tread'+str(i),[-W/2,y,z],[W/2,y+rise,z+tread],'stone' if stone else 'wood_dark')
  for side in [-1,1]:B(g,'cheek'+str(i)+str(side),[side*(W/2+.055)-.05,y,z],[side*(W/2+.055)+.05,y+rise+.10,z+tread],'stone_dark' if stone else 'wood')
 # Horizontal treads never overlap; continuous backing is a separate recessed plane.
 for side in [-1,1]:B(g,'top_post'+str(side),[side*(W/2+.055)-.05,0,N*tread],[side*(W/2+.055)+.05,N*rise+.10,N*tread+.10],'stone_dark' if stone else 'wood')
def ladder(g,H=2.,W=.8,lean=.7):
 for x in [-W/2,W/2]:beam(g,'stringer'+str(x),[x,.08,lean],[x,H,0],.10)
 for i in range(8):
  y=.15+i*(H-.3)/7;z=lean*(1-(y-.08)/(H-.08));B(g,'rung'+str(i),[-W/2+.06,y-.035,z-.045],[W/2-.06,y+.035,z+.045])
 for x in [-W/2,W/2]:B(g,'foot'+str(x),[x-.09,0,lean-.09],[x+.09,.08,lean+.09],'stone')
def door(g,W=1.1,H=1.8):
 for i in range(6):B(g,'plank'+str(i),[i*W/6,0,-.045],[(i+1)*W/6-.007,H,.025],'wood')
 for y in [.12,H-.20]:B(g,'rear_brace'+str(y),[.03,y,-.09],[W-.03,y+.08,-.045],'wood_dark')
 for y in [.32,H-.4]:
  B(g,'hinge'+str(y),[-.025,y,-.005],[.09,y+.10,.045],'iron')
 B(g,'handle_plate',[W-.20,H*.43,.025],[W-.07,H*.43+.15,.045],'iron');ring(g,'handle',W-.135,H*.43+.015,.055,.10,.13,.02)
def gate(g,W=2.8,H=2.0,D=.55,roofed=True):
 opening=1.20
 for side in [-1,1]:
  xa=-W/2 if side<0 else opening/2+.14;xb=-opening/2-.14 if side<0 else W/2
  B(g,'stone_side'+str(side),[xa,0,-D/2],[xb,.18,D/2],'stone');B(g,'plaster_side'+str(side),[xa,.18,-D/2+.03],[xb,H-.15,D/2-.03],'plaster')
  x=side*(opening/2+.07);B(g,'jamb'+str(side),[x-.07,0,-D/2],[x+.07,H-.15,D/2],'wood')
 B(g,'lintel',[-W/2,H-.15,-D/2],[W/2,H,D/2],'wood')
 if roofed:simple_roof(g,W+.3,D+.4,H,H=.65)
def fortress(g,W=3.,H=2.5,D=.75,breach=False,unfinished=False):
 # Masonry course partition, exposed core and real openings, all faces retained.
 for row in range(10):
  y=row*.25;depth=D+.3 if row==0 else D+.15 if row==1 else D
  for col in range(10):
   x=-W/2+col*W/10;keep=True
   if breach and 1<=row<8 and abs(x+W/20)<(.6 if row<5 else .8-(row-5)*.15):keep=False
   if unfinished and row>3+col%4:keep=False
   if not keep:continue
   B(g,f'core{row}_{col}',[x,y,-depth/2+.10],[x+W/10-.008,y+.245,depth/2-.10],'wood' if unfinished or breach else 'stone_dark')
   for side in [-1,1]:B(g,f'face{row}_{col}_{side}',[x,y,side*(depth/2-.05)-.05],[x+W/10-.008,y+.245,side*(depth/2-.05)+.05],'stone_dark' if row<2 else 'stone')
 if not unfinished:
  B(g,'walkway',[-W/2,H,-D/2],[W/2,H+.10,D/2+.55],'floor')
  for i in range(5):
   x=-W/2+i*W/5;B(g,'merlon'+str(i),[x,H+.10,-D/2],[x+W/10,H+.55,-D/2+.22],'stone');B(g,'merloncap'+str(i),[x-.015,H+.55,-D/2-.015],[x+W/10+.015,H+.63,-D/2+.235],'stone_dark')
def rubble(g):
 for i,(x,z,h) in enumerate([(-.5,-.2,.30),(0,0,.45),(.45,.2,.20),(-.2,.45,.15),(.7,-.35,.12)]):B(g,'block'+str(i),[x,0,z],[x+.23,h,z+.22],'stone')
def finish():
 assert len({g['name'] for g in m.groups})==len(m.groups),'Duplicate component names'
 assert len({e['name'] for e in m.cubes})==len(m.cubes),'Duplicate cube names'
 if asset=='3D-FRT-001':
  for g in m.groups:
   if g['name'] not in ['outer_corner','inner_corner_return']:continue
   sign=1 if g['name']=='outer_corner' else -1
   for row in range(10):
    dep=1.05 if row==0 else .90 if row==1 else .75;za,zb=(dep/2,1.8) if sign>0 else (-1.8,-dep/2)
    for k in range(3):
     a=za+k*(zb-za)/3;b=za+(k+1)*(zb-za)/3-.008;B(g,f'return_course{row}_{k}',[-.9,row*.25,a],[-.9+dep,row*.25+.245,b],'stone_dark' if row<2 else 'stone')
   za,zb=(.925,1.8) if sign>0 else (-1.8,-.375);B(g,'return_walk',[-.9,2.5,za],[-.15,2.6,zb],'floor')
 if asset in ['3D-STG-004','3D-STG-005']:
  for e in m.cubes:
   if any(t in e['name'] for t in ['_pier','_beam','_return_end','_return_beam']):e['faces']=copy.deepcopy(role_template('iron' if asset=='3D-STG-005' else 'tile_cap',[1,1,.1])['faces'])
 hinges=[g['name'] for g in m.groups if g['name'] in ['door_leaf','candidate_sluice_leaf','courtyard_gate_leaf']]
 m.variant_info.extend({'variant':n,'candidate_hinge_axis':'+Y','interface':'unsigned/TBD'} for n in hinges)
 overlaps,_=audit(m.cubes)
 if overlaps:raise AssertionError((asset,[(x['first'],x['first_face'],x['second']) for x in overlaps[:12]]))
 m.rules+=['All dimensions of unregistered components are explicitly LOCAL ART SAMPLE sizes in logical H, not approved gameplay dimensions. Mounting, passage, collision, loading and interaction remain TBD.','Dedicated reference boards determine component roles and silhouette. Component gallery translations are for review only, not map placements.','Individual six-sided cuboids and authored shared wood/stone/cloth material atlas; no third-party textures, no map/NPC/story/runtime interface changes.']
 result=m.finish();p=m.folder/'DESIGN_CONTRACT.json';meta=json.loads(p.read_text(encoding='utf-8'));meta['hinge_groups']=hinges;p.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(result,flush=True)

def build(asset_id):
 global asset,m
 asset=asset_id;m=Model(asset)
 if asset=='3D-DET-009':
  g=G('screen_panel');wall(g,1.1,1.65,.12)
  # Replace wall infill with authored cloth, keep framed outline.
  for e in m.cubes:
   if e['name'].endswith('_plaster'):
    for f in e['faces'].values():f['uv']=CUSTOM_UV['cloth'][:]
    m.custom['cloth']=(e['name'],'south')
  for y in [.23,1.30]:
   for j in range(5):B(g,'fret'+str(y)+str(j),[-.36+j*.15,y,-.07],[-.29+j*.15,y+.07,-.045],'tile_cap')
  g=G('detachable_feet')
  for x in [-.4,.4]:B(g,'foot'+str(x),[x-.1,0,-.25],[x+.1,.12,.25]);B(g,'tenon'+str(x),[x-.045,.12,-.04],[x+.045,.24,.04])
  g=G('fold_hinge_sample');B(g,'left_stile',[-.16,0,-.06],[-.03,1.5,.06]);B(g,'right_stile',[.03,0,-.06],[.16,1.5,.06])
  for y in [.25,1.1]:B(g,'hinge'+str(y),[-.04,y,.06],[.04,y+.13,.10],'iron')
 elif asset in ['3D-DET-010','3D-FRT-007','3D-ENG-004']:
  g=G('stair_flight' if asset!='3D-ENG-004' else 'ladder_frame');(ladder if asset=='3D-ENG-004' else stair)(g)
  g=G('landing_platform');platform(g,H=.9,wood=asset!='3D-FRT-007')
  g=G('handrail' if asset!='3D-ENG-004' else 'interface_base');railing(g) if asset!='3D-ENG-004' else platform(g,H=.25)
  if asset=='3D-DET-010':ladder(G('fixed_ladder'))
  if asset=='3D-FRT-007':
   g=G('wall_socket');wall(g,2.,1.5,.35);B(g,'socket_shelf',[-.6,.50,.175],[.6,.62,.75],'wood_dark')
 elif asset=='3D-DET-008':
  g=G('temporary_board');wall(g,1.8,1.8,.18)
  # Timber board infill, independent from its frame.
  for e in m.cubes:
   if e['name'].endswith('_plaster'):
    t=role_template('wood',[1,1,.1]);e['faces']=copy.deepcopy(t['faces'])
  g=G('diagonal_support');timber_frame(g,1.5,.3,1.8);beam(g,'main_brace',[-.65,.2,0],[.65,1.55,0],.11)
  g=G('notched_cover');B(g,'upper',[-.9,.5,-.08],[.9,1.7,.08],'plaster');B(g,'left',[-.9,0,-.08],[-.3,.5,.08],'plaster');B(g,'right',[.3,0,-.08],[.9,.5,.08],'plaster')
  g=G('standard_wall_roof');wall(g,1.8,1.7,.18);simple_roof(g,2.1,.7,1.7,.6)
 elif asset=='3D-HAL-002':
  g=G('courtyard_paving');platform(g,5.,4.,.22);wall(G('court_wall_corner'),2.8,1.6,.22,True);gate(G('front_gate'));stair(G('three_step_piece'),3,1.8,.16,.32,True)
  door(G('courtyard_gate_leaf'),1.17,1.85)
 elif asset=='3D-MIL-001':
  # Registration is a zero-height terrain surface. Do not thicken it to fake a box fit.
  g=G('field_edge');wall(g,2.8,.75,.18);railing(G('open_edge_rail'),2.8,.8);gate(G('fixed_open_entrance'),3.0,2.1,.5);platform(G('base_sample'),3.8,3.,.20)
  m.rules+=['Registered yard-drill-square is a zero-height terrain plane at Y.002H. Its unchanged original GLB and bounds are supplied separately in REGISTERED_SURFACE.json; new fixed edge/gate samples have unsigned placement, no original terrain or troop queue is replaced.']
 elif asset in ['3D-FRT-001','3D-FRT-009','3D-ENG-001']:
  if asset=='3D-FRT-001':
   fortress(G('straight_wall'));g=G('outer_corner');fortress(g,1.8);g2=G('inner_corner_return');fortress(g2,1.8);fortress(G('end_cap'),1.2);g=G('parapet_walkway');platform(g,3.,1.2,.30);railing(G('inner_walkway_guard'));g=G('foot_joint');stair(g,3,3.,.15,.18,True)
  elif asset=='3D-FRT-009':fortress(G('damaged_wall_same_base'),breach=True);rubble(G('optional_rubble_A'));rubble(G('optional_rubble_B'))
  else:
   for index,name in enumerate(['base_course','half_height','rammed_core','unfinished_end']):
    g=G(name);fortress(g,unfinished=True)
    for e in list(m.cubes):
     if e['uuid'] not in g['children']:continue
     y=e['from'][1]/16
     if (index==0 and y>=.75) or (index==1 and y>=1.25):g['children'].remove(e['uuid']);m.cubes.remove(e)
     if index==2 and '_face' in e['name'] and e['name'].endswith('_1'):g['children'].remove(e['uuid']);m.cubes.remove(e)
     if index==3:
      col=int(e['name'].split('_')[-1]) if '_core' in e['name'] else int(e['name'].split('_')[-2]);limit=.5+col*.14
      if y>limit and e in m.cubes:g['children'].remove(e['uuid']);m.cubes.remove(e)
 elif asset in ['3D-FRT-002','3D-FRT-006']:
  gate(G('gate_shell'),3.4,2.4,.9,asset=='3D-FRT-006');g=G('door_leaf');door(g,1.17,2.25)
  g=G('rear_sliding_bolt');B(g,'bar',[-.65,.18,-.04],[.65,.28,.04]);
  for x in [-.42,.42]:ring(g,'socket'+str(x),x,.23,-.08,.10,.15,.025)
  if asset=='3D-FRT-002':
   g=G('gatehouse_candidate');wall(g,2.8,1.6,.25);simple_roof(g,3.2,1.8,1.6,.7)
   B(g,'enclosed_rear',[-1.4,0,-.8],[1.4,1.6,-.675],'plaster')
   for side in [-1,1]:B(g,'enclosed_side'+str(side),[side*1.32-.08,0,-.675],[side*1.32+.08,1.6,-.125],'plaster')
   B(g,'floor',[-1.24,0,-.675],[1.24,.10,-.125],'floor')
  else:platform(G('approach_pad'),2.0,2.5,.18)
  m.rules+=['Door leaf local origin is hinge, candidate +Y rotation; gate clear width1.20H/height2.25H art sample. Max opening/collision not signed.']
 elif asset=='3D-FRT-003':
  g=G('bridge_body');
  for x in [-1.3,1.3]:B(g,'pier'+str(x),[x-.35,0,-.6],[x+.35,.9,.6],'stone');B(g,'pier_cap'+str(x),[x-.4,.9,-.65],[x+.4,1.05,.65],'stone_dark')
  B(g,'bridge_deck',[-1.65,1.05,-.55],[1.65,1.19,.55],'wood_dark');timber_frame(G('bridge_upper_frame'),2.8,1.,1.6);simple_roof(G('bridge_roof'),3.5,1.7,0,.65);wall(G('wall_end'),1.8,1.4,.25);door(G('candidate_sluice_leaf'),1.1,1.4);wall(G('water_level_joint'),1.5,1.,.5)
  m.rules+=['Water joint is an unsigned visual sample, no actual water height or navigation geometry is changed.']
 elif asset=='3D-FRT-004':
  platform(G('bastion_platform'),3.,2.4,.6);wall(G('wall_end'),2.,1.6,.4);fortress(G('merlon_option'),2.,H=2.5);stair(G('inner_slope_joint'),6,1.4,.18,.3,True)
 elif asset=='3D-FRT-008':
  g=G('support_frame');timber_frame(g,2.4,1.,2.2)
  for x in [-1.2,1.2]:
   for z in [-.5,.5]:B(g,'rope_binding'+str(x)+str(z),[x-.095,1.65,z-.095],[x+.095,1.69,z+.095],'rope')
  platform(G('walk_boards'),2.6,1.,.25,True);g=G('reusable_diagonal');beam(g,'diagonal',[-.9,.08,0],[.9,1.8,0],.12)
 elif asset=='3D-ENG-003':
  g=G('lifting_frame');timber_frame(g,1.8,1.4,2.3)
  for z in [-.7,.7]:beam(g,'sloped'+str(z),[-.9,.15,z],[-.55,2.1,z],.12);beam(g,'slopedR'+str(z),[.9,.15,z],[.55,2.1,z],.12)
  g=G('axle_sample');B(g,'wooden_drum',[-.6,.15,-.16],[.6,.47,.16]);B(g,'axle',[-.78,.25,-.06],[.78,.37,.06],'iron')
  g=G('horizontal_arm');B(g,'arm',[-1.2,.2,-.07],[1.2,.38,.07]);B(g,'arm_post',[-.1,0,-.1],[.1,.2,.1]);ring(g,'end_ring',-.95,.10,.09)
  g=G('rope_end');B(g,'rope',[-.025,.18,-.025],[.025,.9,.025],'rope');ring(g,'hook',0,.1,.01,.16,.20,.03)
 elif asset in ['3D-PRD-005','3D-MIL-002','3D-ENG-005']:
  timber_frame(G('post_beam_frame'),2.8,1.8,2.1);simple_roof(G('separate_roof'),3.2,2.2,0,.75)
  if asset=='3D-PRD-005':
   wall(G('low_boundary_wall'),2.8,.8,.22);g=G('fixed_work_clamp');platform(g,1.7,.55,.65,True);B(g,'jaw_left',[-.7,.65,-.12],[-.52,.90,.12]);B(g,'jaw_right',[.52,.65,-.12],[.7,.90,.12]);B(g,'screw',[.7,.72,-.035],[1.,.79,.035],'iron');ring(g,'crank',1.05,.76,.03,.08,.18,.02)
  elif asset=='3D-MIL-002':platform(G('standing_platform'),2.6,1.8,.7,True);railing(G('observation_rail'),2.6,.70);ladder(G('optional_climb_sample'))
  else:
   wall(G('windbreak_rear'),2.8,1.6,.18);g=G('fixed_bench_base');platform(g,2.4,.45,.48,True);g=G('indigo_valance');B(g,'cloth',[-1.2,0,-.015],[1.2,.25,.015],'cloth_blue')
   m.rules+=['Military supply crate is E FUR-005 reuse, supplied through an unchanged repository source copy and dependency record; not recreated as a C-owned item.']
 elif asset=='3D-MIL-003':
  g=G('tent_frame');timber_frame(g,2.6,2.,1.55)
  for z in [-1.,1.]:
   beam(g,'gableL'+str(z),[-1.3,1.55,z],[-.08,2.16,z],.09);beam(g,'gableR'+str(z),[.08,2.16,z],[1.3,1.55,z],.09);B(g,'kingpost'+str(z),[-.04,1.55,z-.07],[.04,2.2,z+.07])
  g=G('canopy_cloth');simple_roof(g,3.0,2.4,1.2,.9,True);m.custom.pop('cloth_blue',None)
  for e in m.cubes:
   if e['uuid'] in g['children'] and e['name'].endswith('_ridge'):
    for f in e['faces'].values():f['uv']=CUSTOM_UV['cloth_olive'][:]
    m.custom['cloth_olive']=(e['name'],'south')
  for side in [-1,1]:B(g,'tent_side'+str(side),[-1.5,0,side*1.2-.018],[1.5,1.2,side*1.2+.018],'cloth')
  g=G('entrance_flaps');
  for side in [-1,1]:B(g,'open_flap'+str(side),[side*.8-.18,0,-.02],[side*.8+.18,1.5,.02],'cloth')
  g=G('fixed_camp_pegs');
  for x in [-.7,.7]:B(g,'peg'+str(x),[x-.055,0,-.055],[x+.055,.3,.055]);beam(g,'guy_rope'+str(x),[x,.2,0],[x,.65,.65],.025,'rope')
 elif asset=='3D-ENG-007':
  g=G('broken_house_wall');
  for i in range(8):B(g,'fracture'+str(i),[-1.3+i*.3,0,-.10],[-1.01+i*.3,.4+abs(i-4)*.23,.10],'plaster')
  g=G('half_roof');simple_roof(g,1.6,1.8,0,.6);g=G('broken_beam');post(g,0,0,1.4);B(g,'stub',[-.08,1.08,.1],[.65,1.25,.23],'charred');rubble(G('restricted_fragments'))
 elif asset=='3D-STG-001':
  wall(G('reusable_wall_shell'),2.8,1.7,.25);g=G('viewing_platform');platform(g,2.8,2.,.8,True);timber_frame(G('viewing_pavilion_frame'),2.5,1.8,2.0);simple_roof(G('pavilion_roof'),3.,2.3,0,.7);wall(G('scene_micro_variant'),1.8,1.4,.22)
 elif asset=='3D-STG-004':
  wall(G('same_source_corner'),2.2,1.7,.25,True);g=G('floating_fragment')
  for i,size in enumerate([.3,.65,1.,1.5]):B(g,'inverted_layer'+str(i),[-size/2,i*.17,-size/2],[size/2,(i+1)*.17,size/2],'stone_dark' if i<3 else 'floor')
  g=G('individual_anchor_sample');ring(g,'anchor_ring',0,.12,0,.25,.24,.04,'stone')
 elif asset=='3D-STG-005':
  g=G('blank_display_board');wall(g,2.1,1.4,.18)
  for e in m.cubes:
   if e['name'].endswith('_plaster'):
    for f in e['faces'].values():f['uv']=CUSTOM_UV['paper'][:]
    m.custom['paper']=(e['name'],'south')
  platform(G('display_base'),2.4,.75,.25);g=G('replaceable_exhibit_mount');B(g,'dark_beam',[-1.,.32,-.06],[1.,.45,.06],'iron')
  for x in [-.7,0,.7]:B(g,'bracket'+str(x),[x-.035,.20,.06],[x+.035,.34,.09],'iron');ring(g,'hook'+str(x),x,.13,.1)
  m.rules+=['Modern exhibition only; blank sign, no copied official exhibition text or unauthorized modern signage reproduction.']
 else:raise ValueError(asset)
 finish()

for a in sys.argv[1:]:build(a)
