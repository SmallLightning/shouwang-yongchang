# 第一章灰模区域与通行

沿用 MAP-007 C。源图面 X/Y 等比映射为世界 X/Z，Y 轴向上。1556 只加载开放聚落；未来围护仅保留审批来源。

| 区域 | 实走终点 X/Z (H) | 总览建议眼点 X/Y/Z | 人物机位 |
|---|---|---|---|
| dock | 45.76 / 62.06 | 50.76 / 4.00 / 69.06 | 终点 Follow + 脚底 .65 H 注视 |
| market | 71.80 / 78.05 | 76.80 / 4.00 / 85.05 | 终点 Follow + 脚底 .65 H 注视 |
| housing_s | 85.66 / 86.85 | 90.66 / 4.00 / 93.85 | 终点 Follow + 脚底 .65 H 注视 |
| survey | 28.03 / 89.45 | 33.03 / 4.00 / 96.45 | 终点 Follow + 脚底 .65 H 注视 |
| granary | 114.80 / 94.27 | 119.80 / 4.00 / 101.27 | 终点 Follow + 脚底 .65 H 注视 |
| farm | 158.50 / 103.16 | 163.50 / 4.00 / 110.16 | 终点 Follow + 脚底 .65 H 注视 |
| main_bridge | 84.15 / 61.09 | 89.15 / 4.00 / 68.09 | 终点 Follow + 脚底 .65 H 注视 |
| ancestral | 125.28 / 29.59 | 130.28 / 4.00 / 36.59 | 终点 Follow + 脚底 .65 H 注视 |
| yard | 143.26 / 36.07 | 148.26 / 4.00 / 43.07 | 终点 Follow + 脚底 .65 H 注视 |
| smith | 129.76 / 48.93 | 134.76 / 4.00 / 55.93 | 终点 Follow + 脚底 .65 H 注视 |
| housing_n | 48.60 / 33.20 | 53.60 / 4.00 / 40.20 | 终点 Follow + 脚底 .65 H 注视 |
| second_bridge | 26.58 / 66.09 | 31.58 / 4.00 / 73.09 | 终点 Follow + 脚底 .65 H 注视 |

测试路径见 chapter_complete/audit_route.json。路径按已有水域、桥面与建筑障碍计算，再从码头以相机相对输入实际连续行走。镜头建议眼点可用于复验；三档表中实拍 overview 采用 Follow 回拉。

|建筑实例|区域|朝向|占地宽／高／深H|门洞净宽×净高 H|门前站位 X/Z|
|---|---|---|---|---|---|
|north-court-home-01|housing_n|south|[4.6,3.3,3.62]|[1.14,1.54]|[48.02254,31.81388]|
|north-court-home-02|housing_n|east|[3.15,2.68,2.85]|[1.06,1.48]|[46.63754,33.15388]|
|north-house-01|housing_n|south|[6.2,3.72,4.8]|[1.04,1.52]|[58.89003,32.60158]|
|north-house-02|housing_n|south|[6.2,3.72,4.8]|[1.04,1.52]|[66.96721,32.45473]|
|north-house-03|housing_n|south|[6.2,3.72,4.8]|[1.04,1.52]|[75.0444,32.60158]|
|ancestral-main|ancestral|south|[8.3,4.38,5.75]|[1.92,1.9]|[115.43033,33.91687]|
|yard-tool|yard|south|[2.45,2.18,1.85]|[1.3,1.42]|[140.14443,42.84746]|
|smith-main|smith|south|[4.9,3.21,4.65]|[1.46,1.65]|[122.85404,52.33667]|
|dock-landing|dock|south|[3.3,2.23,2.45]|[1.82,1.52]|[52.45393,64.0653]|
|market-row-01|market|north|[3.45,3.25,5.35]|[1.16,1.58]|[63.22117,71.40254]|
|market-row-02|market|north|[3.45,3.25,5.35]|[1.16,1.58]|[59.77117,71.40254]|
|market-row-03|market|north|[3.45,3.25,5.35]|[1.16,1.58]|[56.32117,71.40254]|
|market-stall-01|market|south|[2.9,2.25,2.15]|[1.6,1.49]|[66.82036,80.85142]|
|market-stall-02|market|north|[2.9,2.25,2.15]|[1.6,1.49]|[60.21175,83.18888]|
|market-stall-03|market|north|[2.9,2.25,2.15]|[1.6,1.49]|[63.73634,83.18888]|
|south-house-01|housing_s|south|[6.2,3.72,4.8]|[1.04,1.52]|[81.21243,85.47044]|
|south-house-02|housing_s|south|[6.2,3.72,4.8]|[1.04,1.52]|[88.84904,85.32358]|
|south-house-03|housing_s|north|[6.2,3.72,4.8]|[1.04,1.52]|[86.35246,87.96877]|
|survey-tool|survey|east|[2.45,2.18,1.85]|[1.3,1.42]|[36.85426,88.0153]|
|granary-main|granary|west|[5.5,3.59,4.65]|[1.64,1.7]|[103.4587,94.27104]|
|farm-tool|farm|west|[2.45,2.18,1.85]|[1.3,1.42]|[146.12918,103.15566]|

开门依赖已注册 door 部件。没有活动门的背景建筑保留其原可进入性。分件、铰链、屋顶挂点、家具及各逻辑触发器逐实例记录在资产表。勘察空地不加载未来城门。

|批准路线|原核心长度 H|设计行走秒（未含交谈）|
|---|---:|---:|
|dock-market|21.00129|8.57196|
|dock-ancestral|77.82972|31.76723|
|dock-yard|117.21565|47.84312|
|dock-granary|72.16555|29.45533|
|grain-farm|44.84091|18.30241|
|grain-outside|72.3076|29.5133|
|secondary-crossing|20.18429|8.23849|

<!-- R1_RESULT -->
## R1 逐区结果

| 区域 | 现场核对 | 证据 |
|---|---|---|
| 码头 | 船体、缆桩、网架、岸阶与船家 | chapter_complete/delivery_r1/skiff-close.png |
| 街市 | 六组摊面、连续布篷、称量及居民活动 | chapter_complete/delivery_r1/market-trade-close.png |
| 田地与库房 | 作物行、土埂、水沟、筐架 | chapter_complete/delivery_r1/crop-row-wide.png |
| 铁匠铺 | 炉口、砧、风箱、架与工具 | chapter_complete/delivery_r1/forge-work-wide.png |
| 宗祠 | 院前立面、檐下木构、内堂桌案 | chapter_complete/delivery_r1/hall-table-wide.png |
| 校场 | 弓靶、枪盾架、训练队列 | chapter_complete/delivery_r1/yard-wide.png |
| 桥梁 | 两桥坡面与岸端连接 | chapter_complete/delivery_r1/second_bridge-wide.png |
| 勘察空地 | 测量杆与临时棚 | chapter_complete/delivery_r1/survey-wide.png |

十区和两桥实际脚底路线见 [auditFHD](chapter_complete/evidence/auditFHD-500b5021/walk.csv)。
<!-- /R1_RESULT -->
