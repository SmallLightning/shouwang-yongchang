# 《守望·永昌》3D世界技术架构提案 v0.2

> 团队阅读版。正文沿用项目 v0.2 提案。D044 定义当前轻微透视探索镜头。YC-011A 相关待验证表述保留为当时的测试计划。YC-012A 已在独立 Dora 候选跑通三视角和部分资产替换，覆盖范围见[灰模契约对照](../tasks/TEAM-ASSET-001/YC012A_CONTRACT_REVIEW.md)。正式接入仍按项目审批。
> v0.2 原件 SHA-256 为 d12e477fe2fdefc7e9477c6cee5db2725cd6b2aca5b842ae2da061e0aad1b05f。

状态：体验方向由浮风确认；Dora本机技术可行性待YC-011A验证。本文件不授权正式地图、入口或资产迁移。
## 1. 已确认的体验方向
- 世界底层目标：真实3D场景与模型；2.5D指固定观察方式，不代表底层必须是2D。
- 日常相机：经典体素游戏式高位斜俯瞰，采用轻微透视（方案B）；固定观察方位，不允许玩家旋转；跟随主角，滚轮缩放。俯角、FOV、相机距离为测试参数，不冻结。
- 第一人称：日常与战斗均可进入；主角亲自操作攻击/闪避/格挡/技能，并与自动战斗并存。
- 指挥：RTS式自由平移镜头，固定北向/观察方位，滚轮缩放；战前布阵、波次间暂停调度，沿用每间歇最多两条命令等既定规则。
- 第一人称与指挥视角允许随时切换，并有自然平滑镜头过渡；切换不暂停或重置战斗和世界状态。
- 主角地面移动为360°连续方向，自然加速/减速与平滑转向；对角输入归一化。
- 地图保留MAP-003 v02空间布局，三维化的是资产与场景表达，不借3D化重排已批准空间关系。
## 2. 目标运行架构
- World State：角色/NPC/士兵/敌军/建筑状态/资源/任务/战斗数据，独立于相机。
- 3D World：地形、水系、建筑、植被、家具、角色、武器及碰撞。
- Character：GLB模型、骨骼/动画、独立碰撞体、输入速度与朝向。
- Camera Manager：Explore、FirstPerson、Command三种模式；优先验证单一透视Camera3D平滑插值位置/目标/方向与FOV。指挥相机固定方位，仅平移/缩放。
- Input Context：按模式切换输入映射，防止FPS鼠标捕获、RTS选择、日常交互互相抢输入。
- UI：固定HUD使用2D UI；世界标记/名字牌按需使用Surface3D。
- 坐标建议：地图X→3D X；地图Y→3D Z；地图高度→3D Y。1H暂作1个3D世界单位的候选约定，待验证。
## 3. Dora API静态核实
- 官方v1.10.2发布说明包含3D渲染/物理、GLB诊断、Godot 4.7.2整合与GodotNode嵌入能力；项目R2报告记录本机运行版本1.10.2.10，YC-011A仍须核实当前实际运行时版本。
- 已有公开API：Node3D、Model3D、Camera3D、PhysicsWorld3D、Body3D、CharacterController3D、Material3D、DirectionalLight3D、Surface3D、View3D、Vec3。
- Model3D加载glTF/GLB，需本机实测节点层级、蒙皮、材质贴图、动画片段、多个动画切换和资源缓存。
- PhysicsWorld3D为固定步进Jolt物理；CharacterController3D可设置desiredVelocity；加减速由游戏层速度曲线控制并实测。
- Mouse提供relativeMode、delta、wheel及按钮状态；Node提供onMouseMove/onMouseWheel。
- Camera3D公开position/target/up/lookAt；View公开fieldOfView、near/far、stats、frustumCulling等。使用轻微透视，不再把正交投影或Godot正交嵌入作为本轮验收目标。
- 三视角切换优先使用单Camera3D平滑插值位置、target、up、FOV；Director相机栈不等同自动混合。
- 2D HUD继续使用Director.ui；Surface3D可把2D节点放入3D世界。
## 4. 关键未决风险
- 透视强度：FOV过大会造成近大远小、建筑变形；过小则空间感不足。需要对比日常、第一人称和RTS的FOV/俯角/距离，确定舒适范围。
- 相机转场：不同模式相机位置差异大，需避免穿墙、穿屋顶、目标跳变和视线突然翻转。
- GLB管线：特别测试浮风提供的GuSuchuan-actions.glb，确认Dora能否正确显示Blockbench导出的网格、材质、贴图、骨骼层级及五个动作；不能只以Model3D构造成功判断完成。
- 3D与2D坐标、1H尺度、Jolt角色控制器参数顺序/胶囊尺寸必须用本机声明和运行测试核实。
- 体素材质受实时光照后可能塑料化；控制粗糙度、色板、阴影和像素边缘。
- 大地图和大量士兵的Draw Calls、三角形、显存、加载和物理成本未知；须用View.stats及Profiler测量。
- 建筑部件遮挡、室内揭顶、屋后遮挡需重新验证；真3D深度不自动解决视觉遮挡。
## 5. YC-011A验证范围
独立原型，不改正式入口、MAP-003、YC-010A-R2、CHAR-003-R1或生产资产。使用小型测试场景，测试通用GLB与用户指定的顾溯川Blockbench GLB。验证透视相机、三种视角及平滑切换、3D物理和自由移动、FPS鼠标捕获/释放、RTS平移缩放、2D HUD、同一世界状态连续性，以及HD/FHD/QHD性能。
## 6. 第一章衔接提案（不冻结）
第一天以第三人称探索为主，可选第一人称观察；第二天校场自然教学第一人称战斗；第三天上金战役使用布阵→战斗参战/观察→波次间指挥的完整循环。历史结局、兵种、调度上限、行动力和章节时长原则不因视角升级改变。
