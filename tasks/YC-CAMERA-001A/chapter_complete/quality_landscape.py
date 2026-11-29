"""One region mesh per static group. Shape and route inputs come from the chapter contract."""
def decorate():
    water=shape(C['mapBindings']['water']); dry=shape(C['mapBindings']['dryBoundary'])
    road=unary_union([shape(r) for r in C['mapBindings']['roadBands'].values()]+[shape(r['bandH']) for r in M['entranceAccess'].values()])
    homes=unary_union([shape(b['footprint']) for b in C['buildings'].values()])
    lots=unary_union([shape(r['shapeH']) for r in M['openLots'].values()])
    blocked=unary_union([road.buffer(.7),homes.buffer(1),lots,water.buffer(.38)])
    def world(id,m,region):save_obj(id,m,[0,0,0],'static',region)
    def local(id,m,x,z,region,role='static',yaw=0):save_obj(id,m,[x,0,z],role,region,None,yaw)
    def beam(m,a,b,w,c):m.bar(a,b,w,c,5)
    # Moored skiff. Symmetric tapered stations give the bows sheer and a visible interior.
    m=Model();stations=[(-1.72,.025,.38),(-1.33,.31,.28),(-.79,.50,.24),(.65,.51,.24),(1.30,.34,.29),(1.67,.045,.39)]
    for (x,w,y),(u,v,h) in zip(stations,stations[1:]):
        for sign in [-1,1]:
            a=(x,.025,sign*w*.62);b=(u,.025,sign*v*.62);c=(u,h,sign*v);d=(x,y,sign*w)
            m.face([a,b,c,d],4);beam(m,c,d,.038,6)
            beam(m,(x,y*.54,sign*w*.83),(u,h*.54,sign*v*.83),.021,3)
        m.face([(x,.026,-w*.62),(u,.026,-v*.62),(u,.026,v*.62),(x,.026,w*.62)],3)
    for x in [-1.08,-.48,.28,.94]:m.box(x,.18,0,.16,.07,.66,5)
    for x in [-.54,.54]:
        for sg in [-1,1]:beam(m,(x,.15,sg*.36),(x,.70,sg*.32),.031,4)
    for j in range(9):z=(j-4)*.088;m.box(0,.71+.12*(1-abs(z)/.36),z,1.30,.075,.10,6 if j%3 else 31)
    beam(m,(-1.32,.25,-.34),(1.15,.38,.41),.025,3);m.box(1.12,.38,.41,.43,.035,.12,5,-17)
    local('moored-skiff',m,49.8,53.8,'dock')
    m=Model()
    for x in np.arange(46.2,54,.75):
        m.box(x,.009,54.8,.68,.09,.11,3)
        if int(x*4)%3==0:m.bar((x,-.43,54.8),(x,.48,54.8),.09,4,8)
    for j in range(5):m.box(49.3,.04-j*.046,55.5-j*.22,1.5,.13,.24,11)
    for j in range(10):
        t=j/10;beam(m,(48.3+t,.34-.15*math.sin(t*math.pi),54.78-t*.70),(48.4+t,.34-.15*math.sin((t+.1)*math.pi),54.71-t*.70),.017,6)
    for j in range(3):basket(m,53.2+j*.26,.10,61.65,.16)
    for x in [-.4,.4]:m.box(52.45+x,.71,61.23,.05,.8,.06,3)
    for j in range(10):
        xx=52.08+j*.085;beam(m,(xx,1.05,61.23),(xx+.20,.45,61.25),.009,7)
        beam(m,(xx,.45,61.25),(xx+.20,1.05,61.23),.009,7)
    world('dock-stairs-net-lines',m,'dock')
    for k in ['market-stall-01','market-stall-02','market-stall-03','market-row-01','market-row-02','market-row-03']:
        b=C['buildings'][k];m=Model();w,_,d=b['WHD'];zz=d/2-.25
        # Worktop and stock are within the facade or shed side; doorstep stays clear.
        x=w*.34;ww=w*.25;m.box(x,.49,zz,ww,.07,.44,4)
        for dx in [-.34,.34]:m.box(x+ww*dx,.24,zz,.07,.48,.32,4)
        for j in range(3):jar(m,x+ww*(j-1)*.28,.526,zz,.073+.016*j,.18+j*.035,24+(j%3))
        m.box(-w*.32,1.40,zz,.36,.45,.06,5);m.box(-w*.32,1.48,zz+.04,.23,.028,.02,7)
        awn=24 if k.endswith('01') else 18 if k.endswith('02') else 27
        for j in range(9):
            xx=(j-4)*w/9;m.face([(xx-w/18,1.89,zz-.22),(xx+w/18,1.89,zz-.22),(xx+w/18,1.72,zz+.49),(xx-w/18,1.72,zz+.49)],awn if j%3 else 8)
            m.box(xx,1.675,zz+.49,w/9,.09,.04,awn)
        if k.endswith('01'):
            beam(m,(x-.14,.54,zz),(x-.14,1.01,zz),.025,3);m.box(x-.14,.98,zz,.43,.025,.022,7)
            for dx in [-.18,.18]:m.bar((x-.14+dx,.78,zz),(x-.14+dx,.80,zz),.10,4,8)
        save_obj(k+'-wares',m,[b['center'][0],0,b['center'][1]],'front','market',k,b['instanceYaw'])
    m=Model()
    for k in ['farm-fields-01','farm-fields-02']:
        field=shape(M['openLots'][k]['shapeH']);x,z,u,v=field.bounds
        for xx in np.arange(x+.22,u,.53):
            for zz in np.arange(z+.19,v,.42):
                if not field.covers(Point(xx,zz)):continue
                h=rng.uniform(.16,.32)
                m.bar((xx,.035,zz),(xx+.035,h,zz),.022,17,4,.012)
                for sg in [-1,1]:m.face([(xx,.06,zz),(xx+sg*.11,h+.03,zz+.02),(xx,.15,zz+.034)],21)
                m.bar((xx+.03,h-.035,zz),(xx+.10,h+.04,zz),.028,22,5,.015)
        m.box((u+x)/2,.041,z+.08,u-x,.08,.14,1);m.box((u+x)/2,.025,z+.22,u-x,.025,.11,38)
    world('farm-crops-irrigation',m,'farm')
    m=Model()
    for j in range(8):basket(m,108.2+(j%3)*.38,.2+(j//6)*.27,93+(j//3%2)*.38,.18)
    for j in range(4):crate(m,108.7+j%2*.47,.2+j//2*.38,94.8,.44)
    world('granary-stocks',m,'granary')
    m=Model();m.box(124.45,.58,47.65,.84,.88,.58,10);m.box(124.45,.75,47.96,.38,.24,.055,2)
    m.box(124.45,1.52,47.63,.24,1.15,.26,12);m.box(123.93,.42,47.63,.38,.25,.34,5)
    for j in range(4):m.box(123.8+j*.075,.42,47.63,.025,.28,.36,2)
    for j in range(4):m.box(124.8,.88+j*.13,48.55,.18,.035,.8,3)
    for j in range(3):beam(m,(124.75,.65,48.31+j*.19),(124.72,1.32,48.31+j*.19),.025,12)
    world('smith-chimney-bellows',m,'smith')
    m=Model();m.bar((0,.68,0),(0,.86,0),.115,25,6,.035);local('forge-ember',m,124.45,47.99,'smith','ember')
    m=Model()
    for j in range(5):m.box(113.9+j*.31,.93,27.75,.20,.024,.16,8,-8+j*3)
    for x in [113.83,116.9]:jar(m,x,.9,27.78,.11,.22,6)
    for j in range(3):
        x=114.8+j*.39;m.box(x,.99,27.16,.385,1.32,.085,3);m.box(x,1.02,27.21,.31,1.10,.025,7)
    world('hall-screens-manuscripts',m,'ancestral')
    m=Model()
    for j in range(4):
        x=147+j*.65;beam(m,(x,0,36.14),(x,1.24,36.14),.065,4);m.bar((x,1.0,36.16),(x,1.0,36.30),.29,6,12)
        m.bar((x,1.0,36.30),(x,1.0,36.32),.12,24,12)
    for x in [143.1,145.0]:beam(m,(x,0,36.2),(x,1.1,36.2),.055,4)
    m.box(144.05,.8,36.2,2.02,.06,.09,4)
    for j in range(7):beam(m,(143.22+j*.23,.02,36.4),(143.22+j*.23,1.38,36.15),.023,3)
    for j in range(3):m.bar((145.35+j*.39,.48,36.16),(145.35+j*.39,.48,36.27),.21,11,8)
    world('yard-racks-targets',m,'yard')
    m=Model()
    for sg in [-1,1]:beam(m,(30+sg*.6,.02,85.8),(30,1.25,85.8),.055,4);beam(m,(30+sg*.65,.02,87),(30,1.25,87),.055,4)
    for sg in [-1,1]:m.face([(30,1.32,85.64),(30,1.32,87.16),(30+sg*.78,.25,87.16),(30+sg*.78,.25,85.64)],7)
    crate(m,29.3,0,86.8,.4);world('survey-canvas',m,'survey')
    for key in ['main_bridge','second_bridge']:
        r=M['roads'][key];line=shape(r['centerlineH']);width=r['widthH'];m=Model()
        for sign in [-1,1]:
            prev=None
            for t in np.linspace(.32,line.length-.32,math.ceil(line.length/1.5)):
                p=line.interpolate(t);q=line.interpolate(t+.02);ang=math.atan2(q.y-p.y,q.x-p.x);dx,dz=-math.sin(ang),math.cos(ang);x=p.x+dx*sign*(width/2+.10);z=p.y+dz*sign*(width/2+.10)
                y=.018+.16*min(1,t/2,(line.length-t)/2)
                m.box(x,y+.24,z,.13,.56,.13,11 if key=='main_bridge' else 4)
                if prev:beam(m,prev,(x,y+.49,z),.046,11 if key=='main_bridge' else 5)
                prev=(x,y+.49,z)
                if int(t)%4==0:m.box(x,-.18,z,.30,.66,.35,10)
        world(key+'-rail',m,key)
    # Repeated bank terraces use the approved water boundary; keep surfaces below foot level.
    m=Model();ring=water.exterior
    for t in np.arange(.5,ring.length,1.15):
        p=ring.interpolate(t);q=ring.interpolate(t+.6)
        if 2<p.x<168 and not road.buffer(.4).contains(p):
            m.bar((p.x,-.08,p.y),(q.x,-.08,q.y),.105,10+rng.randrange(2),5)
            if rng.random()<.13:
                for j in range(5):beam(m,(p.x+.08*j,-.08,p.y),(p.x+.09*j,.33+rng.random()*.35,p.y+.11),.016,18)
    world('bank-stone-reeds',m,'river')
    # Trees outside buildings, apron, roads, house triggers and fields.
    for zone,geom in C['mapBindings']['zones'].items():
        area=shape(geom);x,z,u,v=area.bounds;m=Model();accepted=[]
        for _ in range(70):
            px,pz=rng.uniform(x,u),rng.uniform(z,v);q=Point(px,pz)
            if not area.covers(q) or blocked.distance(q)<1.25 or any(q.distance(Point(*a))<3 for a in accepted):continue
            if min(math.dist([px,pz],o['point']) for o in C['targets'].values())<3:continue
            tree(m,px,pz,rng.uniform(2,3.8));accepted.append((px,pz))
            if len(accepted)>=5:break
        if m.pos:world('trees-'+zone,m,zone)
    # Weathered road margins stop at intersections by following the union perimeter.
    m=Model()
    for geom in getattr(road,'geoms',[road]):
        edge=geom.exterior
        for t in np.arange(.3,edge.length-.4,.74):
            p=edge.interpolate(t);q=edge.interpolate(t+.56)
            if dry.covers(p) and homes.distance(p)>.8 and water.distance(p)>.4 and rng.random()<.66:
                beam(m,(p.x,.008,p.y),(q.x,.008,q.y),rng.uniform(.027,.065),10+rng.randrange(2))
    world('road-verges',m,'streets')
    m=Model()
    for geom in C['mapBindings']['zones'].values():
        area=shape(geom);x,z,u,v=area.bounds
        for _ in range(85):
            px,pz=rng.uniform(x,u),rng.uniform(z,v);q=Point(px,pz)
            if not area.covers(q) or blocked.distance(q)<.3:continue
            for j in range(9):
                xx,zz=px+rng.uniform(-.42,.42),pz+rng.uniform(-.28,.28);h=rng.uniform(.05,.21)
                m.face([(xx-.024,0,zz),(xx+.024,0,zz),(xx+.06,h,zz+.018)],rng.choice((17,18,19,21)))
                if j==3 and rng.random()<.19:m.box(xx+.04,h,zz+.02,.036,.021,.034,22)
    world('village-grasses',m,'village')
    m=Model()
    for _ in range(95):
        x,z=rng.uniform(2,168),rng.uniform(41,88)
        if water.distance(Point(x,z))==0 and water.boundary.distance(Point(x,z))>.9:
            length=rng.uniform(.25,.95)
            m.face([(x,-.079,z),(x+length,-.079,z+.025),(x+length*.65,-.079,z+.045),(x+.08,-.079,z+.025)],38)
    world('water-ripples',m,'river')
    # Two contiguous ridgelines beyond the playable rectangle, with a saddle between peaks.
    m=Model()
    for layer in range(2):
        points=[]
        for j in range(97):
            a=j*math.tau/96;h=5+layer*3+2.8*math.sin(5*a+.7)+1.6*math.cos(11*a+.4)
            points.append((85+math.cos(a)*(117+layer*14),h,56+math.sin(a)*(86+layer*12)))
        for a,b in zip(points,points[1:]):
            mid=((a[0]+b[0])/2,.5,(a[2]+b[2])/2)
            m.face([(a[0],-2,a[2]),(b[0],-2,b[2]),b,a],20 if layer==0 else 38)
            if layer==0 and int(a[0])%4==0:tree(m,mid[0],mid[2],2.4)
    world('distant-hills',m,'horizon')
