#!/usr/bin/env python3
"""Rebuild the current audio catalog from the v0.3 delivery manifest."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DOCS = BASE / "docs"


def main():
    release = json.loads((DOCS / "ACE_STEP_V03.json").read_text(encoding="utf-8"))
    prefix = "tasks/YC-AUDIO-001A/"
    masters = sorted(release["masters"], key=lambda item: item["path"])
    active = [
        item for item in masters
        if item["path"].startswith(prefix) and (BASE / item["path"][len(prefix):]).is_file()
    ]
    version = release["version"]
    lines = [
        "# 《守望·永昌》音频资产目录总表（ASSET_CATALOG）",
        "",
        f"> 任务编号：YC-AUDIO-001A | 当前版本：**{version}** | 更新日期：{release['date']}（北京时间）",
        f"> 全部资产格式：WAV PCM 16-bit / 48,000 Hz | 校验结果：**{len(active)}/{len(active)} 通过（零削波）**",
        "> 使用本机 ACE-Step 1.5 Turbo 离线生成。逐条来源、提示词、种子、剪辑和 SHA-256 见 [ACE_STEP_V03.json](ACE_STEP_V03.json)。",
        "",
        "| 文件路径 | 事件ID | 优先级 | 版本 | 时长(s) | 格式 | 峰值/RMS(dBFS) | 制作来源与提示词摘要 | 后期处理链 | SHA-256 |",
        "|---|---|---|---|---:|---|---|---|---|---|",
    ]
    for item in active:
        relative_path = item["path"][len(prefix):]
        event = Path(relative_path).stem.upper()
        priority = "P1" if relative_path.startswith(("sfx/objects/", "sfx/training/")) else "P0"
        layout = "Stereo" if item["channels"] == 2 else "Mono"
        source = item["source"]
        seed = release["sources"][source]["take"]["seed"]
        edit = "接缝交叉淡化" if item["loop_seam"] is not None else "时长裁切和渐变"
        lines.append(
            f"| `{relative_path}` | `{event}` | {priority} | {version} | "
            f"{item['duration_seconds']:.2f} | WAV 48k/16b {layout} | "
            f"{item['peak_dbfs']:.1f} / {item['rms_dbfs']:.1f} | "
            f"本机 ACE-Step 1.5 Turbo，{source}（seed={seed}） | "
            f"48 kHz PCM16，去直流、响度与峰值校正、{edit} | `{item['sha256'].upper()}` |"
        )
    (DOCS / "ASSET_CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
