"""Assemble the review report from the checked native runs."""
import csv,json
from pathlib import Path
from release import R,last,rows
perf=rows(R/'performance.csv')
pixels=rows(R/'pixel_diff.csv')
alignment=rows(R/'paper_alignment.csv')
siege=rows(R/'siege_capture.csv')
film=json.loads((R/'review/v4-master-showcase.json').read_text())
b=last('v4Perf')
memory=rows(b/'memory.csv')
peak=max(int(r['working_bytes']) for r in memory)/2**20
events=[l for l in (b/'benchmark.log').read_text(encoding='utf8').splitlines() if l.startswith(('native effects','native particles'))]
results=[l for l in (last('v4FHD')/'test.log').read_text(encoding='utf8').splitlines() if l.startswith('gameplay ')]
lines=[
'# 《守望·永昌》全游戏 V4 实机交付',
'',
'六套粒子已接入第四式、极限闪避与回溯、全军号令、火油与火箭、头目破架和珍品出锅。Windows PowerShell 试玩命令见 README.md。V4 按需从原项目读取 V3 及其只读依赖，使用独立存档。',
'',
'## 原生画面与交互',
'',
'固定机位的中央取样区中，每套特效相对播放前和全部结束后均产生可测变化。结束后的整帧像素与起始帧逐值一致。', '',
'| 效果 | FHD 变化像素 | QHD 变化像素 |',
'| --- | ---: | ---: |']
for row in pixels[:6]:
    q=next(r for r in pixels if r['resolution']=='QHD' and r['effect']==row['effect'])
    lines.append(f"| {row['effect']} | {row['changed_pixels']} | {q['changed_pixels']} |")
lines+=['','实战与家园另外使用正常动作、伤害、架势和烹饪判断驱动事件。FHD 场景日志中的播放计数如下。','',
       '```text',*results,'```','',
       '宣纸手札按钮使用共享水平中心。下表为原帧字形墨迹中心相对按钮几何中心的偏移，保留字体自身的边距差。','',
       '| 画幅 | 按钮中心 x | 字形中心 x | 差值 px |','| --- | ---: | ---: | ---: |']
for r in alignment:lines.append(f"| {r['buffer']} | {r['button_center']} | {r['text_ink_center']} | {r['ink_offset_px']} |")
lines+=['','战意条以玉青显示充能，100% 时变为朱砂底色，金边透明度随时间缓慢变化。满格与真实油罐释放使用同一帧取证。','']
for r in siege:lines.append(f"- {r['resolution']} 在 {r['capture']} 采到 {r['flame_color_pixels']} 个火焰纹理主色像素。")
lines+=['','## 第四章守城第三波性能','','| FHD 机位 | 帧数 | 平均 FPS | P95 ms | P99 ms | 最慢 ms | 3D draw calls 峰值 |','| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for r in perf:lines.append('| '+' | '.join(r[k] for k in ['camera','frames','fps','p95_ms','p99_ms','max_ms','peak_draw_calls'])+' |')
lines+=['',f'Dora { (b/"engine-version.txt").read_text().strip() }，Windows 本机，1920×1080。两个机位分别从第三波开始到结束逐帧计时，进程工作集最高 {peak:.1f} MiB。draw calls 取自 View3D 场景统计，进程峰值包含场景、纹理和音频。',
        '压力用例固定满战意，并在末波把头目与存活友军摆入可交锋距离，使用正常命令、箭矢命中、主角攻击和架势规则产生特效。低、高机位分别统计。各效果可在同一波先后发生。','',
        '```text',*events,'```','','## 回归与交付范围','',
        '- journey 从序章连续推进 32 个节点、18 波战斗至尾声与家园。reload 在新进程读取四个章节边界、结尾和家园。自动验收会跳过过场、加速部分未录制的流程。',
        '- entrySmoke 逐个启动八个公开入口。家园验证覆盖摆放、转向、移动、回收、撤销、读档与珍品结账。节点正常结束和主动停止两条路径均有检验。',
        '- 59 份音频、15 枚图标及 '+(R/'baseline-check.txt').read_text().strip().replace('PASS ','').replace(' protected files',' 份章节基线文件')+'通过 SHA-256 核对。完整 V4 文件摘要见 FILES_SHA256.csv。',
        f'- 展示片长 {film["duration_s"]:.2f} 秒，{film["size"][0]}×{film["size"][1]}，来自 {film["native_samples"]} 个原生采样帧。画面按实际时间戳保持原速，以 24 fps 容器保存；音轨为同一 Dora PID 的 WASAPI 立体声回环，以 AAC 封装。画面/音轨校时残差 P95 为 {1000*film["readback_residual_p95_s"]:.1f} ms。',
        '- 六格图为原生截图裁切排版。游戏内的粒子由 Effekseer 实时生成，256×256 透明表面承担与 3D 场景的深度合成。放大至极近距离可见纹理分辨率限制。此次验收包含自动化摆位和原帧审图，玩家手感与主观听感留待复核。',
        '', '## 关键入口','',
        'EffekManager.lua 管理池和清理，CombatPeople.lua、DefenseTools.lua、HomeStudio.lua 对接实际事件。V3Panels.lua 与 voxel_ui_layer.lua 对接手札及战意条。V4Review.lua、V3Cases.lua、SiegeBenchmark.lua 对应画面、流程与性能验收。构建方法和兼容性试验见 EFFEKSEER_VFX_REPORT.md。']
(R/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
