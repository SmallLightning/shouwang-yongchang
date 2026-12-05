"""Find the smallest clear attachment shifts with all matching belt joints seated."""
import sys
from pathlib import Path

audit=Path(sys.argv.pop(1)).read_text(encoding='utf-8-sig')
prefix=audit[:audit.index('EPS=')]
search=r'''
sets=[]
for clip in packed.doc['animations']:
    track=packed.curves(clip['name'])
    sets.extend([[frame[i] for i in sk['joints']] for t in np.linspace(0,1,args.samples)
                 for frame in [packed.world(track,t)]])
pose=np.array(sets)
world=pose[:,joint]
centers=np.einsum('fpij,pj->fpi',world[:,:,:3,:3],c)+world[:,:,:3,3]
axes=world[:,:,:3,:3]@a
extent=np.einsum('fpij,pj->fpi',abs(axes),rad)
targets=[i for i,b in enumerate(bones) if b.startswith(('Hand','Shoulder','Forearm','UpperArm','Thigh','Shin','Foot'))]
target_centers=centers[:,targets]
target_axes=axes[:,targets]
target_halves=rad[targets]
target_extent=extent[:,targets]
limbs=tuple(bones[i] for i in targets)
name_to_id={n.split('/',1)[1]:i for i,n in enumerate(names) if n.startswith('Hips/')}
specs=(
    ('left tool loop belt strap',['main waist belt','belt folded wrap at left hip']),
    ('left plain loop side',['left waist fastening dot','left tool tag one','left tool loop belt strap']),
    ('left tool tag two',['left plain loop side']),
)
chosen={}
spacing=(-.30,-.24,-.18,-.14,-.10,-.07,-.04,0,.04,.07,.10,.14,.18,.24,.30)
trials=sorted(itertools.product(spacing,repeat=3),key=lambda v:(sum(x*x for x in v),max(map(abs,v))))
for name,required in specs:
    i=name_to_id[name]
    bone=joint[i]
    mat=pose[:,bone,:3,:3]@bind[bone,:3,:3]
    rest_transform=bind[bone,:3,:3]
    for delta_BB in trials:
        delta=np.array(delta_BB)/16
        moved_center=c[i]+rest_transform@delta
        fits=[]
        for q in required:
            j=name_to_id[q]
            previous=chosen.get(q,[0,0,0])
            current=c[j]+rest_transform@np.array(previous)/16
            fits.append(-float(sat(current-moved_center,a[i],a[j],rad[i],rad[j]))*16)
        if min(fits)<.025:continue
        motion=mat@delta
        dx=target_centers-(centers[:,i]+motion)[:,None]
        may=(abs(dx)<=target_extent+extent[:,i,None]+1e-5).all(-1)
        fr,ob=np.where(may)
        if len(fr):
            g=sat(dx[fr,ob],axes[fr,i],target_axes[fr,ob],rad[i],target_halves[ob])
            if (g<.002/16).any():
                continue
        chosen[name]=delta_BB
        print(name,delta_BB,'contact depths',tuple(round(v,4) for v in fits),flush=True)
        break
    else:
        raise ValueError('No candidate found for '+name)
args.output.write_text(json.dumps(chosen,indent=2)+'\n',encoding='utf-8')
'''
exec(compile(prefix+search,'local-clearance-search','exec'))
