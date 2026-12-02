# YC-BATTLE-001A · 复验

一次只运行一个 Dora 主机。PowerShell 切至本任务目录，运行以下入口。每次重跑生成新的 evidence/<模式>-<标识> 文件夹。

| 入口 | 验证操作与判据 |
|---|---|
| ./run.ps1 battle | 从第 3 天真实王沛交谈直接进入乡防。点弓、枪、刀盾、预备，选防区、调动、开波、援护和结算。F10 关闭，重开该入口重新演练。使用独立练习存档。 |
| ./run.ps1 battleTest | Dora 自动选择四队三区、从实际投影标签点选、阻断地图上层焦点、验证两令耗尽与重复开波、援护效果与冷却、三波与间歇、低中高空镜头、结算后再次退出无副作用。取消离开观察，再确认回标题并读回已保存状态。 |
| python battle/verify_controls.py | 使用临时本地端口启动原型和独立 Dora，Edge 实点原型部队/防区卡，调动、开三波、援护、返回剧情。结果 JSON 取自 Dora 回传；web-*.png 是界面截图。 |
| ./run.ps1 campaignTest | 通过原 14 个主线节点。第 1 天校场、第 2 天夜防、第 3 天三波共五波。须抵达结尾，兵力和损耗来自各场实际 tick。 |
| ./run.ps1 continueTest | 从上一步的专项存档跨进程读取第 15 步结尾。 |
| ./run.ps1 entryTest | 加载工作空间章节入口，渲染 45 帧后完成退出。 |
| python battle/archive.py evidence/<成功的battleTest运行编号> | 校验 1280×720 原生 TGA，生成等尺寸 PNG、连续取样的视频和逐件 SHA-256 清单；另算 150 个连续帧间隔的统计。 |

**手动试玩。** 先在总览选择紫旗预备队，指定主陆路并按 G。可立即看到行军路线和 ETA。Enter 开第一波，预备队沿路线移动；进间歇后它会停下，开下一波继续走。J 援护所选防区，Tab 可贴近队形。WASD 平移、右拖旋转及俯仰、滚轮缩放、R 归位。三波结束后核对各区结果，F 回到第 3 天向王叔杲回报。若想从码头开始，启动参数使用 chapter，其玩家检查点与专项练习分开。

**计时口径。** 连续流程视频来自原生帧缓冲的分时采样，按模拟时钟封装。性能测试单独取样，既不按视频输出帧率折算，也不把自动测试当人工操作体验。
**连续录制。** `python battle/verify_controls.py --film` 在同一场三波演练中实点原型，每次 Dora 主循环更新战场后都向当前 evidence 目录保存原生 TGA 和真实时间戳。随后运行 `python battle/encode_live.py evidence/<battleFilm运行编号>`，按 wall.csv 生成 MP4，完整解码检查并生成逐帧 SHA-256。全程只录游戏帧缓冲。

<!-- YC-CHAPTER-001 begin -->
## 章节整合回归

[web-checks.json](chapter_complete/evidence/battleFilm-6c74cc84/web-checks.json) · [chapter.log](chapter_complete/evidence/battleTest-b5756806/chapter.log) · [chapter.log](chapter_complete/evidence/branchTest-258035c3/chapter.log)。战场录像见 chapter_complete/delivery/three-waves-silent.mp4。
<!-- YC-CHAPTER-001 end -->

<!-- R1_RESULT -->
## R1 本机结果

[battleTest](chapter_complete/evidence/battleTest-99c54cff/chapter.log) 完成预备队行军、两令、援护、三波、离场与结算单次；[battleFilm](chapter_complete/evidence/battleFilm-280dd03a/web-checks.json) 验证原型点击。均保留波间暂停与在途排除。验收另看低中高机位原图、交战录像及 [第三波采样](chapter_complete/delivery_r1/performance.csv)。
<!-- /R1_RESULT -->
