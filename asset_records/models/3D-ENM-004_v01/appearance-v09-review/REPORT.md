# 3D-ENM-004 · 耳廓、巾结和发束候选 v09

[头脸设计分板 v01](../REFERENCE_DETAIL_HEAD_HAIR_DRAFT_v01.png) · [v08](../appearance-v08-review/REPORT.md) · [局部三向对照](DESIGN_HEAD_V08_V09.png) · [全身四向对照](DESIGN_FULL_V08_V09.png)

| 核对项 | 证据与结论 |
| --- | --- |
| 后结 | 由五段横向宽度及前后深度不同的布块形成凸起后结，背面有收窄的顶、底，斜视可读到层次。双尾仍由中央结向下分开。 |
| 耳廓 | 缩小平直耳边，补耳轮前缘、上缘和斜向耳窝阴影，减轻原方孔。正、侧视可辨，耳形和阴影深浅仍与设计稿有差异。 |
| 发束 | 后脑加分束起伏及发尾短层，头部原剪影与全身比例复查。设计稿更细密的簇状发量和自然转折尚未完全复现。 |
| 结构与 UV | Blockbench 5.2.2 实际打开与导出，0 错误、0 警告。192 方块、27 骨、4,608 顶点。23 个新改方块都在头部，126 个新面 UV 唯一且在图集内。源八段动作与骨架不变。[核对脚本](verify-head-details.py) |
| 几何和动作 | 静止同向共面扫描为 0 对。复验后带、后结及双尾六处内部分件相接。Walk、DeepBend 和 BendKnee 各 121 帧离散数据与 v08 逐字节一致，后两段仍有残余接触。[共面](COPLANAR.json) · [连接](WRAP_JOINS.json) · [衣摆数据](CLEARANCE.json) |
| Dora 实测 | 1.10.2.17 读取同哈希 GLB，站姿脚底 Y=0，抓取 Idle 0.257811 秒、TurnHead 0.500005 秒和背面 Idle 0.250000 秒。[实拍](DORA_KNOT.png) · [日志](DORA_ENGINE.txt) |

外观、正式尺寸与接口仍按项目审批。本候选还需要与设计稿逐项对齐，团队参考图回执、正式美术验收和模块回写尚待完成。

使用 [建模脚本](sculpt-head-details.py) 从 v08 BBMODEL 复生，第二参数为输出路径。Dora 复跑脚本见 [dora-knot.lua](dora-knot.lua)。[归档校验值](SHA256.txt)
