# 第一章表现资产替换表

机器表 ASSET_REPLACEMENT_MANIFEST.csv 由 chapter_complete/register_chapter.py 从 YC-012A 资产契约、MAP-007 C、实际模型、镜头及战术脚本导出。每行以 logical_id 定位具体实例，以 asset_id 找到可复用表现。坐标为 X/Y/Z，Y 向上；继承源数据的二维位置为 X/Z。H 是逻辑角色高度。

- 建筑以主体、屋顶、近墙、门窗及其他已注册部件粒度登记。部件替换须核对占地、门槛、门轴、净高、开合方向、室内净空、顶盖与近墙显隐。各建筑门前坐标见 MAP_GREYBOX_PLAN.md。入室检查见 chapter_complete/evidence 的 interiors 记录。
- 角色、道具和演出对象保留原触发距离、actor_id、视线和任务 ID。主角 ACT-R1 待审，NPC 使用具名表现代理；铁砧/靶面等附着在原工位，道路和碰撞取原地图。训练、城门和碎片为脚本驱动的演出占位。
- 战术小队、旗号和敌情表现分别替换。编队人数、士气、在途 ETA、援护和结算由 battle.lua 持有。替换需在三波录像同一阶段检视低、中、高机位及旗号。
- SHA-256 指向实际提交给运行时的文件或绘制脚本；路径以本任务为基准。交付时未指定的正式文件留空。NPC、建筑、武器及音效的最终美术仍由相应团队审批。

<!-- R1_RESULT -->
## R1 现用登记

382 个逻辑记录。已加载的主角仅到 scene_verified；代理与灰模均为 not_replaced。替换必须复测尺寸、原点、走道、开门/显隐、动作与相机，浮风验收后才使用 gameplay_accepted。逐栋开口与实际入室覆盖见 [buildings.csv](chapter_complete/delivery_r1/buildings.csv)。
<!-- /R1_RESULT -->
