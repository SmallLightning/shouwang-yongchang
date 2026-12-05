"""Keep both independently articulated skirt panels clear during the step transfer."""
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np


def drape(asset, fit, model, base, poses):
    collision=runpy.run_path(str(asset/"appearance-v27-review/probe-drape.py"))["signed_gaps"]
    geometry=runpy.run_path(str(asset/"appearance-v18-review/verify-continuous-clearance.py"))
    stop=runpy.run_path(str(asset/"appearance-v30-review/author-stops.py"))
    boxes=geometry["enclose_exported_cubes"](model)
    limbs=("ThighL","ThighR","ShinL","ShinR","FootL","FootR")
    choices=np.asarray(list(product(range(-36,45,4),(-16,-12,-8,0,8,12,16),range(0,29,4))),dtype=float)
    output={}
    costs={}
    for side in "LR":
        name="Skirt"+side
        node=model.ids[name]
        parent=model.parents[node]
        sign=-1 if side=="L" else 1
        shifts=choices.copy()
        shifts[:,2]*=sign
        option_rows=[]
        for index,(original,pose) in enumerate(zip(base,poses)):
            a=np.linalg.inv(original[parent]) @ original[node]
            euler=stop["euler"](a[:3,:3])
            dist=fit["concatenated"](fit["transform"](boxes[model.ids[n]],pose[model.ids[n]]) for n in limbs)
            allowed=shifts if 0<index<len(poses)-1 else np.zeros((1,3))
            margin=[]
            for j in range(0,len(allowed),24):
                delta=allowed[j:j+24]
                seq=np.broadcast_to(a,(len(delta),4,4)).copy()
                seq[:,:3,:3]=fit["rotations"](euler+delta,"ZYX",(1,1,1))
                candidates=fit["transform"](boxes[node],pose[parent]@seq)
                margin.extend(collision(candidates,dist).min(axis=(1,2))*16)
            margin=np.asarray(margin)
            idx=np.flatnonzero(margin>=.135)
            print(name,index,float(margin.max()),len(idx))
            if not len(idx):
                idx=np.array([int(margin.argmax())])
            val=allowed[idx]
            cost=np.sum(val*val,axis=1)+4*abs(val[:,2])
            # Keep enough possible poses for smooth neighboring choices.
            picked=np.argsort(cost)[:35]
            option_rows.append((euler,val[picked],cost[picked],margin[idx][picked]))
        flow=np.asarray([0.])
        links=[]
        for j,(_,values,score,_) in enumerate(option_rows[1:],1):
            prior=option_rows[j-1][1]
            penalties=flow[:,None]+2.5*np.sum((prior[:,None,:]-values[None,:,:])**2,axis=-1)
            choices_here=penalties.argmin(axis=0)
            flow=score+penalties[choices_here,np.arange(len(values))]
            links.append(choices_here)
        path=[int(flow.argmin())]
        for link in reversed(links):
            path.append(int(link[path[-1]]))
        path=path[::-1]
        output[name]=[]
        costs[name]=[]
        for i,(pose,row,j) in enumerate(zip(poses,option_rows,path)):
            euler,values,score,margin=row
            local=np.linalg.inv(base[i][parent])@base[i][node]
            local[:3,:3]=fit["rotations"](euler+values[j],"ZYX",(1,1,1))
            pose[node]=pose[parent]@local
            for child in model.nodes[node].get("children",[]):
                old_local=np.linalg.inv(base[i][node])@base[i][child]
                pose[child]=pose[node]@old_local
            output[name].append(values[j].tolist())
            costs[name].append(float(margin[j]))
    return poses, output, costs


if __name__=="__main__":
    asset,output=map(Path,sys.argv[1:])
    core=runpy.run_path(str(output/"author-step-transfer.py"))
    fit,pack,model,kept,times,base,poses,roots,rows,shoes=core["build"](asset,output)
    _,paths,gaps=drape(asset,fit,model,base,poses)
    print(paths)
    print({s:min(values) for s,values in gaps.items()})



