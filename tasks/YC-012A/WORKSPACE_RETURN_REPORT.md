# YC-012A 接回 Dora 工作空间

2026-11-27。现可从原项目的 Web IDE 文件树打开 [preview.lua](preview.lua)，选择 **Run This（运行当前文件）** 试玩。默认从历史虚构声明进入，选「继续检查点」可恢复本入口自己的进度。键位、保存路径和重开操作见 [README](README.md)。

## 来源与隔离

| 项目 | 核对结果 |
|---|---|
| 外部候选 | C:/Users/章智皓/Documents/ChatGPT/开源游戏大赛/YC-012A-graybox-flow，分支 task/YC-012A-graybox-flow，HEAD 为 740cb3459ae0830b3df0b9b0d0449ac7d3319c21 |
| 目标 | C:/Users/章智皓/AppData/Roaming/IppClub/DoraSSR/守望·永昌/tasks/YC-012A/。开工时目录不存在 |
| 接回文件 | 按提交树限定到 tasks/YC-012A，共 342 个文件、6,324,301 字节。逐项校验源工作副本、Git 对象、既有 SHA-256 清单及初始复制件。交付中已有的正式取证也随包保留 |
| 资产契约 | ASSET_CONTRACT.json 的源／目标 SHA-256 均为 **76B9A8B1236966EF883E1761B11BAEDD8C6D135344A16E518EFFBBDBF89C0EB4**。核对 38 个独立目录 ID，实跑加载 224 个注册视觉实例、260 个静态碰撞体，主角 GLB 有 5 个动画 |
| 原工程保护 | 原工作树停在 modeling-list 的 c4ec5d9839f461393c108214c73e52594623a3cc。开工时已有两份 tracked 修改和 850 条未跟踪记录。接回范围限定本任务目录。根 init.ts、init.lua、README.md 和 docs/3D_ASSET_CATALOG.md 已做前后哈希对照 |

初次复制件与来源逐项哈希见 [原件／初始复制清单](workspace_delivery/source_copy_sha256.csv)。初始的 README、entry.lua 和 SHA256SUMS.txt 在 [原字节留档](workspace_delivery/source_bytes/) 中保留。接回版修改任务 README、给 entry.lua 加可选宿主参数并更新本地校验清单。其余候选交付文件沿用提交原字节。新增 preview.lua、工作空间专用复验脚本、报告和本次证据；每个静态交付文件的当前 SHA-256 见 [接回版清单](SHA256SUMS.txt)。

建模组／仓库管理线程仍可只读获取外部候选原路径的契约。38 个 ID 的逐项名单在 [预检记录](workspace_delivery/preflight.json)。未发现此次复制产生的契约差异。逻辑身高 1H、门洞和地图数据均沿用本次交付。新美术模型对接和未冻结的比例仍需后续审批。

## 工作空间启动机制与依赖

本机 Dora SSR 1.10.2.10 在 Script/Dev/WebServer.yue 的文件运行分支中将选中文件与项目工作目录交给 Script.Dev.Entry.enterEntryAsync；后者添加搜索路径、加载文件并调用文件返回的函数。preview.lua 由此定位本任务目录，并将其放在搜索路径首位，加载已接回的本地模型和剧情模块。试玩检查点保存在本目录 workspace_delivery/local/checkpoint.txt。进入 Web IDE 试玩无需盘符映射、Python 或复制引擎，沿用用户本来的窗口和显示设置。F10 正常退出时返回 Dora 开发工作空间。

独立测试启动器 run.ps1 仍支持 FHD、restart 等原复验模式，使用已安装的 C:/Daily_Software/Dora SSR 和临时 W 盘映射。复验时只为新进程建了安装目录 Dora.exe 的硬链接；两份测试引擎链接已移除。候选仓库的缓存、Git 数据和凭证未复制。目标任务目录内 runs、_runtime、workspace_delivery/test-data 等内容是接回实测在本机产生的记录或缓存，不在静态交付清单内。玩家存档与测试存档分开。

## 运行结果

| 场景 | 实际验证 |
|---|---|
| 原路径首次启动 | 独立 Dora 进程调用已安装引擎的 Dev.Entry.enterEntryAsync，参数为 file、实际原项目根、接回版 preview 的绝对路径。状态为 running/file，实际客户区帧缓冲 1280×720。解析出的顾溯川 GLB 路径在接回目录内 |
| 命名、移动、首个交互 | 使用共享宿主的真实游戏循环。程序驱动命名“回接试玩”、读回姓名、按引路移动约 1.526H，近距离和老船家对话，确认后剧情节点从 1 变为 2。已目检包含游戏画面、中文对话与 Dora 开发工具栏的原生帧 |
| 退出和再次启动 | 走入口正常结束路径，检查世界根已卸载、相对鼠标已释放。新的 Dora 开发宿主进程从独立测试槽恢复相同姓名与节点 2。原启动器另一次新进程从 FHD 测试槽读回第 3 天结尾 |
| 从接回目录完整复跑 | FHD 实际缓冲 1920×1080，连续到达 14 个主线节点；完成第一天、第二天两次单波演练和第三天三波演练。额外通行环线经过主桥和次桥中点。北岸和南岸民居、宗祠、粮仓均进屋实测。南岸替换件同场验证，水域和门楣阻挡断言通过 |
| 用户当前窗口 | 原 Dora 进程 PID 8216 保留。本次自动验收使用独立隐藏进程，调用同一个引擎文件运行器，隔离宿主跳过 HTTP/WS 服务。没有向现有窗口发送 Run、停止、键盘或鼠标操作 |

[首次工作空间运行记录](workspace_delivery/evidence/workspace_start/trace.txt) · [新宿主读档](workspace_delivery/evidence/workspace_restart/trace.txt) · [三天完整记录](workspace_delivery/evidence/full_flow/trace.txt) · [结尾重启](workspace_delivery/evidence/full_flow_restart/trace.txt)

### 实机帧与限制

[码头对话](workspace_delivery/evidence/workspace_start/workspace-boatman.png) · [民居室内](workspace_delivery/evidence/full_flow/indoor-review.png) · [结尾](workspace_delivery/evidence/full_flow/ending.png)。本次对 18 个原生帧记录原始 SHA-256，其中 5 个代表帧另存无损 gzip TGA 和逐像素一致的 PNG，[索引](workspace_delivery/evidence/frames.json)记录了对应关系。

初次独立宿主成功载入模型，但 Dora 在该次截屏时向含中文的绝对输出路径建目录失败，未记为通过。随后仅把取证输出目录映射为 ASCII 盘符 S，并补齐独立开发宿主所需的工具目录和图标，两次成功运行均直接从原中文项目路径加载 Lua 和 GLB。此前失败日志与成功证据分开保留。[第一次截屏错误](workspace_delivery/evidence/first_capture_issue/engine.txt)

本次未在浮风当前打开的 IDE 中人工点击菜单，也未进行实体鼠标手感或人工全章时长复核。功能与战斗边界与原候选一致，交付的是可玩的灰模流程及最小演练。等待浮风试玩。
