# 队员领件后的五步

1. 拿到分配的模块 ID、槽位、依赖和版本号。普通角色打开 templates/core-rig.bbmodel，英雄扩展打开 hero-rig.bbmodel；可另开 humanoid_base.bbmodel 对尺寸。最快方式是复制同类别的现有独立模块目录。
2. 在自己的版本目录改几何和 albedo.png。保持核心骨、绑定姿态、左右规则和原点；把新的本地图重新导入或同步进 BBMODEL。新增图案直接用本包的空闲区域。
3. 填 module.json。对每个被衣服替换的基础 region 填真实替代方块名，写明颈口、露手等保留区。不要复用另一位作者的模块 ID。
4. 在交付根执行 python tools/lint.py modules/你的ID/版本，自查正侧背和 RaiseHand、Walk、DeepBend。向接入负责人提交该版本目录及预览，保留旧版。
5. 接入负责人显式选择版本，执行 README 的装配、导出、回归命令。审核人与资产负责人一起检查姿势、尺寸和预算；候选规则由浮风审批。
