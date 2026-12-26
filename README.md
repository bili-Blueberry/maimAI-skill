# maimai-skill
[![State-of-the-art Shitcode](https://img.shields.io/static/v1?label=State-of-the-art&message=Shitcode&color=7B5804)](https://github.com/trekhleb/state-of-the-art-shitcode)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)
![Version](https://img.shields.io/badge/Version-1.1.0-blue)

让 AI 看懂、创建和修改舞萌（maimai）谱面的 Agent Skill。

---

## 功能
- 生成谱面 / 修改無理 / 解析谱面

## 固定文件名
`track.mp3` · `bg.jpg` · `maidata.txt`

## 交付约定
- 迭代 → 只交 `maidata.txt`
- 最终 → `曲名.zip`

## 依赖
```bash
pip install mutagen
pip install librosa soundfile numpy
```
## 如何使用

### 生成谱面

1. 上传该 Skill，或者在对话框内输入 `https://github.com/bili-Blueberry/maimAI-skill.git`
2. 上传一个 `*.mp3` 文件，然后要求 AI 生成一个舞萌谱面
3. 稍后，AI 会询问你创作哪种类型：「标准」、「DX」还是「ALPHA」，按自己的需求回答
4. 如果要写宴谱，需要告知 AI 文字属性，目前支持：
    - [x] 宴
    - [x] 協（非BUDDY）
    - [x] 耐
    - [x] 音
    - [x] 蛸
    - [x] 覚
    - [x] 狂
    - [x] 逆
    - [x] 光
    - [x] 星
    - [ ] 撫
    - [x] 甘
    - [ ] 邪
    - [ ] 嘘
    - [ ] 片
    - [ ] 協（BUDDY）
    - [ ] 奏（BUDDY）
    - [x] 藍
    - [x] 餡
    - [x] 右
    - [ ] 疑
