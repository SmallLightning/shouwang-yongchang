import json, re, runpy, sys
from pathlib import Path
import numpy as np

def main(model_helpers, extracted, report):
    Model=runpy.run_path(str(model_helpers/"appearance-v14-review/fit-coat-motion.py"))["Model"]
    log=(report/"DORA_PUBLISHED_VIEWS.txt").read_text(encoding="utf-8")
    idle=dict(re.findall(r"\[B20\] IDLE (\w+) ([-.\d]+)",log))
    stance=dict(re.findall(r"\[B20\] STANCE (\w+) ([-.\d]+)",log))
    assert set(stance)=={"SOL003","ENM001"}
    scale=16/33.585
    result={}
    for code, second in stance.items():
        m=Model(extracted/(code+".glb"))
        pose0=m.world(m.curves("Idle"),float(idle[code]))
        pose1=m.world(m.curves("StanceDraft"),float(second))

        def point(pose, bone):
            return pose[m.ids[bone]][:3,3]

        def foot_span(pose):
            return float(np.linalg.norm((point(pose,"FootL")-point(pose,"FootR"))[[0,2]])*scale)

        def hips_y_from_feet(pose):
            return (point(pose,"Hips")[1]-(point(pose,"FootL")[1]+point(pose,"FootR")[1])/2)*scale

        result[code]={
            "Idle_seconds":float(idle[code]),"StanceDraft_seconds":float(second),
            "hips_static_height_change_dora":float((point(pose1,"Hips")[1]-point(pose0,"Hips")[1])*scale),
            "hips_y_relative_to_foot_joint_mean_change_dora":float(hips_y_from_feet(pose1)-hips_y_from_feet(pose0)),
            "foot_joint_span_idle_dora":foot_span(pose0),"foot_joint_span_stance_dora":foot_span(pose1),
            "foot_joint_x_difference_idle_dora":float(abs(point(pose0,"FootL")[0]-point(pose0,"FootR")[0])*scale),
            "foot_joint_x_difference_stance_dora":float(abs(point(pose1,"FootL")[0]-point(pose1,"FootR")[0])*scale),
            "foot_joint_z_difference_stance_dora":float(abs(point(pose1,"FootL")[2]-point(pose1,"FootR")[2])*scale)}
    (report/"CAPTURED_STANCE_POSE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
