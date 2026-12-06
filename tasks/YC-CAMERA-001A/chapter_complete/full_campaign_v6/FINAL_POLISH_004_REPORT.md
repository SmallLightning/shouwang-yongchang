# YC-FINAL-POLISH-004 · 剑守东瓯 V6 终版精修

测试分支基线为 e69f5f5dff7c3ec718b2d813afd03d271ebd3e14。运行验证使用 Windows Dora SSR 1.10.2.10。

## 军务与编队

- 校场入口和探索快捷栏都通向「军务 · 编队」。新增独立探索指引。练兵每次消耗 1 行动力和 1 粮草，增加对应兵种 3 人。所选营有位置时优先补进编制，其余进入兵力池。
- 第一次部署期间可打开面板。现有调令和驻防位置在改编时保留，新兵名单立即用于当前战斗。开战后锁定本场编制，玉佩重来时仍能恢复已编辑的营。新增空营配兵后登场，可通过翻页、点击和 5、6 键选择。
- 营名编辑复用主角命名的中文 IME，显示输入正文、在编文字与光标，保存时校验 1–8 字。原生用例通过 Dora 的 TextInput 事件注入八字营名，并核对战场显示与存档。Windows 输入法候选窗待人工复核。[军务面板](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/battalion-editor.jpg) · [第 5、6 营](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/battle-six-camps.jpg)

## 士兵外观与性能

- 六种新版士兵均从实际出场网格烘焙单图元静态 GLB。中距沿用原网格、颜色贴图及贴地位置。贴近镜头的动画预算维持 28 个普通个体，首领保留独立预算。高位总览从同一批模型提取配色与简化网格，每批最多 8 人，五种总览兵种为每人 292–591 个三角面。
- FHD 同机位测量第四章第三波，两轮均峰值 201 人。近景与高位分别采样 15 秒。帧率是平均帧时的倒数，分位数取实际帧时排序后的样本。

| 机位 | 基线 FPS | 测试版 FPS | P95 帧时 | P99 帧时 | 绘制调用中位数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 近景 | 59.66 | 59.74 | 16.70 → 16.69 ms | 18.19 → 17.39 ms | 165 → 164 |
| 高位总览 | 30.85 | 31.19 | 41.47 → 41.02 ms | 45.17 → 45.52 ms | 317 → 322 |

高位总览在同等压力下约 31 FPS。另一次完整波次压力测试涵盖号角、火箭、火油和头目破架事件，完成两机位交战并结算。该长测使用第一版远景简化精度，表中数值取自最终模型的独立对照。[战场实机对照](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/soldiers-baseline-vs-candidate.jpg) · [帧时汇总](review/final-polish-004/performance.csv)

## 宗祠追记

旧版在第 19 节把王叔杲移到王沛的站位，两人的可见模型同时出现在 X 111.612、Z 37.596。新版从追记节点开始隐藏已殉国的王沛和王德，保留专用回忆演出。后续宗祠镜头中王叔杲和王叔果的站位实测相距 2.02H。[同对白对照](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/ancestral-baseline-vs-candidate.jpg) · [会面镜头](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/ancestral-oath.jpg)

## 首次分辨率适配

启动脚本读取当前显示器的桌面及工作区，列出 16:9 窗口档位和桌面全屏。首次显示时可预览、立即恢复或在 15 秒内确认。确认后将显示模式写入 ui-settings.txt，后续启动读取。Dora 编辑器直接打开仓库时会显示桌面原生全屏选项，Windows 启动脚本则额外提供具体桌面尺寸。为防止分辨率改变后 Dora 重建 ImGui 字体纹理时崩溃，原生字体图集固定，画面上的题字与面板仍按视口比例绘制。测试入口跳过首次提示。[首次设置实拍](https://github.com/SmallLightning/shouwang-yongchang/blob/86e4b0950ccbf3c292a511cfcc5dc6c726808e77/tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/review/final-polish-004/display-first.jpg)

## 复验

- 原生专项验证覆盖修改模块语法、显示预览回退与设置重读、首波军务、营名文本事件、第 5、6 营、调令与回溯，以及宗祠和六种 GLB。八个独立启动入口实机进入输入循环并退出。[原生检查](review/final-polish-004/native-checks.txt)
- 启动完整战役时，在本目录执行下列命令。

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode campaign`

- 专项测试入口为 `-Mode finalPolish004`，终战采样入口为 `-Mode v6Probe` 或 `-Mode v6Wide`。Windows 上若原生截图目录包含非 ASCII 字符，可在当前 PowerShell 进程中把 LOCALAPPDATA 指向独立的 ASCII 测试目录。
