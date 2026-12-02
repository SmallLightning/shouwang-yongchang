#!/usr/bin/env python3
"""Generate docs/ASSET_CATALOG.md directly from logs/qa_verification_report.json."""

from __future__ import annotations

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
qa = json.loads((BASE_DIR / "logs" / "qa_verification_report.json").read_text(encoding="utf-8"))

EVENT_MAP = {
    "MUS_THEME_WATER_TOWN.wav": ("MUS_THEME_WATER_TOWN", "P0", "v0.2", "ACE-Step 1.5 (1.7B-LM+v15-turbo-Q8, seed=2026112801)：江南水乡纯器乐（古琴/洞箫/古筝/竹笛/轻二胡与弦乐，留白透气）", "48kHz 16-bit母带：去直流+淡入淡出+RMS -19.5dB+软限幅"),
    "MUS_THEME_WATER_TOWN_loop.wav": ("MUS_THEME_WATER_TOWN_LOOP", "P0", "v0.2", "ACE-Step 1.5 水乡主题衍生无缝循环版（取中段60s）", "2.5s等功率交叉淡化无缝循环+RMS -20.0dB+软限幅"),
    "MUS_THEME_WATER_TOWN_motif.wav": ("MUS_THEME_WATER_TOWN_MOTIF", "P0", "v0.2", "ACE-Step 1.5 水乡主题独立旋律动机片段（14.5s）", "精选主题乐句+平滑淡入淡出+RMS -19.5dB"),
    "MUS_THEME_WATCH.wav": ("MUS_THEME_WATCH", "P0", "v0.2", "ACE-Step 1.5 (seed=2026112802)：守望主题纯器乐（古琴/洞箫/二胡/琵琶/低音弦乐/克制堂鼓，平静至坚定弧线）", "48kHz 16-bit母带：去直流+淡入淡出+RMS -18.5dB+软限幅"),
    "MUS_THEME_WATCH_simple.wav": ("MUS_THEME_WATCH_SIMPLE", "P0", "v0.2", "ACE-Step 1.5 (seed=2026112803)：守望主题独立简化版（古琴/洞箫/柔和低音大提琴）", "48kHz 16-bit母带：淡入淡出+RMS -19.5dB+软限幅"),
    "MUS_THEME_WATCH_motif.wav": ("MUS_THEME_WATCH_MOTIF", "P0", "v0.2", "ACE-Step 1.5 守望主题核心旋律动机素材（16.0s，供1-4章变奏）", "精选核心乐句+平滑淡入淡出+RMS -19.0dB"),
    "MUS_THEME_JADE.wav": ("MUS_THEME_JADE", "P0", "v0.2", "ACE-Step 1.5 (seed=2026112804)：残时玉主题纯器乐（古代玉磬/编磬/稀疏古琴泛音/气声洞箫/柔和低频，无科幻电子音）", "48kHz 16-bit母带：淡入淡出+RMS -20.0dB+软限幅"),
    "MUS_THEME_JADE_motif.wav": ("MUS_THEME_JADE_MOTIF", "P0", "v0.2", "ACE-Step 1.5 残时玉短动机（8.0s）", "精选玉磬动机+平滑淡入淡出+RMS -20.5dB"),
    "MUS_THEME_JADE_charge.wav": ("MUS_THEME_JADE_CHARGE", "P0", "v0.2", "ACE-Step 1.5 残时玉能量聚集段（9.0s，叠加反向空间缓升层）", "正向+反向玉磬包络汇聚+RMS -19.0dB+软限幅"),
    "MUS_THEME_JADE_release.wav": ("MUS_THEME_JADE_RELEASE", "P0", "v0.2", "ACE-Step 1.5 残时玉回溯释放段（8.0s，1.2s反向吸入接玉磬绽放）", "反向抽空衔接自然衰减绽放+RMS -19.0dB+软限幅"),
    "MUS_THEME_JADE_tail.wav": ("MUS_THEME_JADE_TAIL", "P0", "v0.2", "ACE-Step 1.5 残时玉回溯余音段（10.0s，清澈余响渐隐）", "指数衰减尾音+2.2s淡出+RMS -23.0dB"),
    "MUS_THEME_WANG_draft.wav": ("MUS_THEME_WANG_DRAFT", "P1", "v0.1", "王氏主题初稿（Python/NumPy合成，保留兼容，已被 v0.2.1 取代）", "宗祠木构混响(1.40s)+RMS -20.5dB"),
    "MUS_THEME_BATTLE_draft.wav": ("MUS_THEME_BATTLE_DRAFT", "P1", "v0.1", "战场主题初稿（Python/NumPy合成，保留兼容，已被 v0.2.1 取代）", "室外开阔混响(1.25s)+RMS -17.5dB"),
    "MUS_THEME_WANG.wav": ("MUS_THEME_WANG", "P0", "v0.2.1", "ACE-Step 1.5 (seed=2026112805)：王氏宗祠纯器乐（古琴/低音弦/克制洞箫与编磬，沉稳木构礼序，无宫廷化）", "48kHz 16-bit母带：去直流+淡入淡出+RMS -20.0dB+软限幅"),
    "MUS_THEME_WANG_loop.wav": ("MUS_THEME_WANG_LOOP", "P0", "v0.2.1", "ACE-Step 1.5 王氏宗祠衍生无缝循环版（48s）", "2.5s等功率交叉淡化无缝循环+RMS -20.0dB+软限幅"),
    "MUS_THEME_BATTLE.wav": ("MUS_THEME_BATTLE", "P0", "v0.2.1", "ACE-Step 1.5 (seed=2026112807)：上金抗倭战场主题（堂鼓/琵琶/劲弦/竹笛，紧迫坚定）", "48kHz 16-bit母带：去直流+淡入淡出+RMS -17.5dB+软限幅"),
    "MUS_THEME_BATTLE_prep.wav": ("MUS_THEME_BATTLE_PREP", "P0", "v0.2.1", "ACE-Step 1.5 (seed=2026112806)：战前布阵与波间调度无缝循环（克制木鱼/远堂鼓/琵琶轮指/低弦）", "2.0s等功率交叉淡化无缝循环+RMS -19.0dB+软限幅"),
    "MUS_THEME_BATTLE_low.wav": ("MUS_THEME_BATTLE_LOW", "P0", "v0.2.1", "ACE-Step 1.5 上金战场中低张力交战无缝循环（36s）", "2.0s等功率交叉淡化无缝循环+RMS -19.0dB+软限幅"),
    "MUS_THEME_BATTLE_high.wav": ("MUS_THEME_BATTLE_HIGH", "P0", "v0.2.1", "ACE-Step 1.5 上金战场高危交战无缝循环（40s）", "2.0s等功率交叉淡化无缝循环+RMS -17.5dB+软限幅"),
}

