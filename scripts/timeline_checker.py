#!/usr/bin/env python3
"""
maimai maidata 逗号时间槽检查器

只统计 maidata 谱面正文中的逗号时间槽，不计算 Slide / Hold / ALPHA
特效的持续时间。音符内容和标签均不影响时间推进。

安装：
    python -m pip install mutagen

用法：
    python timeline_checker.py track.mp3 maidata.txt
    python timeline_checker.py track.mp3 maidata.txt --tolerance 5
    python timeline_checker.py track.mp3 maidata.txt --slot 5
    python timeline_checker.py track.mp3 maidata.txt --json

计时规则：
    每个逗号推进一个时间槽；
    (BPM) 设置当前 BPM，默认 120；
    {N} 设置每拍细分槽数，默认 4；
    每槽时长 = 60 / BPM / N；
    最终谱面时间 = &first + 所有逗号槽的时长。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class CheckResult:
    audio_duration: float
    chart_duration: float
    first: float
    difference: float
    difference_percent: float
    tolerance: float
    status: str
    comma_slots: int
    bpm_changes: int
    grid_changes: int
    warnings: list[str]


def get_audio_duration(audio_path: Path) -> float:
    try:
        from mutagen import File as MutagenFile
    except ImportError as exc:
        raise RuntimeError(
            "未安装 mutagen，请运行：python -m pip install mutagen"
        ) from exc

    audio = MutagenFile(str(audio_path))
    if audio is None or audio.info is None:
        raise RuntimeError(f"无法识别音频文件：{audio_path}")
    length = getattr(audio.info, "length", None)
    if length is None or length <= 0:
        raise RuntimeError(f"无法读取有效音频时长：{audio_path}")
    return float(length)

def remove_line_comments(text: str) -> str:
    """移除 ALPHA 谱面的单行注释（|| 到当前行末尾）。"""
    lines = text.splitlines()
    result = []

    for line in lines:
        line = line.split("||", 1)[0]
        result.append(line)

    return "\n".join(result)

def remove_parallel_streams(text: str) -> str:
    """移除 ALPHA 并行音符流，不影响主时间轴。"""
    result = []

    for line in text.splitlines(keepends=True):
        marker = line.find("@{")

        if marker != -1:
            # 保留并行流标记之前的主谱内容
            line = line[:marker]

        result.append(line)

    return "".join(result)

def parse_maidata(
    text: str, slot: int | None = None
) -> tuple[float, float, int, int, int, list[str]]:
    """返回 first、谱面槽位时长、逗号槽数、BPM变化数、分槽变化数、警告。

    slot 指定要检查的 `&inote_N=` 难度；缺省时取文件中第一个声明的谱面。
    """
    warnings: list[str] = []
    lines = text.replace("\ufeff", "").splitlines()

    first = 0.0
    slot_lines: dict[int, list[str]] = {}
    slot_order: list[int] = []
    current_slot: int | None = None
    found_inote = False

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        if line.startswith("&"):
            first_match = re.match(r"&first\s*=\s*(-?\d+(?:\.\d+)?)", line, re.I)
            if first_match:
                first = float(first_match.group(1))

            inote_match = re.match(r"&inote_(\d+)\s*=(.*)$", line, re.I)
            if inote_match:
                current_slot = int(inote_match.group(1))
                found_inote = True
                if current_slot not in slot_lines:
                    slot_lines[current_slot] = []
                    slot_order.append(current_slot)
                inline = inote_match.group(2).strip()
                if inline:
                    slot_lines[current_slot].append(inline)
            else:
                current_slot = None
            continue

        if line.startswith("//") or line.startswith("#"):
            continue
        if current_slot is not None:
            slot_lines[current_slot].append(line)

    if not found_inote:
        raise ValueError("未找到 &inote_数字= 谱面入口。")

    if slot is None:
        selected_slot = slot_order[0]
    elif slot in slot_lines:
        selected_slot = slot
    else:
        available = ", ".join(str(n) for n in slot_order)
        raise ValueError(
            f"未找到 &inote_{slot}= 谱面入口；可用难度：{available or '无'}"
        )

    if len(slot_order) > 1:
        warnings.append(
            "检测到多个难度谱面（"
            + ", ".join(str(n) for n in slot_order)
            + f"），当前检查难度为 {selected_slot}；可用 --slot 指定。"
        )

    body = "\n".join(slot_lines[selected_slot])

    # 去除注释及尖括号标签。标签内部可能有逗号，不能算作时间槽。
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"@\*.*?\*@", "", body, flags=re.S)
    body = re.sub(r"\|\*.*?\*\|", "", body, flags=re.S)
    body = re.sub(r"(?m)//.*$", "", body)
    body = re.sub(r"<[A-Za-z][^>]*>", "", body, flags=re.S)
    body = remove_line_comments(body)
    body = remove_parallel_streams(body)
    body = body.replace("\r", "").replace("\n", "")

    # 以逗号切分。连续逗号也分别代表空时间槽。
    slots = body.split(",")[:-1]  # 移除最后一个空字符串
    elapsed = 0.0
    bpm = 120.0
    subdivision = 4
    bpm_changes = 0
    grid_changes = 0

    bpm_pattern = re.compile(r"\(\s*(\d+(?:\.\d+)?)\s*\)")
    grid_pattern = re.compile(r"\{\s*(\d+)\s*\}")

    for cell in slots:
        # BPM / 分槽声明在所在槽开始处生效。
        for match in bpm_pattern.finditer(cell):
            value = float(match.group(1))
            if value <= 0:
                warnings.append(f"忽略无效 BPM：{match.group(0)}")
                continue
            bpm = value
            bpm_changes += 1

        for match in grid_pattern.finditer(cell):
            value = int(match.group(1))
            if value <= 0:
                warnings.append(f"忽略无效分槽声明：{match.group(0)}")
                continue
            subdivision = value
            grid_changes += 1

        elapsed += 240.0 / bpm / subdivision

    comma_slots = max(len(slots) - 1, 0)
    return first, elapsed, comma_slots, bpm_changes, grid_changes, warnings


def check(audio_path: str | Path, maidata_path: str | Path,
          tolerance: float = 10.0, slot: int | None = None) -> CheckResult:
    audio_path = Path(audio_path).expanduser()
    maidata_path = Path(maidata_path).expanduser()

    if not audio_path.is_file():
        raise FileNotFoundError(f"音频文件不存在：{audio_path}")
    if not maidata_path.is_file():
        raise FileNotFoundError(f"maidata 文件不存在：{maidata_path}")
    if tolerance < 0:
        raise ValueError("容差不能小于 0。")

    audio_duration = get_audio_duration(audio_path)
    text = maidata_path.read_text(encoding="utf-8-sig")
    first, slot_duration, comma_slots, bpm_changes, grid_changes, warnings = (
        parse_maidata(text, slot=slot)
    )

    chart_duration = first + slot_duration
    difference = chart_duration - audio_duration
    difference_percent = difference / audio_duration * 100.0

    # PASS 表示差值在用户设置的容差内。
    status = "PASS" if abs(difference) <= tolerance else "WARNING"

    warnings.append(
        "本工具严格按逗号槽计时，不计算 Slide / Hold / ALPHA 特效持续时间；"
        "谱面结束点按最后一个逗号槽之后的位置估算。"
    )

    return CheckResult(
        audio_duration=audio_duration,
        chart_duration=chart_duration,
        first=first,
        difference=difference,
        difference_percent=difference_percent,
        tolerance=tolerance,
        status=status,
        comma_slots=comma_slots,
        bpm_changes=bpm_changes,
        grid_changes=grid_changes,
        warnings=warnings,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="比较音频时长与 maidata 逗号时间槽长度。"
    )
    parser.add_argument("audio", help="音频文件路径，例如 track.mp3")
    parser.add_argument("maidata", help="maidata.txt 文件路径")
    parser.add_argument(
        "--tolerance", "-t", type=float, default=10.0,
        help="允许误差秒数，默认 ±10 秒"
    )
    parser.add_argument(
        "--slot", type=int, default=None,
        help="指定检查的难度编号（对应 &inote_N=），缺省取文件中第一个谱面"
    )
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    try:
        result = check(args.audio, args.maidata, args.tolerance, slot=args.slot)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    else:
        print("=" * 48)
        print("       maimai Timeline Checker")
        print("=" * 48)
        print(f"音频时长       : {result.audio_duration:.3f} s")
        print(f"谱面时间       : {result.chart_duration:.3f} s")
        print(f"&first          : {result.first:.3f} s")
        print(f"时间差         : {result.difference:+.3f} s")
        print(f"相对误差       : {result.difference_percent:+.2f}%")
        print(f"允许误差       : ±{result.tolerance:.3f} s")
        print(f"逗号时间槽     : {result.comma_slots}")
        print(f"BPM 声明数     : {result.bpm_changes}")
        print(f"分槽声明数     : {result.grid_changes}")
        print(f"检查状态       : {result.status}")
        if result.warnings:
            print("\n说明：")
            for item in result.warnings:
                print(f"  - {item}")
        print("=" * 48)

    return 0 if result.status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
