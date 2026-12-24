#!/usr/bin/env python3
"""从音频文件提取封面图（APIC），默认保存为 bg.jpg"""

import sys
from pathlib import Path

try:
    from mutagen.id3 import ID3
except ImportError:
    print("错误：未安装 mutagen。请运行: pip install mutagen")
    sys.exit(1)


def extract(audio_path: str, output_path: str = "bg.jpg") -> dict | str:
    """提取 ID3 APIC 封面并保存。

    Args:
        audio_path: 音频文件路径（支持 mp3 等带 ID3 的格式）
        output_path: 输出图片路径，默认 bg.jpg

    Returns:
        成功时返回 {"mime": ..., "desc": ..., "path": ...}
        失败时返回错误字符串
    """
    path = Path(audio_path)
    if not path.exists():
        return f"文件不存在: {audio_path}"

    try:
        tags = ID3(str(path))
    except Exception as e:
        return f"无法读取 ID3 标签: {e}"

    apics = tags.getall("APIC")
    if not apics:
        return "没有封面"

    # 优先取 type=3（封面），否则取第一张
    pict = next((p for p in apics if p.type == 3), apics[0])

    out = Path(output_path)
    out.write_bytes(pict.data)

    return {
        "mime": pict.mime,
        "desc": pict.desc or "",
        "path": str(out.resolve()),
        "size": len(pict.data),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python bg_extract.py <音频文件> [输出路径]")
        print("示例: python bg_extract.py song.mp3 bg.jpg")
        sys.exit(1)

    audio = sys.argv[1]
    output = sys.argv[2] if len(sys.argv) > 2 else "bg.jpg"

    result = extract(audio, output)
    if isinstance(result, dict):
        print(f"封面已提取: {result['path']}")
        print(f"  MIME: {result['mime']}")
        print(f"  描述: {result['desc']}")
        print(f"  大小: {result['size']} bytes")
    else:
        print(result)
        sys.exit(1)