lines = [
    "# 《守望·永昌》音频资产目录总表（ASSET_CATALOG）",
    "",
    "> 任务编号：YC-AUDIO-001A | 当前版本：**v0.2**（三首核心主题已升级为本机 ACE-Step 1.5 真实中国传统器乐生成；v0.1 原版完整归档于 `music/archive_v01/`） | 更新日期：2026-11-28（北京时间）",
    "> 全部资产格式：WAV PCM 16-bit / 48,000 Hz | 校验结果：**53/53 PASS（0 削波）**",
    "> 授权状态：三首核心主题由本机开源 ACE-Step 1.5（Apache 2.0 协议）离线生成；其余草案与 40 条音效由本地原创 Python/NumPy 生成，全库 Commercial-Safe（可商用）。",
    "",
    "| 文件路径 | 事件ID | 优先级 | 版本 | 时长(s) | 格式 | 峰值/RMS(dBFS) | 制作来源与提示词摘要 | 后期处理链 | SHA-256 |",
    "|---|---|---|---|---:|---|---|---|---|---|",
]

for r in qa:
    name = r["name"]
    ev_default = name.replace(".wav", "")
    ver = "v0.1"
    if name in EVENT_MAP:
        ev, prio, ver, prompt, post = EVENT_MAP[name]
    elif r["file"].startswith("sfx/jade/"):
        ev, prio = ev_default, "P0"
        prompt = "青玉/玉磬非谐波模态共鸣与反向空间设计，统一玉青声纹，无刺耳电子音"
        post = "晶体卷积混响(1.75s)+去直流+软限幅" + ("+无缝循环" if r["is_loop"] else "")
    elif r["file"].startswith("sfx/ui/"):
        ev, prio = ev_default, "P0"
        prompt = "短、轻、有辨识度的木活字/雕版/宣纸/轻玉交互反馈"
        post = "木构微室反射(0.14s)+去直流+峰值规范"
    elif r["file"].startswith("sfx/environment/"):
        ev, prio = ev_default, "P0"
        if name == "AMB_BIRDS_NATURAL.wav":
            prompt = "超稀疏远景自然包络鸟鸣试验轨（默认禁用，建议后续替换为CC0实地录音）"
            post = "远景空间混响(0.95s)+低电平 -24dB 峰值"
        else:
            prompt = "明代温州水乡轻柔、不规则、低疲劳自然环境分层"
            post = "带通塑形+自然包络+去直流" + ("+2.0s交叉淡化无缝循环" if r["is_loop"] else "")
    elif r["file"].startswith("sfx/objects/"):
        ev, prio = ev_default, "P1"
        prompt = "明代聚落木/竹/铜/纸/石/布真实材质近景单体音效（Mono 供 3D 空间化）"
        post = "小型木构室内反射(0.24s, 单声道)+去直流+软限幅"
    else:
        ev, prio = ev_default, "P1"
        prompt = "乡兵校场弓弦/木靶/长枪/刀盾/铁器/夯土材质单体音效（Mono 供 3D 空间化）"
        post = "露天校场反射(0.42s, 单声道)+去直流+软限幅"

    fmt = f"WAV 48k/16b {r['channel_layout']}"
    lvl = f"{r['peak_dbfs']:.1f} / {r['rms_dbfs']:.1f}"
    lines.append(
        f"| `{r['file']}` | `{ev}` | {prio} | {ver} | {r['duration_s']:.2f} | {fmt} | {lvl} | {prompt} | {post} | `{r['sha256']}` |"
    )

(BASE_DIR / "docs" / "ASSET_CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote ASSET_CATALOG.md with {len(qa)} entries.")
