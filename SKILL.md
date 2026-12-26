---
name: maimai-skill
description: 让 AI 看懂、创建和修改舞萌（maimai）谱面。根据 mp3 生成 maidata.txt、修改無理、解析谱面。当用户提到生成舞萌谱、写 maidata、改無理、解析谱面、maimai chart 时使用。
---

# Maimai Skill

## Overview

这个 Skill 支持：

- 根据音乐文件（mp3）生成舞萌谱面（maidata.txt）
- 修改谱面中的無理
- 对已有谱面给出全面解析

## File naming (mandatory)

工作目录内三个文件名必须固定，不得使用其他名字：

| 用途 | 固定文件名 |
|------|------------|
| 音频 | `track.mp3` |
| 封面 | `bg.jpg` |
| 谱面 | `maidata.txt` |

生成或交付前务必把音频重命名/复制为 `track.mp3`，封面提取为 `bg.jpg`，谱面写入 `maidata.txt`。

## Prerequisites

在一切开始之前，确保已安装 mutagen 和 numpy：

```bash
pip install mutagen
pip install librosa soundfile numpy
```

## Instructions

### 根据 mp3 生成舞萌谱面

当用户要求根据 `*.mp3` 生成舞萌谱面时：

1. 将音频统一为 `track.mp3`（复制或重命名均可）
2. 在同目录下创建 `maidata.txt`
3. 运行 `scripts/bg_extract.py` 提取封面到 `bg.jpg`：
   ```bash
   python scripts/bg_extract.py track.mp3 bg.jpg
   ```
   即使返回「没有封面」，也继续下一步
4. 询问用户要创作哪种类型：「标准」、「DX」还是「ALPHA」；写不写宴谱
5. 如果用户要求写宴谱，询问用户文字属性，然后参照 `references/utage.md` 并继续；没要求写宴谱也继续
6. 运行 `scripts/bpm.py` 以检测 BPM：
   ```bash
   python scripts/bpm.py track.mp3
   ```
   如果检测结果不准确，询问用户是否手动输入 BPM；如果用户拒绝，则继续使用检测结果
7. 赏析音乐节奏后，开始创建 `maidata.txt`。按用户选择加载参考文件：
   - **标准** → 只读 `references/standard.md`
   - **DX** → 读 `references/standard.md` + `references/dx.md`
   - **ALPHA** → 读 `references/standard.md` + `references/dx.md` + `references/alpha.md`
8. 写谱时严格遵守 `references/muri.md`，交付前自查：
   - 同一时间点最多 2 个 notes（Touch / TouchHold 除外）
   - Hold 时长会占用后续槽位，不要在 Hold 尚未结束时再叠第三个 note
   - Slide 结束后至少空 `[8:1]` 再在终点键放 note，避免撞尾
   - 如果是宴谱，谱面需完全贴合文字属性
   - 运行 `scripts/timeline_checker.py` 检查时间轴，如果谱面时间轴与音频时长差异超过设定容差，立刻重写：
     ```bash
     python timeline_checker.py track.mp3 maidata.txt
     ```
     如果用户指定了阈值，则（示例：5秒）：
     ```bash
     python timeline_checker.py track.mp3 maidata.txt --tolerance 5
     ```
9. 首次整包完成时，将 `track.mp3`、`bg.jpg`、`maidata.txt` 打成 zip 包交付（见下方「交付」）

### 修改谱面無理

当用户要求修改谱面的無理时：

1. 对照 `references/muri.md` 与检查器报错逐条处理
2. 优先拆多押、拉开 Hold/Slide 与后续 note 的间距
3. 修改后只交付更新后的 `maidata.txt`（迭代阶段不重新打包 zip）

### 解析谱面

当用户要求解析谱面时，对 `maidata.txt` 做全面分析，包括难度、音符密度、無理点、节奏结构等。

### 交付

- **迭代修改**（改無理、调密度、修语法等）：只交付 `maidata.txt`
- **最终交付**（用户明确说「交付」或首次完成整包时）：
  1. 确认目录内已有固定文件名：`track.mp3`、`bg.jpg`、`maidata.txt`
  2. 打包为 zip，文件名优先用曲名，例如：
     ```bash
     zip -j "曲名.zip" track.mp3 bg.jpg maidata.txt
     ```
  3. 只交付该 `*.zip`

### 注意

- Notes 一定要采准音，不要出现虚空采音、时值不准或舍音（除非为了低难度）
- Alpha 谱的特效使用要适可而止，并不是多多益善，且应该贴合乐曲的意境
- 最终交付前请一定核对时间轴，禁止出现谱面完成时间与音频播放完成时间对不上的情况（过早或过晚都不行）在用户没有指定的情况下，阈值是±10s
