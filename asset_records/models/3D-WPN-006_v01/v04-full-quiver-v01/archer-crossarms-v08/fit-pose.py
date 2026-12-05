"""Find a readable folded-forearm peak and a collision-screened approach from rest."""
from pathlib import Path
import json
import runpy
import sys
import numpy as np

repo,glb,destination=map(Path,sys.argv[1:])
engine=runpy.run_path(str(Path(__file__).with_name("pose-clearance.py")))
scene=engine["Scene"](repo,glb)
names=engine["joints"]
quat=engine["quat"]
rng=np.random.default_rng(78)
# BB coordinates. Place hands across the center at distinct heights and depths.
goal_hands=np.array([[-1.05,21.1,-5.55],[1.05,19.05,-5.15]])
goal_elbows=np.array([[-4.45,19.45,-3.45],[4.45,18.9,-3.0]])
root_seams={("olive sleeve "+side,"upper shoulder drape") for side in "LR"}
def curves(peak):
    return scene.parameters([(0,*np.zeros((4,3))),(.5,*peak),(1,*np.zeros((4,3)))])

def tips(parts):
    left=parts["palm L"].reshape(-1,3)[:,0].max()*16
    right=parts["palm R"].reshape(-1,3)[:,0].min()*16
    return (left,right)

def score(peak, details=False):
    c=curves(peak)
    pairs,hands,elbows=scene.crossings(c,.5)
    h=np.array(list(hands.values()))*16
    e=np.array(list(elbows.values()))*16
    hand_loss=(np.square(h-goal_hands)*[1.1,.68,.48]).sum()
    elbow_loss=(np.square(e-goal_elbows)*[.40,.33,.26]).sum()
    part,_,_=scene.placed(c,.5)
    tip=tips(part)
    reach=max(0,.1-tip[0])+max(0,.1+tip[1])
    hits={pair:n for pair,n in pairs.items() if pair not in root_seams}
    penalty=sum(1.10+.036*n for n in hits.values())
    if details:
        return {"loss":float(hand_loss+elbow_loss+penalty+1.9*reach),"parts":[float(hand_loss),float(elbow_loss),float(penalty),float(reach)],
          "hands":h.tolist(),"elbows":e.tolist(),"palm_extremes":tip,
          "pairs":{"|".join(k):v for k,v in hits.items()}}
    return hand_loss+elbow_loss+penalty+1.9*reach

starts=np.array([
   [[58,0,0],[61,-52,51],[48,0,2],[38,38,-61]],
   [[49,-8,7],[53,-63,57],[43,5,-6],[39,53,-62]],
   [[56,-10,2],[40,-68,67],[49,9,7],[35,69,-60]],
],dtype=float)
lower=np.array([[32,-38,-12],[15,-90,28],[30,-38,-22],[10,20,-90]])
upper=np.array([[71,38,22],[86,-20,90],[67,38,16],[75,90,-28]])

def optimize(start,cost,low,high,steps):
    current=start.copy()
    best=current.copy()
    score_now=score_best=cost(best)
    for k in range(steps):
        frac=k/steps
        sigma=max(1.2,7*(1-frac))
        if rng.random()<.62:
            trial=current.copy()
            loc=rng.integers(trial.size)
            trial.flat[loc]+=rng.normal()*sigma
        else:
            trial=current+rng.normal(size=current.shape)*sigma*.45
        trial=np.clip(np.round(trial,1),low,high)
        val=cost(trial)
        if val<score_now or rng.random()<np.exp(min(0,(score_now-val)/max(.043,.52*(1-frac)**2))):
            current,score_now=trial,val
        if val<score_best:
            best,score_best=trial,val
    return best,score_best

peak_candidates=[]
for start in starts:
    peak,val=optimize(start,score,lower,upper,410)
    peak_candidates.append((float(val),peak))
    print("peak",peak.tolist(),score(peak,True),flush=True)
best=sorted(peak_candidates,key=lambda a:a[0])[0][1]

base=np.array([[33,-4,-7],[33,-6,0],[33,4,7],[32,6,0]],dtype=float)
down=np.array([[17,-22,-23],[4,-20,-10],[17,-20,-5],[4,-8,-25]],dtype=float)
up=np.array([[57,20,5],[52,8,27],[54,18,23],[52,20,11]],dtype=float)

def approach(keys,all_phases=False):
    rows=[(0,*np.zeros((4,3))),(.235,*keys),(.5,*best),(.765,*keys),(1,*np.zeros((4,3)))]
    c=scene.parameters(rows)
    phases=np.linspace(0,.5,121 if all_phases else 10)[1:]
    count=0
    pairs_count={}
    for t in phases:
        hit,_,_=scene.crossings(c,t)
        for pair,n in hit.items():
            if pair in root_seams:
                continue
            weight=(1.5 if "folded linen" in pair[0] else 1.0)
            count+=weight*(1+.023*n)
            pairs_count["|".join(pair)]=pairs_count.get("|".join(pair),0)+1
    if all_phases:
        return pairs_count
    return count + .007*np.square(keys-base).sum()

middle,val=optimize(base,approach,down,up,160)
print("approach",middle.tolist(),val,approach(middle,True),flush=True)
destination.write_text(json.dumps({"joints":names,"peak":best.tolist(),"middle":middle.tolist(),
    "peak_evidence":score(best,True),"approach_evidence":approach(middle,True)},indent=2)+"\n",encoding="utf-8")
