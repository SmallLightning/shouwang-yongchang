# YC-000A — Dora SSR 最小可运行场景验证

任务状态：已由浮风批准实施；只允许技术原型，不允许扩大范围。

## 工作前必须读取
- README.md
- AGENTS.md
- handoff/CURRENT_STATUS.md
- docs/GAME_DESIGN.md
- docs/MAP_DESIGN.md
- 本地 Dora SSR 1.10.2 API 与示例（安装位置 C:\Daily_Software\Dora SSR）

## 任务目标
1. 验证项目入口 init.ts 是否能够经 Dora SSR 1.10.2 的 TypeScript 转译后启动。
2. 在画面中显示简单测试地面和一个占位主角（已有引擎测试素材或最简程序化占位表现即可）。
3. 使用当前版本可用的 Node、Sprite、Camera2D 建立最小场景和固定镜头，视觉上可辨认地面和角色的相对位置。
4. 重复运行时，不应无端叠加重复的场景节点。
5. 明确坐标系、父子节点与场景清理方法，说明哪些是实际运行验证的。

## 严格限制
- 不制作正式码头美术和完整地图。
- 不实现角色移动、碰撞、NPC、对话、任务、战斗和历史剧情。
- 不自行决定最终2.5D投影的美术方案。
- 不修改 docs/GAME_DESIGN.md、docs/MAP_DESIGN.md、docs/DECISIONS.md、.agent/ 下内容。
- 不安装依赖、不删除无关文件、不新建或推送远程GitHub仓库。
- 尽量少新增文件；新增源码必须符合 Dora SSR 1.10.2 真实API，不得臆造。
- 如测试无法实际运行，报告原因，不得声称运行通过。

## 验收
- [ ] init.ts 的改动与其转译产物来源清楚。
- [ ] Dora 打开后能看到占位地面和主角，或明确报告阻塞。
- [ ] 摄像机/坐标基础定义清楚。
- [ ] 重复进入场景无节点堆积，或明确报告尚待验证。
- [ ] 不含多余功能、不越界修改设计。

## 完成报告
更新 logs/DEVLOG.md、handoff/CURRENT_STATUS.md，记录：修改文件、测试步骤与实际结果、已知问题及人工验收步骤。最终向负责人汇报，不自行推进到下一任务。

## 执行范围补充（浮风批准）
- 只允许访问项目根目录及其子目录，以及已知的 Dora 安装目录 C:\Daily_Software\Dora SSR 中与 API/示例直接相关的明确子目录。
- 严禁从 C:\、用户主目录、Documents、Downloads、AppData 或其他磁盘根目录进行递归搜索/枚举。
- 不运行全盘 Get-ChildItem -Recurse、where /r、递归 find、索引或全盘文件扫描。
- 若无法在已知 Dora 安装目录找到所需API资料，报告缺失并停止，不要扩大搜索范围。
- 先在项目根目录确认当前工作目录，再检查项目内已知文件；只读查看不要超出任务需要。
- 当前可修改范围仅限 init.ts 及实现最小场景确实必需的新文件；不修改其他文档和资源，除非任务最后只更新 logs/DEVLOG.md 与 handoff/CURRENT_STATUS.md。
