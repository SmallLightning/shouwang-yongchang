> 2026-12-04 迁移说明：本次作为 C 包草稿候选提交 main 评审；原文制作日期、工具检查与未验范围属于历史记录。尚未获得整包验收及合并批准。当前目录 `3D-RES-002_v01`；源候选 `3D-RES-002_v01`。迁移对照见本目录 MIGRATION_PROVENANCE.json。

# 3D-RES-002 v01 · 联排民居 本地候选

2026-12-03 · 杜钰漩/Koi7/duyuxuan922。按用户最新要求先完成整包本地建模，最后统一确认再上传/更新PR。本件尚未推送，参考与模型最终审批待审，不伪造负责人通过记录。

## 同版成果

可编辑BBMODEL、albedo.png、原生SOURCE_NATIVE.gltf、自包含GLB、modules/中17个独立模块、原生总览和模块正背/斜视/底面截图、几何计划及实际引擎证据。方块608、材质1、图集1024×1024。专属参考PNG与逐字提示词随件保存；常用木石灰瓦图集复用RES-001 v07自绘像素，UV复用是明确的材料共享。



## 造型和接口

- row_bay_1: [1.84, 2.64, 2.05]H; per-variant registered structural bounds, open doorway [0.94, 1.4]H. Gallery translation (-1.84, 0, 0) is not a map edit.
- row_bay_2: [1.84, 2.64, 2.05]H; per-variant registered structural bounds, open doorway [0.94, 1.4]H. Gallery translation (0.0, 0, 0) is not a map edit.
- row_bay_3: [1.84, 2.64, 2.05]H; per-variant registered structural bounds, open doorway [0.94, 1.4]H. Gallery translation (1.84, 0, 0) is not a map edit.
- row_roof: [5.52, 2.64, 2.05]H; per-variant registered structural bounds, open doorway [1.02, 1.48]H. Gallery translation (0, 0, 0) is not a map edit.
- Unsigned local art sample uses repository D032 balanced ROW BAY 1.84x2.64x2.05H; three bays total5.52H. This is not a signed runtime footprint.
- Three independent single-door groups; one shared party wall per junction and one continuous removable roof. No duplicate walls stacked at seams.
- Door .94x1.40H is D032 candidate; unknown placement, collision and interface dimensions remain TBD.

未登记的静态样件按自身底面中心放原点；已登记建筑部件保留建筑共用原点，活动件保留登记铰链。图册排布平移仅用于展示，独立GLB去掉展示平移。登记尺寸按YC012A冻结包围盒，未登记的拼装口、接缝和游戏尺寸继续为候选/TBD，不将视觉样件写入地图/碰撞。

## 实际验证

- Blockbench5.2.2真实打开源并重存，原生校验无错误；总览与独立模块视图已录制，已查看总览及重点构件。
- 实际保存源608个方块（含旋转）同朝向共面重叠0对；未登记静态底面原点和登记部件局部边界分别检查。
- 从实际glTF打包GLB，内嵌PNG与外部图集逐像素一致，索引/UV范围有效。独立模块17件，登记冻结边界0件全部通过。
- 实际Dora 1.10.2.16完成本件全部模块载入、节点名、单材质、局部边界与整体正背渲染；本次未逐扇复测开角/扫掠，不能代替游戏交互验收。原始TGA留本机，交付PNG为无缩放无修图的无损格式转换，证据见dora/。

## 仍待统一确认

色板、历史形制、风格与未签模块接口待负责人审阅。角色进出、墙洞/扫掠、碰撞、屋顶触发、正式地图、全章与性能未在游戏中验证。没有修改游戏入口、地图、NPC、剧情、共享契约或运行绑定。

## 造型与组合继续项

三开间共用屋顶和隔墙、独立门与窗格已出；窄开间的门窗比例、门位错落和风格厚重感仍待细化，当前D032尺寸仅为未签视觉样件。
