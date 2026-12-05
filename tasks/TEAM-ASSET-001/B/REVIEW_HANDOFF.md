# B 包审图与接入交接

2026-12-04 · TEAM-ASSET-001-B。建模负责人 zzzbhhh（分配表登记 Hbzzz，当前 GitHub 账号 Hb-zzz-momo）。参照复核泠朔，最终验收浮风。

## 当前交付入口

首轮 15 项已重新提交为 [PR #20](https://github.com/SmallLightning/shouwang-yongchang/pull/20) 草稿，目标 main。逐项范围和原始对象验证见 [迁移核对](published-review-20261205/REPORT.md)。团队审图、正式游戏接入和最终验收仍待各方复核。

- [PR #14](https://github.com/SmallLightning/shouwang-yongchang/pull/14) 于 2026-12-04 13:29（UTC+8）关闭，GitHub 记录为未合并。原远端个人分支 `task/TEAM-ASSET-001-B-military` 保留首轮快照 `1267dda`，本次以 PR #20 继续送审。
- 远端现有分支中没有 `modeling-list`。Git 的远端分支查询与 GitHub 内容接口均确认该引用不存在。本地 `origin/modeling-list` 的 `3f205e6` 是旧核对基线。[Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 仍开放，现有任务卡仍指定 `modeling-list`，首轮送审留言也尚无团队回复。
- 盘点基于本地 `draft/TEAM-ASSET-001-B-models-v01` 的 `10eaf9c` 和原 PR 头 `1267dda`。两者共同祖先为 `39e3c85`，分别有 37 个和 23 个各自独有的提交。已按用户对首轮既有候选的授权，以 main 为迁移基线核对两侧文件。
- 26 个 ID 已逐项核对。15 个首轮 ID 均见于原 PR 文件快照，其中 12 个有候选模型、3 个有复用或代理登记。后续 11 项中，7 项有本地候选证据，余下 4 项待团队确认用途或史料。下面保留逐项入口和审阅事项。

## 首轮 15 项

原草稿 PR 列出 12 个候选模型和 3 项复用或代理登记。各资产的图版、取舍和回执入口见 [首轮送审清单](REFERENCE_REVIEW.md)，草稿文件见 [模型索引](MODEL_DRAFTS.md)。审图可先给出通过的资产与图版，再决定以下会改变后续模型或派生件的事项。

| 决定项 | 当前工作稿与待选内容 |
| --- | --- |
| 3D-SOL-002 长枪兵 | 衣装板的背摆中缝、结与垂片，或其他板上的平整背摆。 |
| 3D-ENM-001 基础敌方近战兵 | 工作稿将工具组放在角色左髋，胸部采用叠布。请确认侧别和胸件材质，以便统一前后参照。 |
| 3D-WPN-003 长枪 | 确认独立板 v02 与人物图的外观基准，双手握位后续按游戏线接口验收。 |
| 3D-WPN-007 盾牌 | 工作稿沿独立板黑灰边、竖背带和横握柄。请在独立板与角色持具板的暖浅边及横双带之间确定采用方案。 |
| 3D-BAT-003 军旗与队旗 | 请确认两种旗形、配色与纹样口径。获批旗与盾是 3D-ENG-006 的派生源。 |
| 3D-VMD-002 第一人称持刀／持剑代理 | 按 D046 一并决定是否保留技术样、并登记该用途的验收。 |

已可复查的接入证据见下表。正式运行尺度、碰撞、挂点和项目地图镜头以游戏线给定的接口为准。

| 证据 | 适用范围与下一项决定 |
| --- | --- |
| [四角色 R1 复装与权重](r1-repro-v01/REPORT.md) | 四套装配按模块复现，现有装配 GLB 与 PR 对应对象吻合。审图后按获批角色版本接入。 |
| [战役机位辨识](dora-preview-v01/readability-v01/equipped-v01/REPORT.md) | 已补弓、枪、盾的同机位试拍与盲辨。高位可区分四类。两个远景均难区分持盾友军和基础敌兵，高空总览难以辨认具体兵种。正式地图与标记仍待复验。 |
| [3D-SOL-002 v02 灰布斜绕与后结](../../../asset_records/models/3D-SOL-002_v02/REPORT.md) | 侧带下降、双尾外垂，七段各 481 点未检出布片或鬓发侵入五官、耳、颈和手臂。顶层仍平直，额前有离散深点，角色外观及远景辨识仍未通过。 |
| [3D-SOL-002 v03 外袖与浅麻翻口](../../../asset_records/models/3D-SOL-002_v03/REPORT.md) | 袖口分层，七段各 481 点双肘布件保持接合。未检出新增外部相交，原交臂袖口／胸衣／右腕相交仍在。远景角度仅 14–15 个明显变化像素，整件未通过。 |
| [3D-SOL-002 v04 扎脚裤和灰布鞋](../../../asset_records/models/3D-SOL-002_v04/REPORT.md) | 裤片总跨 7.10→8.20 BB，双鞋五段底面待机接地。七动作采样无新增外部相交；原 Walk 穿地约 0.51 BB 仍在。布褶、接地动作及整件验收待继续。 |
| [3D-SOL-002 v05 新鞋步行接地](../../../asset_records/models/3D-SOL-002_v05/REPORT.md) | 保留大腿旋转的候选将最低鞋底从 −0.5135 降至 −0.0020 BB，未新增外部相交。循环初段仍有约 21 毫秒回滑，试景正式配速、起停和游戏接入待验。 |
| [3D-SOL-002 v06 开圈支撑回滑](../../../asset_records/models/3D-SOL-002_v06/REPORT.md) | 7,681 点中开圈负向间隔由 160 降至 0，外部相交结果不变。Dora 的随步态试景累计滑动下降。右摆动膝仍有原有换向，正式配速及接入未验收。 |
| [3D-SOL-002 v07 右腿摆动过渡](../../../asset_records/models/3D-SOL-002_v07/REPORT.md) | 两处膝部突变降至 1.83° 和 1.08°。原外部相交不变，正常速度随步态推进的支撑残差与 v06 相同。仅完成局部步态验证。 |
| [3D-SOL-002 v08 头脸](../../../asset_records/models/3D-SOL-002_v08/REPORT.md) | 收窄下颌，拆分眉眼与浅须。七动作共 3,367 个姿势未见头脸新增外部相交。侧脸、眼窝、耳廓仍与候选设计有差异，外观未通过。 |
| [3D-SOL-002 v09 侧脸、眼窝和耳廓](../../../asset_records/models/3D-SOL-002_v09/REPORT.md) | 收窄下颌后缘并补足眼窝和耳廓层次。七动作 3,367 个姿势局部结构检查通过。对照设计稿，颊面、眼窝、内耳及头巾仍有差异，外观未通过。 |
| [3D-SOL-002 v10 头巾与鬓发](../../../asset_records/models/3D-SOL-002_v10/REPORT.md) | 额带错层，侧边三道斜布，追加枕部布层并展开后结巾尾。七段动作共 3,367 个姿势局部检查通过，头顶轮廓与布片尺度仍有差异，外观未通过。 |
| [3D-SOL-002 v10 指挥镜头与随动试装](dora-preview-v01/yc012a-encounter-v01/equipped-v01/spear-v10/REPORT.md) | 原 YC-012A 试景中 8／18 档能看出长杆，55／105 档轮廓辨识未通过。481 个单人步相、每对 961 个队列步相组合及四个实际移动时点提供右手试装证据。正式双手姿势和换姿待验。 |
| [3D-SOL-002 v10 全场景标注与调度](dora-preview-v01/yc012a-encounter-v01/panel-v01/map-label-v01/spear-v10/REPORT.md) | 修复投影和界面坐标混用及窄窗口面板遮挡，1920×1080 和 1280×720 均经原入口选队与调水岸。2.4 秒移动 5.88H。正式发布与实体鼠标待验。 |
| [3D-ENM-001 v02 左髋配件](../../../asset_records/models/3D-ENM-001_v02/REPORT.md) | 交臂手部相交 94→14 个样点，深屈腿部 481→0。步行尚有 14 点轻微袖口相交，仍是待验候选。 |
| [3D-ENM-001 v03 左髋带环](../../../asset_records/models/3D-ENM-001_v03/REPORT.md) | 三处小位移去除 v02 步行、交臂残余。8 段各 481 点，未检出左髋配件与手臂或腿部相交，九件配件与主腰带的连接保持。整件外观及正式接入待验。 |
| [3D-ENM-001 v04 头脸](../../../asset_records/models/3D-ENM-001_v04/REPORT.md) | 收窄下颌，补充上睑、暖褐虹膜、耳缘和收紧的嘴角。8 段各 481 点头面净空及左髋复查通过。发束、束箍和整体视觉尚未验收。 |
| [3D-ENM-001 v05 发束与束箍](../../../asset_records/models/3D-ENM-001_v05/REPORT.md) | 拆出鬓发短束、斜绕布箍和两条后垂片。8 段各 481 点，90 个发束和布片全程连接，未检出面部、颈部和身体相交。发冠弧度与整件外观仍待验。 |
| [3D-ENM-001 v06 肩袖与开口](../../../asset_records/models/3D-ENM-001_v06/REPORT.md) | 赭色肩袖搭片及四面围合袖口。Blockbench 显示开口，8 段各 481 点未检出新增外部相交，左髋复查通过。外观及正式接入待验。 |
| [3D-ENM-001 v07 短衣下摆](../../../asset_records/models/3D-ENM-001_v07/REPORT.md) | 前后摆拆成上下错叠的 36 个布片。8 段各 481 点与原版相比未检出新增相交时点或加深。中央开口和下摆长度仍与参考有差异。 |
| [3D-ENM-001 v08 前后中垂片](../../../asset_records/models/3D-ENM-001_v08/REPORT.md) | 前后增加跨缝布片，八段各 481 点保持腰带接合，未检出新片与四肢、髋袋或身体穿插。前垂片仍较设计稿窄，整件外观待验。 |
| [3D-ENM-001 v09 裤腿与裹布](../../../asset_records/models/3D-ENM-001_v09/REPORT.md) | 裤脚各收窄至 2.54 BB，小腿加分层裹布。Dora 五动作四机位，八段各 481 点未检出受保护接触回归。参考裤腿仍更鼓，整体外观和正式接入待审。 |
| [3D-ENM-001 v10 胸前覆盖层](../../../asset_records/models/3D-ENM-001_v10/REPORT.md) | 增加四层深赭胸片和独立浅色交领，两版七动作四机位实拍。八段各 481 点未检出受保护接触回归，旧袖部接触仍有记录。整体外观、材质和正式接入待审。 |
| [3D-SOL-003 两侧指挥远景](../../../asset_records/models/3D-SOL-003_v01/appearance-review-v01/REPORT.md) | 两侧 31–33 像素盲辨仍未能稳定区分友军和基础敌兵。候选图的短褂袖缘、双腿与鞋距更宽；先以同姿分开复测站相和服装体量。 |
| [3D-SOL-003 v02 上袖与远景复拍](../../../asset_records/models/3D-SOL-003_v02/REPORT.md) | 上袖向外下斜，褐袖外展并露出浅色内袖。Dora 两侧原尺寸复拍已完成。两名首次看图的盲读者在同一方向对新旧装配的把握接近，友军和敌兵的稳定辨认未通过。 |
| [3D-SOL-003 v03 衣摆、裤腿和站姿](../../../asset_records/models/3D-SOL-003_v03/REPORT.md) | 前、斜侧能看见浅内摆，双鞋外跨趋近设计，九动作下身复查完成。交臂仍穿前摆，整件未通过，远景盲辨见报告。此版只在本地。 |
| [3D-SOL-003 v04 腰带与标准交臂](../../../asset_records/models/3D-SOL-003_v04/REPORT.md) | 腰带尾露出浅摆，公共交臂手与下身穿插 24 组清至 0。另归档穿衣交臂试姿，肩袖仍有交叠。指挥后斜图与 v03 相同，整件未通过。此版在本地。 |
| [3D-SOL-003 v05 斜襟试样](../../../asset_records/models/3D-SOL-003_v05/REPORT.md) | 长短斜襟按参考改向和前后关系，24 原帧复拍，未检出新增手臂与襟边相交时点。衣料、脸发和指挥辨识仍待验。 |
| [3D-SOL-003 v06 发髻、鬓发和后带](../../../asset_records/models/3D-SOL-003_v06/REPORT.md) | 额带上侧露肤消除，后束、鬓发和背带有可见变化。九段动作逐时点核对，发片无新增头部与身体干涉。指挥远景两侧已经补拍，尚无新盲辨，整件未通过。 |
| [3D-SOL-003 v07 脸型、眉眼和耳廓](../../../asset_records/models/3D-SOL-003_v07/REPORT.md) | 宽颊收下颌、眉眼分层已做，九动作复核及两方向指挥镜头补拍完成。侧颊接缝、鼻唇和耳部仍有造型差异，整体和远景均未通过。 |
| [3D-SOL-003 v08 短褂与绑袖](../../../asset_records/models/3D-SOL-003_v08/REPORT.md) | 胸侧、后肩与麻布绑带分层。九动作复查无新增相交时点。指挥前斜和后斜明显变化分别仅 6、10 像素，整件与远景仍未通过。 |
| [YC-012A 地图编队试装](dora-preview-v01/yc012a-encounter-v01/REPORT.md) · [同机位持具](dora-preview-v01/yc012a-encounter-v01/equipped-v01/REPORT.md) | 复用 main 灰模候选的地图层、战术视图与指挥相机。直接沿用 0.7 倍会放大角色，弓和刀盾队出现静态横穿。等高 0.70H 后三队未检出静态横穿，同一调队状态下的编队坐标一致。持具复验中，枪、盾在隔离的 18 和 8 档可辨。[弓队后续试装](dora-preview-v01/yc012a-encounter-v01/equipped-v01/bow-readability-v01/REPORT.md)在最近机位能辨弓臂，18 档及全览仍不可辨。[v04 步行持弓](dora-preview-v01/yc012a-encounter-v01/equipped-v01/bow-readability-v01/walk-v01/REPORT.md)筛出 C1、C2 与队友横穿，C4 通过所测步态相位的筛查。[完整调度面板](dora-preview-v01/yc012a-encounter-v01/panel-v01/REPORT.md)确认 55 档能从面板识别并调度兵种。[地图提示试装](dora-preview-v01/yc012a-encounter-v01/panel-v01/map-label-v01/REPORT.md)验证 105 档四队名及原调队路线跟随。正式标识和槽位仍待游戏线确认。 |
| [编队旗帜](../../../asset_records/models/3D-BAT-003_v01/formation-readability-v01/REPORT.md) | 同款队旗从队尾试摆移到队侧，前斜远景遮挡明显减少。接近侧缘仍呈细条，正式旗纹、编队位置和远景标记待游戏线确认。 |
| [3D-SOL-005 预备队试景](../../../asset_records/models/3D-SOL-005_v01/REPORT.md) · [原地图预备队试装](../../../asset_records/models/3D-SOL-005_v01/yc012a-reserve-v01/REPORT.md) | 原第 4 队与第 1 队等高共用弓手。单波校场未到达，第三日通过换波和抵达复验。55 档可从面板读预备状态，模型远景无法单独识别。其他兵种预备槽、获批源和正式标记待游戏线确认。 |
| [Walk 接地](dora-preview-v01/walk-contact-v01/grounding-v02/REPORT.md) · [循环过渡](dora-preview-v01/walk-contact-v01/loop-v03/REPORT.md) · [直行接触](dora-preview-v01/walk-contact-v01/forward-travel-v04/REPORT.md) | 四同版角色已补原地接地、循环和直行试景。v04 等速比 v03 减少直行滑移，随相位推进为接入实验。正式速度、换脚、起停、转向、装备随动和碰撞待验。 |
| [3D-VMD-008 装备随动](../../../asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/REPORT.md) · [v04 直行持具](../../../asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipped-walk-v04/REPORT.md) | Dora 已复验五件试装装备。刀鞘调整后，v03、v04 各 481 个直行姿态未检出非握持表面横穿。正式挂接入口、挂扣、连续动作与装备偏移由游戏线确认。 |
| [3D-WPN-006 满载佩戴](../../../asset_records/models/3D-WPN-006_v01/quiver-wear-motion-v01/REPORT.md) · [v04 满囊与 C4 联检](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/REPORT.md) | 五支实物箭、囊体及麻带的同载取样通过穿插筛查。跨胸带和肩后箭羽与候选图有差距，佩戴外观预审未通过。正式挂点与抽箭仍待接入。 |
| [3D-WPN-006 跨胸带试装](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-reuse-v01/REPORT.md) | Dora 已读出左肩到右腰的浅麻斜带。屈臂 226／481 个时点在右腰连接与右前臂发生横穿，两张实际补拍姿势均复核。佩戴外观未通过。 |
| [3D-WPN-006 腰带接续与抬高满囊](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-reuse-v02/forearm-clearance-v02b/REPORT.md) | 新版正面显露左肩后的箭羽，单人五动作各 481 点和原三人队列均通过严格表面横穿筛查。腰带扣接、肩桥贴合及交领层次仍待完成，整套佩戴外观未通过。 |
| [3D-WPN-006 交领与麻带层次](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-layers-v03/REPORT.md) | 同姿实拍确认收短领端后正面明显 X 消失。肩桥细缝、腰带扣接仍待，整套外观未通过。五动作和三人队列密集穿插筛查通过。 [同版 Blockbench 工程](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-layers-v03/editable-source-v01/REPORT.md)已完成原生打开、编辑与重开验证。 |
| [3D-WPN-006 原生 GLB 状态试装](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-layers-v03/native-export-v01/REPORT.md) | Blockbench 原生分件导出在 Dora 验证了五箭、撤第 3 支、空囊和恢复。七动作各 481 点通过穿插筛查。Chest 与 HandL 的引擎挂点探针偏离预期，正式挂接未通过。 |
| [3D-WPN-006 单角色实时随动](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-layers-v03/native-export-v01/live-bind-v01/REPORT.md) | 分件按当前动作随动，同一角色连续步行中切换五箭、四箭、空囊并恢复，另验证根节点转向到 105°。候选 Chest／HandL 在隔离 Dora 通过实时复验，正式游戏挂点与事件仍待。 |
| [3D-WPN-006 v04 腰端布套](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-waist-v04/REPORT.md) | 同版编辑源、原生分件 GLB 和 Dora 实拍已补。前后折片与盖片共面接触，七动作各 481 点未检出新增横穿。常规满囊后斜遮住背面收口，肩桥、正式挂点和完整佩戴外观仍待。 |
| [3D-WPN-006 v05 连续绕肩](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/harness-shoulder-v05/REPORT.md) | 连续肩带的原生编辑源与 GLB 已复验。肩顶内侧静止垂距中位值由约 0.00718 降至 0.00219，腰端位置保留，七段动作各 481 点未检出指定横穿。整体外观与正式挂点仍待。 |
| [3D-WPN-006 v06 囊口与内衬](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/quiver-profile-v06/REPORT.md) | 保留原口沿斜度并连成削角口，遮住初版内腔露出的浅带，五个箭槽不变。独立与配装两版原生导出均有实拍，七动作各 481 点通过本轮筛查。完整佩戴外观仍待。 |
| [3D-SOL-001 v07 短袄与袖口](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-jacket-v07/REPORT.md) | 灰绿翻边和浅麻袖口已分层。原生导出及九组 Dora 同姿态实拍已归档。七段动作各 481 点没有新增受测部件对横穿，交叉臂在胸腰及护腕的既有横穿仍存。整体衣装外观未通过。 |
| [3D-SOL-001 v08 交叉臂动作](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-crossarms-v08/REPORT.md) | Dora 正斜高机位能读出错高交叠，961 点内袖口对胸腰及护腕横穿降至零。肩部接合与袖内开口仍需处理，完整人物外观未通过。 |
| [3D-SOL-001 v09 肩袖和肘部接合](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-sleeve-junction-v09/REPORT.md) | 袖口裸肘收束并向里延伸，三组交叉臂实拍露出的绿内壁减少。肩顶转为斜面，袖口实体相交及肩缝残留。七段各481点的受测外部对无横穿，整体衣装未通过。 |
| [3D-SOL-001 v10 袖口净空试作](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-cuff-clearance-v10/REPORT.md) | 七段各961点的浅麻袖口与同侧裸臂横穿由13,454次检出降至零。实拍内侧翻边偏薄并上翘，露出的绿内壁反增。保留为本机净空试件，外观未通过。 |
| [3D-SOL-001 v11 浅麻翻边](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-cuff-fold-v11/REPORT.md) | 增厚外侧麻边，三组实拍的绿内壁可见范围缩小。两侧袖口对裸臂 7×961 仍未检出横穿。圆肘、翻边外挑及围合仍与图有差距，整套衣装未通过。Dora 使用 v10 原生底座的袖口替换试件。 |
| [3D-SOL-001 v12 短袄侧开弧](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-slit-v12/REPORT.md) | 左侧跨步能读出前后摆之间的开衩，两条垂带恢复。站姿六对摆片／大腿无严格横穿，步行右前摆仍有3点，深屈膝和腰套、斜带处仍有相交。整体未通过。 |
| [3D-SOL-001 v13 摆片随动](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-follow-v13/REPORT.md) | 普通单膝的右前摆和两条垂带对裤腿横穿均清除。深屈膝的右前摆遮腰带且多处相交增加，整体未通过，保留对照。 |
| [3D-SOL-001 v14 深屈膝垂带随动](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-tail-v14/REPORT.md) | 深屈膝回撤两片前摆补偿后腰带重新可读，两垂带／右裤腿 221/287→0；短垂带对前摆相交增加，前摆上翻与原裤腿穿插仍在。整体未通过。 |
| [3D-SOL-001 v15 短垂带随动修正](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-short-tail-v15/REPORT.md) | 深屈膝短垂带对右前摆的相交 481→35，右裤腿保持 0，短带与腰结始终相连。右前摆与裤腿仍有 249 点且前摆硬翻，整体未通过。 |
| [3D-SOL-001 v16 右前摆连续形变](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-surface-v16/REPORT.md) | Dora 实跑确认右前摆上沿局部固定并连续形变。深屈右前摆对裤腿、裤褶、两腰套片和斜带横穿均降为 0，腰结读形改善。侧面硬掀及左摆等缺陷残留，整体未通过。 |
| [3D-SOL-001 v17 双侧前摆](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-drape-v17/REPORT.md) | 左前摆对左裤腿 45→0，右裤腿维持零，右护腕 155→91。峰值 BBMODEL 的编辑已能直接进入 GLB 重建。实拍左摆略下垂，侧面抬起与其他外观偏差仍在。整体未通过。 |
| [3D-SOL-001 v18 短袄中缝](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-center-v18/REPORT.md) | 正面站姿中缝 0.633→0.143 BB，侧开原网格保留。七段各481点、57对检查无新增横穿，深屈峰值四机位像素全等。侧开尖角、腰结和整体布料仍偏离设计稿。整体未通过。 |
| [3D-SOL-001 v19 短袄侧开](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-side-gore-v19/REPORT.md) | 两侧步行侧开更尖，原右前摆／护腕91→37，步行右大腿3→0。七段各481点、159对无新增横穿，六片无检出自相交。整体未通过。 |
| [3D-SOL-001 v20 胯布底色](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-lining-v20/REPORT.md) | 隔离测试定位开口内暗绿布片，六面复用灰褐裤图集坐标。步行两侧对照看见暗绿填色消失，几何与动作二进制核验等价。整体未通过。 |
| [3D-SOL-001 v21 Blockbench 原生双端点](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-native-export-v21/REPORT.md) | Blockbench 5.2.2 原生打开并导出双端点，校正短带多轴顺序和材质画布。Dora 组装后 11 组与 v20 像素全等，七段 481×159 穿插结果逐相位一致。完整形变仍经脚本组装，整体验收未通过。 |
| [3D-SOL-001 v22 前摆与垂带](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-skirt-clearance-v22/REPORT.md) | 深屈膝右前摆对护腕、短带、长带 37/18/12→0。七段各481点、228对无新增横穿。短带在单膝和步行仍有相交，深屈前摆上掀，整体未通过。 |
| [3D-SOL-001 v23 单膝与步行短垂带](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-sash-motion-v23/REPORT.md) | 短带对右前摆单膝479→0、步行260→0。七段各481点同组228对无新增横穿，深屈三组对照像素全同。整体视觉及正式接入未通过。 |
| [3D-SOL-001 v24 浅麻腰结](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-sash-knot-v24/REPORT.md) | 闭合折边体在实拍中与腰带区分更清楚，两带接合保持。腰结对121网格七段各481点未检出新增横穿，右裤腿相交49→37。整体外观与正式接入仍未通过。 |
| [3D-SOL-001 v25 深屈前摆与动作切换](../../../asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-deep-fold-v25/REPORT.md) | 深屈前摆下缘局部改善，七段采样无新增横穿。Dora 从深屈切回站姿、步行、普通单膝，显式归零后三组同相位原帧均为 0 像素差。整体外观和正式游戏接入待验。 |
| [3D-SOL-001 v26 深屈前摆上段](../../../asset_records/models/3D-SOL-001_v26/REPORT.md) | 左上段倾角差 42.75°→20.86°。七段各 481 点无新增横穿，Dora 带弓和无弓的正面改动区域一致。右片改善较小且仍上掀，整体外观和正式接入未通过。 |
| [3D-SOL-001 v27 腰带布层](../../../asset_records/models/3D-SOL-001_v27/REPORT.md) | 正、斜侧可辨浅麻搭接和深褐底层，站姿正面取样有 1,001 像素由浅色转为暖褐。对其余 121 网格、七动作各 481 点未检出新增横穿，腰结原接合保留。腰结侧别、较暖厚布层及正式接入仍未达整体验收。 |
| [3D-SOL-001 v28 腰结换侧](../../../asset_records/models/3D-SOL-001_v28/REPORT.md) | 腰结移到正面画面右侧，短左长右与两份参考稿一致。七段各 481 点腰结与两带、腰带接合保持，360 对未检出新增横穿。长带露出长度与布结对比仍有差异，整体外观和正式接入未通过。 |
| [3D-SOL-001 v29 垂带比例](../../../asset_records/models/3D-SOL-001_v29/REPORT.md) | 短带越过衣摆，长带露出约腰带宽 0.45 倍。两带下段加宽，七动作各 481 点对 241 组无新增横穿且带根接合保持。深屈正面两带局部读成同一浅色，整件外观及正式接入未验收通过。 |
| [3D-SOL-001 v30 衣摆轮廓与侧开口](../../../asset_records/models/3D-SOL-001_v30/REPORT.md) | 站姿衣摆最大宽 8.275→7.882 BB，前摆中段更平、侧口更明显。左前摆内层修正后，七段各 481 点对 478 组无新增横穿及自穿，深屈峰值前摆原顶点保持。参考侧口仍更深，整件外观和正式接入未通过。 |
| [3D-SOL-001 v31 弓箭手下颌与鼻梁](../../../asset_records/models/3D-SOL-001_v31/REPORT.md) | 下颌三层叠块合为连续斜面，鼻梁收窄减凸；同机位正侧和持弓全身可见。七段各 481 点对 237 组无新增横穿，耳、眼、鼻、口、头皮、颈接合保留。下一处可见差异为眉眼表现和发块尺度，整体外观与正式接入待验。 |
| [3D-SOL-001 v32 弓箭手眉眼](../../../asset_records/models/3D-SOL-001_v32/REPORT.md) | 正面、斜侧、转头可辨上眼睑、棕色虹膜和高光。七段各 481 点、每段 699 对无新增横穿，六组眉眼接合保持。交臂弓和左上睑原有 23 点仍在，近眼偏圆，整体外观与正式接入待验。 |
| [3D-SOL-001 v33 弓手发型](../../../asset_records/models/3D-SOL-001_v33/REPORT.md) | 中分额高接近候选，斜侧鬓角露肤修复。七动作各 481 个时点未检出头发与眼眉、身体或装备新增横穿。发际中心仍近平，后束缺分片。整件外观及正式游戏接入未通过。 |

## 已关闭 PR 的首轮文件快照

[PR #14 的 Files changed](https://github.com/SmallLightning/shouwang-yongchang/pull/14/files) 在 `1267dda` 共列出 270 个变更路径。逐项与远端 [B 包资产表](https://github.com/SmallLightning/shouwang-yongchang/blob/1267dda47ffafc1d818ca4b6ad879ea945aa2d56/tasks/TEAM-ASSET-001/B/ASSETS.md) 的首轮资产 ID 对照，15 个目录全部命中，后续 11 个 ID 未进入此次草稿。资产目录共 247 个路径，B 包试景和说明共 23 个路径。

- 12 个候选模型目录均包含 BBMODEL、GLB、原参照 PNG 和报告。4 个角色目录各含独立工作稿及 R1 装配版 GLB，同 8 个独立道具合计 16 个 GLB。
- 3D-SOL-005、3D-VMD-002、3D-VMD-008 在草稿中均有复用或代理来源记录。其中 3D-SOL-005 编队试景和 3D-VMD-008 的[手背腰实体装备随动与卸装](../../../asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/equipment-follow/REPORT.md)、[长枪和盾牌试装](../../../asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/spear-shield-follow/REPORT.md)属于后续本地取证。
- 31 张原参照 PNG 均在首轮变更中。检查时没有团队回执、PR 评审或行内评审，首轮仍为送审工作稿。

运行接口另外与旧 `modeling-list` 核对基线 `3f205e6` 的 [YC-012A 团队灰模替换契约](https://github.com/SmallLightning/shouwang-yongchang/blob/3f205e6ae7930fd399dfbc3047e28085c6c190aa/tasks/TEAM-ASSET-001/YC012A_TEAM_CONTRACT.json)及 [候选契约](https://github.com/SmallLightning/shouwang-yongchang/blob/3f205e6ae7930fd399dfbc3047e28085c6c190aa/tasks/TEAM-ASSET-001/ASSET_CONTRACT_CANDIDATE.json)逐项核对。B 包 26 个 ID 都有候选行，均未列入 YC-012A 按资产登记的 `byAsset`。正式运行路径、宽高深和碰撞口径均为 TBD，由游戏线和指定验收人确定。现有试景值继续用于对照。

## 后续 11 项本地记录

| 资产 | 当前证据 | 进入下一步所需 |
| --- | --- | --- |
| 3D-SOL-004 小队队长 | [窄肩条设计 v01](../../../asset_records/models/3D-SOL-004_v01/REFERENCE_PROMPT.md) · [装拆与贴合 v02](../../../asset_records/models/3D-SOL-004_v02/REPORT.md) · [Dora 队列远景](../../../asset_records/models/3D-SOL-004_v02/formation-validation-v01/REPORT.md) | 两种袖形通过动作贴合采样。队侧旗能提示小队位置，窄肩条在队列中仍无法标清队长。所属兵种、佩戴侧和正式挂位待确认。 |
| 3D-SOL-006 伤兵 | [短臂布打开与搭合 v02](../../../asset_records/models/3D-SOL-006_v01/REFERENCE_PROMPT.md#v02-短臂布拆装局部校正版) · [独立臂布工作稿](../../../asset_records/models/3D-SOL-006_v01/REPORT.md) · [v02 左右整身、扶臂和慢走实拍](../../../asset_records/models/3D-SOL-006_v02/REPORT.md) | 以原长枪兵候选作空手试装，双侧布片通过所测动作的净空，肩衣仍有交叠。正式角色、侧别和配件槽未定。 |
| 3D-ENM-002 敌方远程兵 | [总览及四张分板 v02](../../../asset_records/models/3D-ENM-002_v01/REFERENCE_PROMPT.md#v02-修订候选) · [本地 Blockbench 工作稿与 Dora 预览](../../../asset_records/models/3D-ENM-002_v01/REPORT.md) | 审低顶包发布巾、角色右后单袋。侧别以总览和后侧板为依据；配饰板局部只参考形状。正式挂位和装备由游戏线定。 |
| 3D-ENM-003 精英敌人 | [总览及四张分板 v01](../../../asset_records/models/3D-ENM-003_v01/REFERENCE_PROMPT.md) · [本地工作稿、静态肩布及 Dora 停顿预览](../../../asset_records/models/3D-ENM-003_v01/REPORT.md) · [全身和局部外观预审](../../../asset_records/models/3D-ENM-003_v01/appearance-review-v01/REPORT.md) | 现有模型外观预审未通过，宽度轮廓、两道肩布和腰绳仍需修正。先确认 [薄肩布及斜腰绳 v02](../../../asset_records/models/3D-ENM-003_v01/REFERENCE_DETAIL_CLOTH_DRAFT_v02.png)的两个薄折、左腰高点及独立结落点。 |
| 3D-ENM-004 敌方将领 | [总览及四张分板 v01](../../../asset_records/models/3D-ENM-004_v01/REFERENCE_PROMPT.md) · [本地工作稿](../../../asset_records/models/3D-ENM-004_v01/REPORT.md) · [步行与深屈膝修订 v02](../../../asset_records/models/3D-ENM-004_v01/coat-motion-v02/REPORT.md) · [单膝抬起修订 v03](../../../asset_records/models/3D-ENM-004_v01/coat-motion-v03/REPORT.md) · [当前本机审查](../../../asset_records/models/3D-ENM-004_v01/REPORT.md#当前本机审查) | 补充 [腰封正背及跨侧 v02](../../../asset_records/models/3D-ENM-004_v01/REFERENCE_DETAIL_SASH_DRAFT_v02.png)。请确认角色左腰是否作为高点及左前垂布折法。 |
| 3D-BAT-007 遗留装备 | [候选源和 Dora 试摆](../../../asset_records/models/3D-BAT-007_v01/REPORT.md) | 确认 3D-WPN-002、005、007 源版本、摆放位置与交互。 |
| 3D-ENG-006 破损盾与旗帜 | [制作卡](PRODUCTION.md#3d-eng-006) · [同尺寸工作稿与 Dora 同机位对照](../../../asset_records/models/3D-ENG-006_v01/REPORT.md) | 同尺寸候选已验证。待盾和旗源批准，以及正式状态与碰撞替换确认。 |
| 3D-VMD-003 持枪视图 | [制作卡](PRODUCTION.md#3d-vmd-003)，第一人称后续候选 | 确认 D046 下的技术样用途。若保留，使用获批 3D-WPN-003 与双握接口。 |
| 3D-VMD-004 持弓视图 | [制作卡](PRODUCTION.md#3d-vmd-004)，第一人称后续候选 | 确认技术样用途。若保留，使用获批 3D-WPN-004、005 与持弓、拉弦手接口。 |
| 3D-VMD-005 持盾视图 | [制作卡](PRODUCTION.md#3d-vmd-005)，第一人称后续候选 | 确认技术样用途。若保留，使用获批 3D-WPN-007 与遮挡窗口口径。 |
| 3D-WPN-012 后续远程装备 | [制作卡](PRODUCTION.md#3d-wpn-012)，史料待核 | 由团队先批准形制及史料依据，再展开参照与模型。 |

D046 将第三人称定为正式日常玩家视角。VMD-002、003、004、005 的旧第一人称任务须由游戏线决定是否保留技术样。镜头依据为 [当前 D046 镜头文件](https://github.com/SmallLightning/shouwang-yongchang/blob/3f205e6ae7930fd399dfbc3047e28085c6c190aa/docs/CAMERA_DIRECTION_AND_CINEMATIC_GUIDE.md)。审图回执按资产 ID、图版版本、决定、审阅人和日期登记。持具、尺度、挂点和碰撞决策附对应游戏线版本或回执。
