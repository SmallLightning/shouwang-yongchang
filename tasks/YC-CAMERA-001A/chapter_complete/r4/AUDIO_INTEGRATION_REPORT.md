# 音频接入 · YC-AUDIO-001A v0.2.1

`inventory.py audio` 按音频组目录的 `logs/SHA256SUMS.txt` 逐文件校验 SHA-256，并读取 WAV 头。59/59 项均为 48 kHz、16-bit PCM。映射按音频组的 ASSET_CATALOG 生成，R4 只读源 WAV。原目录内的两条历史 draft 计入文件校验，运行映射排除这两条，57 个当前绑定中鸟鸣另有播放前禁用条件。运行绑定中 `v0.1_draft_replaceable` 为 0。

| 实际场景/驱动 | 资源 | 切换条件 |
| --- | --- | --- |
| 宗祠演出、宗祠探索 | MUS_THEME_WANG、MUS_THEME_WANG_LOOP | 分别由分镜与室内区域触发 |
| 序章战场 | MUS_THEME_BATTLE | 使用战场主主题 |
| 布阵、波间调令 | MUS_THEME_BATTLE_PREP | 当前战斗尚未交战或已进入间歇 |
| 交战 | MUS_THEME_BATTLE_LOW、MUS_THEME_BATTLE_HIGH | 取三防区当前最高压力，超过 6 为 HIGH，降至 6 或以下回 LOW |
| 鸟鸣 | AMB_BIRDS_NATURAL | 调用时直接返回 disabled_by_policy |

新旧主题以 0.85 秒交叠，重复请求同一资源不重启。对白/演出时音乐总线由 0.70 过渡到 0.35，环境床衰减约 6 dB；进入宗祠室内时环境床另从 0.53 降至 0.13。设置的三条增益各自乘入音乐、环境、音效总线。实测将三个滑条的状态分别设为 46%、38%、57%，Dora 实际返回的总线增益约为 0.3220、0.2014、0.3762。单独测试保存并重新加载了这三项。静音主题走实际淡出。

[逐条播放证据](AUDIO_CUE_PLACEMENT.csv) 区分源资源行与章节事件行。59 个资源中，41 个取得成功原生播放记录，15 个仅保留映射，1 个按规则禁用，2 个历史档排除。上述六首主题均有成功播放记录；探索与战斗录像还记录了实际章节状态所触发的宗祠循环与 PREP/LOW/HIGH。加载与文件校验均未作为听感评分。逐项测试见 [settings.log](evidence/settingsAudit-bf026718/settings.log)。

[单窗口实录](review/single-window-audio.mp4) 的声音来自测试 Dora 进程的 WASAPI loopback，采集立体声 PCM 后编码 AAC。原始声轨、原生帧时钟与播放日志存于录像元数据指定的 evidence 目录。[声画时间对齐及原生采样信息](review/single-window-audio.json)。