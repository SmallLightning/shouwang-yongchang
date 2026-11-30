# TEAM-ASSET-001-R2 · 发布前审阅

> 历史记录。以下保留当时的分工、实测人员及发布状态。当前负责人见[团队任务入口](README.md)。

## 本次确认

- [一键开工文件](../../docs/TEAM_CODEX_ONBOARDING.md)要求成员检出实际任务基线后，按顺序阅读 11 份总体设计、技术和协作文档，用自己的话回报项目理解，再选资产、出图和建模。D044 的轻微透视优先于早期正交设想。新增团队可读的[3D 技术架构 v0.2](../../docs/TECHNICAL_ARCHITECTURE_3D.md)，保留原提案和来源哈希，同步当前实测范围。五份任务卡、验收和团队 Skill 使用同一顺序。
- [灰模对照](YC012A_CONTRACT_REVIEW.md)与[团队机读规格](YC012A_TEAM_CONTRACT.json)覆盖 YC-012A 当前登记的 38 个目录 ID、224 个视觉槽、21 个建筑实例及 9 个剧情接近点。保留所有实例尺寸差异、包围盒、朝向、屋顶、活动门窗以及碰撞与触发数据。普通替换时优先使用对应实例接口。其余 220 项继续按团队规划或 TBD。
- YC-012A 原件取自已核对 HEAD 740cb3459ae0830b3df0b9b0d0449ac7d3319c21。原件 SHA-256 为 76b9a8b1236966ef883e1761b11baedd8c6d135344a16e518effbbdbf89c0eb4，原始快照与哈希随本机审阅件保留。候选资料移除源模型文件路径，项目地图及逻辑、YC-012A 文件和正式 Dora 工程均只读。
- 258 项归属、192 项组员制作说明、131 项 P0/P1、顾溯川的 8 项主角专属模型保持 R1 分配。仅在 37 项相关组员说明及主角资料增加实际规格。保留三套 Skill、Blockbench MCP、Git、人物母版、四类参考图，继续按设计卡、分板出图、审图、同一聊天读图、建模和提交的流程。普通同系列道具可合批审图，重要角色和关键建筑分别审图。

## 复核方式

- 核对上游契约的 Git 文件内容和 SHA-256，将 JSON 除地图独立字段外按原构建脚本的格式序列化，结果与游戏线注册文件完全一致。归档提交与实跑提交的契约、注册和接入代码内容一致。原实机测试已证明交粮箱与南岸可进民居八部件的替换。其余登记值的实测范围按报告逐实例标识。
- 只读模拟 Koi7 从总设计走到王沛的 1H 占位、接近点、人物档案、分板参照和模块交付，再模拟 Jasmine 找到主石桥的实例、地图、坡度、桥走带、参照和交付。未新增模型、图像或游戏测试。
- 完整候选基线使用 origin/modeling-list 的 c4ec5d9。R1 的 131 文件和补丁已按原字节保存。候选文件清单、完整补丁与 R1→R2 增量随本机审阅件交付。

## 发布结果

文档与契约的两处阻断已解除，五个任务包可以一并发布。组员可并行推进具体任务，已列为冻结的局部接口由游戏线和设计负责人核对，其他件照常。

1. 建模包已发布至 `modeling-list`，内容提交为 `f62f90c11f65f83e1f5ac336583296baa4a47a55`。从远端复核关键文档及链接后发布 Issue，五条均已开放。[A #1](https://github.com/SmallLightning/shouwang-yongchang/issues/1) · [B #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) · [C #3](https://github.com/SmallLightning/shouwang-yongchang/issues/3) · [D #4](https://github.com/SmallLightning/shouwang-yongchang/issues/4) · [E #5](https://github.com/SmallLightning/shouwang-yongchang/issues/5)。
2. 优先确认木箱的 17 个非箱占位映射、仓管和河岸哨员的正式资产身份、窗洞/窗碰撞、通用泥路和建筑样片转接。待定历史形制、正式造型、尺寸或锚点仍按任务卡审阅。以上只冻结相关接口。
3. 仓库分享、邀请、组员通知及 GitHub 账号核实由浮风处理。五条 Issue 均未分配账号。任务 PR 继续以 `modeling-list` 为目标。
