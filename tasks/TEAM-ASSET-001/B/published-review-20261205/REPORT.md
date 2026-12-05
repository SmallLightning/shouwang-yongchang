# B 包首轮候选 · 迁移核对

2026-12-05。旧 `modeling-list` 已合入 main，远端无此分支。B 包 [PR #14](https://github.com/SmallLightning/shouwang-yongchang/pull/14) 已关闭、未合并；首轮候选仍保存在 [`1267dda`](https://github.com/SmallLightning/shouwang-yongchang/tree/1267dda47ffafc1d818ca4b6ad879ea945aa2d56)。[Issue #2](https://github.com/SmallLightning/shouwang-yongchang/issues/2) 仍打开，原描述仍指向旧目标，已查到的唯一首轮审图留言是送审请求，未见审批回执。用户于 2026-12-05 明确授权采用 `main` 作为 B 包首轮候选的新草稿 PR 目标。

已创建 [PR #20](https://github.com/SmallLightning/shouwang-yongchang/pull/20)。目标 main，当前为打开的草稿，远端头提交 5094230a73f653a0e32413176f2a62206837d970。

## 迁移范围

按已公开的首轮提交迁移 15 项，含 12 项模型工作稿和 3 项复用记录。共核对 16 个 GLB、32 个 BBMODEL（含独立模块）、31 张候选参考 PNG、92 条既有文件校验值。资产条目、源文件、GLB 骨架与动作列表见 [逐项数据](PUBLISHED_SCOPE.json)，原送审图版和制作记录见[首轮送审表](https://github.com/SmallLightning/shouwang-yongchang/blob/1267dda47ffafc1d818ca4b6ad879ea945aa2d56/tasks/TEAM-ASSET-001/B/REFERENCE_REVIEW.md)。

以 [`941f7d2`](https://github.com/SmallLightning/shouwang-yongchang/commit/941f7d2aff16e2e1220f3275f335c1162150edbf) 为 main 核对基线，旧 B 分支与其共有基线 `3f205e6`。Git 合并计算结果是树 `6d8380c3d7869ffd91eb460fdd047551480c4d58`。只新增 B 包候选、交接文档和既有公开试景的 270 个文件，其中每个 Git 对象均与原远端 B 文件相同，main 基线中的 9,166 个路径全部保留。P2/P3 后续候选与首轮各工具试景仍按各任务状态保留，首轮 PR 只包含已公开候选。

[同版人物外观核对](appearance/REPORT.md)覆盖四个首轮人物的五视图与补充站姿。模型均与送审候选存在可见外观差异，正式外观验收仍待完成。

[八件独立件同版外观核对](props-appearance/REPORT.md)覆盖七件装备和一组旗帜的静态五视图，逐项记录轮廓、分件、差异和待验项。补充试景确认褪靛与暗赭候选贴图可应用于军旗和队旗。

## 首轮三项复用记录

- 预备队（SOL-005）的既有 Dora 试景录有三组各四人。三份装配 GLB 的 SHA-256 与 PR #20 精确头提交一致，八张归档实拍也与当次记录匹配。复用了空手源模型，可核对队列遮挡和远景色块。正式校场、编队标记和获批装备仍待接入。 [编队报告](../../../../asset_records/models/3D-SOL-005_v01/REPORT.md)
- 持剑与持刀视图（VMD-002）在此提交只保留第一人称技术样的复用来源。D046 已明确正式玩家视角采用第三人称，第一人称技术样是否保留仍由游戏线确认。 [D046 原文](https://github.com/SmallLightning/shouwang-yongchang/blob/5094230a73f653a0e32413176f2a62206837d970/docs/DECISIONS.md#L82)
- 第三人称装备代理（VMD-008）已有手、背、腰候选随动试景。此次按 PR #20 同版刀盾兵和完整盾，补做了本机破盾候选同挂点的五组状态替换。盾面侧可辨缺口，步行后斜视同姿画面中缺口被遮住。正式游戏挂点仍待确认。 [完整盾与破盾实拍](../../../../asset_records/models/3D-VMD-008_v01/runtime-attachment-v01/shield-damage-swap/REPORT.md)

## 正式验收缺项

- 四个重要人物的图版尚待逐件批准，长枪兵背摆、基础敌兵工具带侧别及胸件形制待裁决。
- 独立件仍待图版确认，长枪外观与盾牌边色、背带和横握柄按原送审问题取舍，军旗纹样待审批。
- 预备队需登记获批的三兵种组合。VMD-002 的第一人称代理按 D046 等游戏线确定是否作为技术样收录。VMD-008 需获批装备源和正式手、背、腰挂接参数。
- 静态文件和既有试景证据支撑参照审阅。正式尺度、碰撞、装备动作、实际游戏镜头、接入与负责人签收仍待处理。

## 复跑

在 D 盘现有仓库运行 `check-published-scope.py <仓库绝对路径> <输出目录>`。脚本对固定的两个 Git 提交读取模型原始对象、解码 PNG 和等效合并树，核对已公开范围；位置、内容和批准状态分别以结果、任务清单和对应 Issue 为依据。
