> 2026-12-04 迁移说明：本次作为 C 包草稿候选提交 main 评审；原文制作日期、工具检查与未验范围属于历史记录。尚未获得整包验收及合并批准。当前目录 `3D-COM-002_v01`；源候选 `3D-COM-002_v01`。迁移对照见本目录 MIGRATION_PROVENANCE.json。

# 3D-COM-002 v01 · 摊棚 本地候选

2026-12-02 · 杜钰漩/Koi7/duyuxuan922。按用户最新要求先完成整包本地建模，最后统一确认再上传/更新PR。本件尚未推送，参考与模型最终审批待审，不伪造负责人通过记录。

## 同版成果

可编辑BBMODEL、albedo.png、原生SOURCE_NATIVE.gltf、自包含GLB、modules/中20个独立模块、原生总览和模块正背/斜视/底面截图、几何计划及实际引擎证据。方块351、材质1、图集1024×1024。专属参考PNG与逐字提示词随件保存；常用木石灰瓦图集复用RES-001 v07自绘像素，UV复用是明确的材料共享。



## 造型和接口

- market-stall-01: source structure [2.9, 2.25, 2.15]H; gallery offset (0.0, 0, 0) only, not map placement
- market-stall-02: source structure [2.9, 2.25, 2.15]H; gallery offset (4.4, 0, 0) only, not map placement
- market-stall-03: source structure [2.9, 2.25, 2.15]H; gallery offset (8.8, 0, 0) only, not map placement
- Cloth/timber supports and tile undersides are physical cuboids. Ties and curtains are candidate visual details, not additional runtime interaction slots.
- Per-instance existing dimensions/axes/variant IDs retained. Ambient curtain candidates are independent extras with unsigned mounting interfaces.
- No movable merchandise, tools or dock/water geometry belonging to other packages.

静态模块按自身底面中心放原点，活动件保留登记铰链。图册排布平移仅用于展示，独立GLB去掉展示平移。登记尺寸按YC012A冻结包围盒，未登记的拼装口、接缝和游戏尺寸继续为候选/TBD，不将视觉样件写入地图/碰撞。

## 实际验证

- Blockbench5.2.2真实打开源并重存，原生校验无错误；总览与独立模块视图已录制，已查看总览及重点构件。
- 实际保存源351个方块（含旋转）同朝向共面重叠0对；静态底面原点和登记活动轴分别检查。
- 从实际glTF打包GLB，内嵌PNG与外部图集逐像素一致，索引/UV范围有效。独立模块20件，登记冻结边界18件全部通过。
- 实际Dora 1.10.2.16完成本件全部模块载入、节点名、单材质、局部边界与整体正背渲染；门窗件实际检查+90°世界边界。原始TGA留本机，交付PNG为无缩放无修图的无损格式转换，证据见dora/。

## 仍待统一确认

色板、历史形制、风格与未签模块接口待负责人审阅。角色进出、墙洞/扫掠、碰撞、屋顶触发、正式地图、全章与性能未在游戏中验证。没有修改游戏入口、地图、NPC、剧情、共享契约或运行绑定。
