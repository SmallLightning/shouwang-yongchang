# 六人团队协作规范 v1.0

## 1. 团队成员
- 项目负责人：浮风（fufeng）
- 设计与协调：泠朔
- 成员A：柯（GitHub `Octidote`）
- 成员B：zzzbhhh（GitHub `Hbzzz`）
- 成员C：Koi7（GitHub `duyuxuan922`）
- 成员D：Jasmine（GitHub `Seg1206`）
- 成员E：zzzkf（GitHub `ZhouKefan`）

## 2. 协作模式
中央设计＋任务分发＋Git任务分支＋接力开发。
不按固定专业部门划分。成员按任务轮换负责人、协作者和复核者。

## 3. 权限
- 浮风拥有最终设计与合并验收决定权。
- 泠朔协助维护设计、拆解任务、生成提示词和审查成果。
- 队友可在任务范围内优化实现细节。
- 影响相邻模块的改动必须先沟通。
- 核心玩法、剧情、地图布局、历史表达和技术路线变更必须经浮风批准。

## 4. GitHub规则
- main始终保持可运行。
- 一般任务使用独立分支 task/YC-XXX-short-name。TEAM-ASSET-001 每包从 modeling-list 建立指定个人分支，分包 PR 目标为 modeling-list。
- 一般任务分支从最新 main 创建；专项任务按 Issue 指定基线。
- 完成后提交PR，不得自行合并。
- PR必须包含任务编号、修改文件、测试结果和REPORT.md。
- 先最多允许2个同时修改代码的任务；其他成员可做资料、设计、素材和测试。
- 依赖任务未合并前，不得在旧分支上开发后续任务。

## 5. 任务流程
1. 确认设计。
2. 建立GitHub Issue。
3. 提交tasks/YC-XXX/PROMPT.md与ACCEPTANCE.md。
4. 指定负责人和复核人。
5. 从 Issue 指定的基线创建任务分支。
6. Codex先读AGENTS.md、CURRENT_STATUS.md和任务文档。
7. 实现并测试。
8. 提交REPORT.md和PR。
9. 人工验收。
10. 合并后更新日志和项目状态。

## 6. 交接包
必须包含：
- 完成内容
- 修改文件清单
- 对外接口与数据结构
- 实际测试结果
- 已知问题
- 下一棒说明
- 分支和commit信息

## 7. 时间管理
异步协作，不强制每日固定工时。以可验证交付为准。
任务状态：Ready、In Progress、Review、Done、Blocked。
任务暂停时必须提交当前代码和进度说明。

## 8. 远程工具
Remote Desktop Commander主要由浮风使用，用于主电脑检查和整合。其他成员使用自己的Codex和Git，不需要连接浮风电脑。
