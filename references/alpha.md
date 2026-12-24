# 1 基本规则

- Alpha 命令写成 `<命令*参数>`，命令名不区分大小写，建议使用补全显示的大写名称。
- 命令放在时间格中但不消耗逗号；它从所在时间点开始影响后续内容。
- 命令必须写在本拍音符之前；写在音符后会报错且不会执行。
- `True` / `False` 控制开关；`NULL` 用于清除支持重置的音符属性。
- 时间参数可写秒数（`0.5`、`2`）或拍长（`8:1`、`16:3`）。拍长使用命令前最近一次 BPM。
- 可分类型设置的键：`tap`、`each`、`hold`、`slide`、`star`、`break`、`mine`、`touch`、`touchhold`；SV/HS 和视觉类命令支持 `blockarea`（`noise` 为兼容别名），视觉类另支持运动星 `slidestar`。全局 SV/HS 默认控制 `blockarea`，不控制 Slide 轨迹。全局 COLOR/SIZE/ALPHA 及 V 版本默认不控制 noise，需显式 `blockarea=`。
- 语法错误会显示诊断但不阻止播放。无法读取的音符不进入预览，后续槽位仍按原时间轴播放；不能配对的括号可能导致解析器无法确定后续槽位边界。
- 输入 `<` 可打开分类补全；在同一参数内重复按 Tab 切换候选值：`True` / `False` / `Instant`，或 `8:1` / `16:1` / `2:1` 等；使用逗号进入下一参数。

灰色斜体的参数表示可以省略，例如灰色斜体的 `,时间` 表示最后的逗号和时间都可以不写。正常显示的方括号属于语法本身，例如 `h[时长]` 就要照着写。

### 示例

```
(120){4}<SV*1.5>1,2,<TEXT*("副歌开始",2)>3,4,
```

---

# 2 编辑器扩展与注释

## 单行与块注释

`||` 从当前位置忽略到本行末尾；`|*` 与 `*|` 之间全部忽略并保留换行位置。

### 语法

```
|| 注释文字
|* 多行注释 *|
```

### 示例

```
(120){4}1,2,|| 这一行后面的内容不会参与解析
|* 这里可以跨越多行，逗号、音符和 Alpha 命令都会被忽略 *|
```

- 块注释不支持嵌套；如果缺少 `*|`，从 `|*` 到文件末尾都会被忽略。

## 波形拍号

分子和分母必须是正整数。标记从当前时间起改变波形强弱拍网格，不改变 View 的谱面速度或音频。

### 语法

```
@分子/分母
```

### 示例

```
@4/4
@7/8
```

- 标记必须位于时间格开头、尚未出现音符字符的位置，推荐独占一行。

## 可重叠音符流

`@` 后紧跟 `{` 时建立一条独立音符流；它从当前时间开始按自己的分拍前进，不推进主谱时间。

### 语法

```
@{分拍}音符流,
```

### 示例

```
@{4}1h,2h,3h,
{8}1,2,3,4,5,6,
@{2}1h,2h,
@{4}3,4,5,6,
{8}1,2,3,4,5,6,7,8,
```

- 可以连续写多条 `@{分拍}` 流；它们都从下一条主谱流的当前时间开始，各自独立推进。
- 使用 `@*` 和 `*@` 包住多行时，块内所有行属于同一条音符流；分拍和 Alpha 状态会跨行延续。
- 光标位于音符流内时可右键选择「合并音符流」。编辑器会使用共同分拍无损合并下一条主音符流，并把 Alpha 指令保留在原时间点。
- 相同时间的音符会按 Each 合并。以上示例等价于 `{8}1h/1,2,2h/3,4,3h/5,6,`。
- 建议独占一行并写在要叠加的主谱行之前。`@4/4`、`@RRGGBB` 等其他 `@` 标记不受影响。

## 编辑区背景色

颜色标记必须独占一行，仅改变后续编辑区底色；`@NULL` 恢复主题背景。

### 语法

```
@RRGGBB
@NULL
```

### 示例

```
@3A587A
```

## 导出区间：@start / @end

两个标记分别独占一行，名字不区分大小写，本身不占槽位。两者齐全时，用主谱时间初始化「导出视频」和「导出 GIF」的区间。

### 语法

```
@start
@end
```

### 示例

```
(120){4},,,,
@start
1,2,3,4,
@end
5,6,7,8,
```

- 在导出页面拖动两端可修改选区，默认吸附小节；点击时间轴可在 View 预览，也可输入精确秒数。修改选区不会改写谱面中的标记。
- 启用区间时，只导出选定范围，不加入开头封面和结尾 All Perfect；关闭区间则导出完整播放。标记不替代谱面结束符 `E`。

---

# 3 补充音符语法

## 非 C 区 TouchHold

`A`、`B`、`D`、`E` 区均可写 TouchHold；区域字母后必须带 1–8 的位置编号。

### 语法

```
A/B/D/E 区键位 + h[时长]
```

### 示例

```
B1h[4:1]
E3hf[8:1]
```

## Break Touch / TouchHold

`b` 将 Touch 或 TouchHold 设为 Break；`h` 与 `b` 的先后顺序均可。

### 语法

```
区域键位 + b
区域键位 + h + b[时长]
```

### 示例

```
B1b
E3b
Chb[4:1]
B1hb[8:1]
```

## 无头 Slide 修饰

`?` 和 `!` 都会移除普通 Slide 与 Touch Slide 的头。`?` 保留运动星淡入，`!` 则让运动星在 Slide 开始移动前保持隐藏。

### 语法

```
起点?-终点[时长]
起点!-终点[时长]
```

### 示例

```
1?-5[8:1]
1!-5[8:1]
A1?-A2[8:1]
A1!-A2[8:1]
```

## 烟花修饰

`f` 为 Tap、Hold、Touch、TouchHold 或 Slide 头增加击打烟花。Slide 中应写在头键位后，不能写在轨迹终点后。

### 语法

```
键位f
键位hf[时长]
键位f-Slide[时长]
```

### 示例

```
1f
1hf[8:1]
1f-5[8:1]
Cf
Chf[8:1]
```

## 星形 TAP

`$` 将普通 TAP 改为不旋转的星形 TAP；`$$` 使用相同星形并按固定速度旋转。

### 语法

```
键位$
键位$$
```

### 示例

```
1$
2$$
```

## Touch Slide

`>` 向绝对右侧绕行，`<` 向绝对左侧绕行。起点 `1/2/7/8` 的 `>` 为顺时针，`3/4/5/6` 的 `>` 为逆时针；`<` 相反。正右侧 `E3/D3` 沿用键位 3 的方向。

### 语法

```
起点[-|<|>|<<|>>|^|v|p|q|pp|qq]终点[时长]
起点V转折点终点[时长]
```

### 示例

```
A1-A3[8:1]
A1<A3<A5[8:1]
1d-E5[8:1]
A1VCE2[8:1]
A1pE5[8:1]
B1ppB5[8:1]
A1-E5[8:1]
A1b-A2b[8:1]
A1!-A2[8:1]
A1?-A2[8:1]
A1<<E5[8:1]
A1<<<E5[8:1]
A1>>>E5[8:1]
```

- 起终点同方向也会完整绕一圈，例如 `E5>E5[8:1]` 逆时针一圈，`E5<D5[8:1]` 顺时针一圈并改变半径。多圈螺旋是 Alpha 扩展。
- 起点或终点只要包含 `A/B/C/D/E` Touch 区，就按 Touch Slide 处理；普通键和 D 键也可以作为另一端。
- 起点 `b` 是绝赞头，轨迹终点后的 `b` 是绝赞轨迹。`?` 和 `!` 都表示无头：`?` 保留等待期移动星淡入，`!` 则让移动星在 Slide 开始运动时才直接出现。Touch Slide 的时长不可省略。
- 连接 Touch Slide 只能填写一个总时长。View 暂时无法保持逐段时长边界，因此逐段时长会直接报错，不再静默按整条匀速处理。
- 连续同向的 `<` 或 `>` 生成一条连续的等距螺旋线：两个符号绕一圈后进入终点，三个符号绕两圈后进入终点，以此类推。多圈仅用于 Touch Slide，不支持普通数字 Slide 或混合方向符号。

## 大 P / Q — Alpha 自定义绕行圆

这是 Alpha 新增的可选圆绕行写法，可用于普通 Slide、D 区 Slide 和 TouchSlide；TouchSlide 的大 P/Q 同样属于 Alpha 扩展。

### 语法

```
起点P绕行圆编号终点[时长]
起点Q绕行圆编号终点[时长]
```

### 示例

```
1P35[8:1]
1Q95[8:1]
1P0E5[8:1]
A1P9A5[8:1]
1P5A8-B4[8:1]
1dQ05d[8:1]
```

- `P` 逆时针、`Q` 顺时针；`0` 为中央圆、`1–8` 为对应侧边圆、`9` 为最外圆。可接普通键、D 区键或 Touch 区。
- 不带 `K` 时，`A1`、`B4` 等表示触控分区，例如 `1P5A8-B4` 表示从 1 绕 5 号圆到 A8，再直线到 B4。带 `K` 才按 SlideCode 解析，其中 `A/B` 是几何节点。

## SlideCode

可与普通 Slide／FES 分段连接，前一段的终点就是后一段的起点。整条共用时长时写在末尾；普通形状仍遵循原有起终点限制，`^` 不支持同键或对键。

### 语法

```
起点 + A/B/C/P/Q 指令 + K终点[时长]
```

### 示例

```
5Q9A1P98CQ49K5[8:1]
1A3571P0K1[4:1]
1A3B5K7[8:1]
2B4K6[4:1]
1Q8K5[8:1]
1P99K1[4:1]
1dA3K5d[8:1]
A1A3KB4[8:1]
B1CKE5[8:1]
1>5K4[8:1]
1^4K5[8:1]
1P93K5-7[8:1]
```

- 判定区使用 MajdataPlay 原版的采样子弹和分区转移表，包括可二选一的判定区；不使用 TouchSlide 的几何相交算法。末段形状决定结束判定的位置与朝向。
- 文档与官方实现：https://github.com/TeamMajdata/MajdataPlay/blob/dev/Assets/Scripts/Scenes/Game/Misc/Parsing/SlideCodeParser.cs
- 判定表：https://github.com/TeamMajdata/MajdataPlay/blob/dev/Assets/Scripts/Scenes/Game/Misc/Parsing/SlideDataBuilder.cs
- 起点和 `K` 后的终点支持普通键、`1d–8d` 及 `A/B/C/D/E` Touch 位置。`A1–A8` 前往外键节点，`B1–B8` 前往内侧几何交点，`C` 前往中心；中间 `A/B` 的几何含义不变。`P/Q` 分别逆/顺时针绕圈。
- 扩展端点接入、离开原版 `A/B/C` 判定范围的连接段使用现有 Touch 分区，中间 `A/B/C` 路段保留原版表。
- 同一指令可连续写参数，例如 `A357` 等于依次经过 `A3`、`A5`、`A7`，`P98` 等于从 9 号圈切换到 8 号圈。
- `P` 与 `Q` 不能直接互接；`0` 号中央圈与 `9` 号最外圈不能直接互转，中间需经过 `A`、`B` 或 `C` 节点。
- 不带 `K` 的 `1Q85` 是普通可选 PQ，并保留普通 `pp/qq` 的额外绕圈；带 `K` 的 `1Q8K5` 才是 SlideCode，按最短切线和圆弧连接。两套语法互相独立。

## Mine、D 区与修饰位置

Slide 中 `m` 的位置有区别：`1m-5` 只改星星头，`1-5m` 只改 Slide 体和移动星，`1m-5m` 两者都改。

### 语法

```
m = 灰色 Mine；d = D 区位置
```

### 示例

```
1m
2hm[8:1]
3d
4dh[8:1]
5d-1d[8:1]
```

- `d` 写在起点键后表示 D 区起点，写在 Slide 终点后表示 D 区终点。
- Mine 不占 DJAuto 的手，也不参与 Each 染色：`1m/1` 中普通 `1` 仍为粉色。Mine 默认不主动击打；被其他操作蹭到时判 Miss。

## rp / rq 反向圆弧 Slide

`rp` / `rq` 分别沿 `pp` / `qq` 的相反方向绕行。

### 语法

```
起点rp终点[时长]
起点rq终点[时长]
```

### 示例

```
1rp3[8:1]
1rq7[8:1]
```

## 继承语法 — 星星轨迹

音符不落在自己写的位置上，而是按方括号里那条星星的轨迹走：从那条星星自己的起点出发，用它自己的时长。

### 语法

```
音符~[完整的星星]
```

### 示例

```
1~[5-7[8:1]]
1b~[5-7[8:1]]
1$~[5-7[8:1]]
1~[C1-A5[8:1]]
1~[2P35[8:1]]
1xh[2:1]~[1<5[8:1]]
```

- 只画这一个移动的音符与引导线，不生成借用轨迹的 Slide 条和星星头；写它的位置上不另外落下音符，全程不判定、不计数。
- 移动的是 `~[]` 前面的音符本身：`1~[...]` 是 Tap 沿轨迹走；只有写 `1$~[...]` 才是星星沿轨迹走。
- 方括号里要写一条完整的星星（含时长），键位星星和 Touch 星星都可以；Wifi 星星是三颗星，不能借。
- 借来的轨迹后面不能再接 slide；修饰（`b`、`h`、`$`、`f` 等）写在 `~[]` 前后都可以。
- 图片和轨迹可叠加，例如 `1~[tap.png]~[B1-B4[8:3]]`；Tap 保持水平朝向，`1$$~[1-5[1:1]]` 保留星形 Tap 自转。载体图片按原 Tap 的大小显示，再应用 SIZE。
- Hold 自身的时长决定长条长度，借用轨迹的时长决定移动时间；判定头贴合轨迹，朝向随路径切线连续变化，长条本身不弯曲。EX 保护套与原音符一起显示。

## 继承语法 — Touch 距离

继承一个绘制距离，保留 Touch 的区域方向。只改变显示距离，原本的判定区域、物量、分数不变。

### 语法

```
区域键位~[距离]
```

### 示例

```
E1~[4.8]
B3~[1.5]
A5~[4.8]b
```

- 距离：与 SPAWN / DESTROY 使用同一单位；判定圈为 4.8，B 区默认 2.3，E 区默认 3.0，A/D 区默认 4.1，范围 0–10。
- 只支持带方向的 Touch；C 区、TouchHold 和星星轨迹内部不支持此写法。

## 继承语法 — 图片换肤

继承一张图片，只替换对应音符的皮肤；判定、物量和分数不变。与轨迹继承不同，图片继承不会把音符变成不判定的移动音符。

### 语法

```
音符~[相对图片路径]
```

### 示例

```
1~[tap.png]
1b~[break.png]
1h[8:1]~[hold.png]
1$~[star.png]
1~[star.png]-5[8:1]
1-5~[slide.png][8:1]
A1~[touch.png]
```

- 路径：相对歌曲文件夹，可用 PNG、JPG、JPEG；图片放在子文件夹时写子文件夹路径。
- 对应皮肤：Tap 替换 tap，Break 替换 break，Hold 替换 hold，星形音符或 Slide 头替换 star，Touch 替换 touch。
- Slide 起点后写图片替换星星头，终点后写图片替换轨迹；两者可分别设置。

## X 噪域

`X` 后写完整触控区：`A1–A8`、`B1–B8`、`C`、`D1–D8`、`E1–E8`。每个区各加 `X`，用 `/` 同拍连接。

### 语法

```
XD1[8:1]
XC[4:1]
XA1
XE1[4:1]/XC[4:1]/XE2[4:1]/XE3[4:1]/XE4[4:1]
```

### 示例

```
(120){4}XD1[8:1],D1,XE1[1:1]/XC[1:1]/XE2[1:1],,
<COLOR*blockarea=00BBFF>
<SIZE*blockarea=(0.8,1.2)>
<ALPHA*blockarea=0.5>
```

- 时长复用 Hold：120 BPM 时 `[8:1]` 为 0.25 秒，也支持 `[#秒数]` 等 Hold 时长；不写时长为短噪域，与 `1h` 一样按一个判定帧处理。
- 根据 Touch 速度提前显示外框，按 HS/SV 调整出现时间，外框出现后即以白光闪烁预警；预警期不禁用输入。短噪域按真实时长显示 Glitch；`[1:0]` 只有预警，没有活动区，`[384:1]` 也按其真实时长结束。
- 全局 SV/HS 默认影响 noise 的预警时间；显式 `blockarea=` 可单独控制，`SV=2` 时提前量减半。全局 COLOR/SIZE/ALPHA 与 V 版本默认不影响噪域，需显式 `blockarea=`；噪域参与全部画面滤镜。缩放与隐藏仅改变显示，输入禁用仍按原触控区和时长。
- 活动区间为 `[出现时刻,结束时刻)`：出现的那一刻立即禁用对应触控区，到结束的那一刻恢复；预警不禁用。`[1:0]` 从不禁用。A 区同时屏蔽对应外键。噪域本身不计物量、分数和占手。
- 后出现的相邻活动区域从共享边长出；有相邻块存续时，结束前沿共享边缩回，到结束时完全消失。各块按各自结束时间退出，桥接块结束后恢复分块。仅合并真实相邻区，不覆盖空缺分区。活动效果参考 Phira-Pro 的溶解遮罩、外沿辉光及底图采样；预警仍为红框。同区重叠持续到最后一个事件结束，拖动预览可恢复。

---

# 4 音符类 Alpha 命令

## 通用数值渐变

所有音符数值命令都可用括号包住单个值，例如 `<SV*(2)>`、`<HS*tap=(2)>`。SIZE 的 `(横向倍率,纵向倍率)` 仍表示固定的二维尺寸。

### 语法

```
(起始值,终止值,持续时间,函数,幂次)
```

### 示例

```
<SV*tap=(1,2,8:1,linear)>
<HS*(0.5,2,4:1,sineinout)>
<SIZE*tap=((1,1),(2,0.5),8:1,easeinout,3)>
<ALPHAV*touch=(0,1,8:1,easeout,2)>
```

- 支持数值渐变的命令：SV、HS、COLOR、COLORV、SIZE、SIZEV、ALPHA、ALPHAV、ANGLE、ANGLEV。SPAWN、DESTROY 只接受固定半径或 NULL，不使用端点渐变。
- 起始值和终止值使用对应命令的单位。SIZE 两端都可以用 `(横向倍率,纵向倍率)`；两个值都为数字时表示等比缩放。
- 持续时间可写秒数或 `8:1` 等拍长，不能为负；`0` 表示立即到终止值。渐变结束后保持终止值，直到后面的同类指令覆盖。
- SV 从指令所在槽位开始渐变，并按速度曲线积分；V 版本也从该槽位开始改变已经在场的音符。其他版本让后续每颗音符从自身出现时开始渐变。
- BOUNCE 只接受往返时长、NULL 或 False，不使用端点渐变。FAKE 的布尔开关和 SPAWNMODE 的枚举可给单值加括号。COLOR / COLORV 的起始、终止值为六位 RGB，三个通道分别渐变。

支持的缓动函数：

- `linear`：线性
- `easein` / `easeout` / `easeinout`：幂函数（可调幂次，默认 2，范围 0.1–100）
- `sinein` / `sineout` / `sineinout`：正弦
- `expoin` / `expoout` / `expoinout`：指数
- `circin` / `circout` / `circinout`：圆弧
- `smoothstep` / `smootherstep`：平滑起停
- `backin` / `backout` / `backinout`：回弹（有超调）
- `elasticin` / `elasticout` / `elasticinout`：弹性振荡（有超调）
- `bouncein` / `bounceout` / `bounceinout`：弹跳

## SV — 真实滚动速度

全局写法接受正数、0 和负数；`<SV*NULL>` 恢复全局 1 倍；`<SV*tap=NULL>` 只清除 Tap 的覆盖，让它重新跟随全局 SV。

### 语法

```
<SV*倍率|NULL> / <SV*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<SV*1.5>
<SV*tap=2,hold=0.75>
<SV*tap=NULL>
<SV*2>
<SV*slide=0.5,blockarea=2>
<SV*NULL>
<SV*tap=(1,2,8:1,linear)>
<SV*(0,1,4:1,sineinout)>
```

- 全局 SV 影响 Tap、Hold、Star 头、Touch 与 TouchHold。`slide=` 在谱面标记时长内控制 Slide / Wifi / TouchSlide 轨迹：净积分为正时归一化到准时结束，0 或负数可暂停、倒退，但到标记结束时间会直接截断。未写 `slide=` 时 Slide 轨迹保持原时间进度。
- SV · 倍率：1 原速、2 双速、0 停止、负值倒退。全局默认控制 blockarea，不控制 Slide 轨迹及其运动星；显式 `slide=` 改变轨迹运动。
- SV · `blockarea=倍率`：单独控制噪域预警。`SV=2` 的预警提前量减半，与同流速 Touch 同时出现。`SV*NULL` 恢复全局 1 倍；类型=`NULL` 只恢复该类型跟随全局。

## HS — 传统下落速度

HS 改变传统出现/下落倍率；类型 NULL 清除该类型的额外倍率。

### 语法

```
<HS*倍率> / <HS*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<HS*1.2>
<HS*star=1.6,hold=0.8>
<HS*slide=999>
<HS*hold=NULL>
<HS*2>
<HS*slide=0.5,blockarea=2>
<HS*tap=(1,2,8:1,linear)>
<HS*(0,1,4:1,sineinout)>
```

- Touch / TouchHold 使用 `touchSpeed × HS`：负数反向播放视觉动画，0 固定在判定状态；判定与音效仍使用音频时间。
- `HS*slide=倍率` 按原版 HS 逻辑改变 Slide 显现速度，例如 `HS*slide=999` 基本瞬间出现，但不改变轨迹时长；全局 HS 不影响 Slide。轨迹运动仍由 `SV*slide` 控制；`HS*slide=NULL` 恢复 1 倍。
- HS · 倍率：改变出现与下落速度；全局默认控制 blockarea，不影响 Slide；`slide=` 只改变轨迹渐入，不改变移动时长。
- HS · `blockarea=倍率`：单独控制噪域预警，使用 Touch 的速度公式。类型=`NULL` 恢复默认倍率。

## SPAWN — 环形音符视觉出生半径

半径支持任意有限数值：1.225 是原始位置，0 是中心，4.8 是本侧判定线，-4.8 是对面判定线；可写到判定圈外。

### 语法

```
<SPAWN*半径|NULL>
```

### 示例

```
<SPAWN*1.225>
<SPAWN*0>
<SPAWN*4.8>
<SPAWN*-4.8>
<SPAWN*tap=-4.8,hold=0>
<SPAWN*tap=NULL>
<SPAWN*tap=-4.8,hold=NULL>
```

- 改变半径会自动改变首次显示和移动开始时间，实际速度仍完全由 SV × HS 决定，最终判定键位不会改变；引导线保留最终判定键参考。
- 作用于 Tap、Hold、Star 头、Each 与 Break 环形音符，不改变 Touch、TouchHold 和 Slide 轨迹本体。
- SPAWN · 半径：0 中心、4.8 本侧判定线、-4.8 对侧判定线；允许圈外有限数值。NULL 恢复默认出生位置。

## SPAWNMODE — SV 回退时的出生状态

默认 Rewind：SV 积分退回 SPAWN 前时，音符会重新缩小并隐藏；再次越过 SPAWN 后重新显示。

### 语法

```
<SPAWNMODE*Rewind|Once|NULL>
```

### 示例

```
<SPAWNMODE*Once>
<SPAWNMODE*tap=Once,hold=Rewind>
<SPAWNMODE*Rewind>
```

- `Once`：第一次越过 SPAWN 后保持激活，不再被后续 SV 回退隐藏。NULL 恢复 Rewind。
- 作用类型与 SPAWN 一致；Touch、TouchHold 和 Slide 轨迹本体不支持 SPAWNMODE。
- SPAWNMODE · 模式：Rewind 在回退到出生点之前隐藏；Once 出生一次后保持可见；NULL 恢复 Rewind。

## DESTROY — 环形音符视觉终点

仅修改 Tap、Star、Each、Hold 与 Break 环形音符的视觉终点，不改变判定时刻或判定键位。

### 语法

```
<DESTROY*半径|NULL>
```

### 示例

```
<DESTROY*4.8>
<DESTROY*tap=1.225,hold=-4.8>
<DESTROY*tap=6,hold=NULL>
```

- 始终使用所写半径，包括小于 SPAWN、负数或外圈数值；NULL 恢复 4.8。
- DESTROY · 半径：设置视觉终点，判定时刻不变；NULL 恢复 4.8。

## BOUNCE — 判定线往返运动

默认作用于 Tap、Star、Each 和 Hold：音符从判定线出发，到 SPAWN 半径处速度降为零，再回落到判定线完成判定。

### 语法

```
<BOUNCE*持续时间|NULL|False>
```

### 示例

```
<BOUNCE*8:1>
<BOUNCE*tap=8:1,hold=4:1>
<BOUNCE*NULL>
<BOUNCE*tap=16:1,hold=NULL>
```

- 时长可写秒或拍长；分类型值覆盖全局值。SV / HS 会重算起跳时间和轨迹播放速度，负速度会沿轨迹反向运动，SV=0 区间会暂停，但不会提前激活判定。
- BOUNCE 服从 SPAWNMODE：Rewind 会在 SV 退回首次起跳交点前时再次隐藏，并在重新越过后显示；Once 从第一次越过起保持激活。波形灰色预览始终画第一次出现点。
- BOUNCE · 时长：控制从判定线跳起再返回的完整往返时间；秒数或拍数必须大于 0。NULL / False 取消往返运动。

## FAKE — 仅显示音符

让当前音符流后续音符仅用于显示：不计物量、不判定、不播放击打音效，也不产生击打或判定特效。False 关闭状态。

### 语法

```
<FAKE*True|False>
```

### 示例

```
<FAKE*True>
<FAKE*tap=True,slide=True>
<FAKE*False>
<FAKE*tap=False,slide=True>
```

- FAKE · 状态：True 仅显示，False 恢复正常；类型=状态只作用于指定音符类型。

## COLOR — 音符颜色

全局颜色影响后续音符；分类型颜色优先。`star` 控制星形音符和 Slide 头，`slidestar` 控制运动星，`slide` 控制轨迹。颜色必须为 6 位 RGB。

### 语法

```
<COLOR*RRGGBB|NULL> / <COLOR*(起始值RRGGBB,终止值RRGGBB,持续时间,函数,幂次)>
```

### 示例

```
<COLOR*FF6699>
<COLOR*star=FF77AA,slidestar=FFFFFF,slide=66DDFF>
<COLOR*slidestar=NULL>
<COLOR*NULL>
<COLOR*mine=00BBFF>
<COLOR*mine=NULL>
<COLOR*00BBFF>
<COLOR*blockarea=FF6666,slidestar=00BBFF>
<COLOR*(NULL,00BBFF,8:1,linear)>
<COLOR*tap=(FF0000,00BBFF,4:1,easeinout,3)>
```

- 全局颜色和 tap/hold 等普通类型颜色不控制地雷；仅 `mine=` 单独染色，`mine=NULL` 恢复灰色皮肤。全局颜色也不控制 blockarea，需单独指定。
- COLOR · 颜色：6 位十六进制 RGB；FFFFFF 白色。全局默认不控制 mine、blockarea；分别用 `mine=`、`blockarea=` 单独设置。分类型值优先；COLORV 也修改已出现音符。
- COLOR · 渐变：`(起始RGB,终止RGB,持续时间,函数[,参数])`，RGB 三个通道分别插值。COLOR 从每颗音符出现时开始；COLORV 从指令所在槽位开始，结束后保持终止颜色。NULL 恢复原有颜色。

## COLORV — 已加载音符颜色

立即作用于已经加载的音符；可分别指定普通类型及 star、slidestar、slide。

### 语法

```
<COLORV*RRGGBB|NULL> / <COLORV*(起始值RRGGBB,终止值RRGGBB,持续时间,函数,幂次)>
```

### 示例

```
<COLORV*FFFFFF>
<COLORV*star=FF77AA,slidestar=FFFFFF,slide=66DDFF>
<COLORV*mine=00BBFF>
<COLORV*mine=NULL>
<COLORV*00BBFF>
<COLORV*blockarea=FF6666,slidestar=00BBFF>
<COLORV*(NULL,00BBFF,8:1,linear)>
<COLORV*tap=(FF0000,00BBFF,4:1,easeinout,3)>
```

## SIZE — 音符尺寸

全局 SIZE 缩放普通音符、Slide 头和运动星，不缩放 Slide 轨迹；`star=`、`slidestar=`、`slide=` 可以分别设置。

### 语法

```
<SIZE*(X倍率|NULL,Y倍率)> / <SIZE*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<SIZE*1.2>
<SIZE*(1.2,0.8)>
<SIZE*star=0.9,slidestar=1.1>
<SIZE*slide=1.25>
<SIZE*slide=NULL>
<SIZE*NULL>
<SIZE*blockarea=(0.8,1.2),slide=1.2>
<SIZE*tap=((1,1),(2,0.5),8:1,linear)>
<SIZE*(0.5,1,4:1,sineinout)>
```

- SIZE · 倍率：1 原大小，0.5 一半；`(X,Y)` 分别缩放宽高。全局不控制轨迹或 blockarea；`blockarea=` 指定噪域。`slide=` 控制轨迹，`slidestar=` 控制运动星。SIZEV 也修改已出现音符。

## SIZEV — 已加载音符尺寸

立即缩放已经加载的音符，可分别指定 star、slidestar、slide。

### 语法

```
<SIZEV*(X倍率|NULL,Y倍率)> / <SIZEV*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<SIZEV*1.2>
<SIZEV*slidestar=0.8,slide=1.25>
<SIZEV*(1.2,0.8)>
<SIZEV*blockarea=(0.8,1.2),slide=1.2>
<SIZEV*tap=((1,1),(2,0.5),8:1,linear)>
<SIZEV*(0.5,1,4:1,sineinout)>
```

## ALPHA — 音符透明度

Touch 的重叠白框与本体一起应用 ALPHA；ALPHAV 的实时变化同样覆盖白框。

### 语法

```
<ALPHA*不透明度|NULL> / <ALPHA*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<ALPHA*0.5>
<ALPHA*star=0.4,slidestar=0.6,slide=0.8>
<ALPHA*slidestar=NULL>
<ALPHA*blockarea=0.7,slidestar=0.5>
<ALPHA*tapline=0.25>
<ALPHA*tap=(1,0.5,8:1,linear)>
<ALPHA*(0,1,4:1,sineinout)>
```

- ALPHA · 不透明度：0 隐藏、1 完全可见。默认不控制噪域，使用 `blockarea=` 指定；引导圆弧跟随对应音符透明度，使用 `tapline=` 单独覆盖。只改显示，ALPHAV 也修改已出现音符。

## ALPHAV — 已加载音符透明度

立即修改已经加载的音符透明度，可分别指定 star、slidestar、slide。

### 语法

```
<ALPHAV*不透明度|NULL> / <ALPHAV*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<ALPHAV*0.5>
<ALPHAV*star=0.4,slidestar=0.6,slide=0.8>
<ALPHAV*blockarea=0.7,slidestar=0.5>
<ALPHAV*tapline=0.25>
<ALPHAV*tap=(1,0.5,8:1,linear)>
<ALPHAV*(0,1,4:1,sineinout)>
```

## ANGLE — 后续音符贴图朝向

单位为度。绕音符自己的贴图中心旋转，正值逆时针、负值顺时针；不移动音符、不改判定区或判定时间。

### 语法

```
<ANGLE*角度|NULL> / <ANGLE*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<ANGLE*30>
<ANGLE*tap=45,hold=-30>
<ANGLE*tap=(0,90,8:1,linear)>
<ANGLE*tap=45,slidestar=-30>
```

- 默认控制 Tap、Hold、星形头、Touch、TouchHold；默认不控制 slide、slidestar 或噪域。可显式 `slide=` 旋转各轨迹箭头朝向，`slidestar=` 旋转引导星；始终不影响噪域。
- 作用于后续音符。给定渐变时，从各音符出现时开始；NULL 清除对应角度设置。原有星星自转仍保留，ANGLE 附加在原始朝向上。

## ANGLEV — 在场音符贴图朝向

目标规则与 ANGLE 相同，从本槽位开始作用于在场音符；渐变不会按帧累积角度，回拖按时间重新计算。NULL 恢复音符自身的 ANGLE 设置。

### 语法

```
<ANGLEV*角度|NULL> / <ANGLEV*(起始值,终止值,持续时间,函数,幂次)>
```

### 示例

```
<ANGLEV*45>
<ANGLEV*slidestar=(0,180,4:1,sineinout)>
<ANGLEV*NULL>
<ANGLEV*30>
<ANGLEV*tap=45,slidestar=-30>
```

---

# 5 显示类 Alpha 命令

## JLINE — 判定线颜色

改变播放中的判定线颜色；NULL 恢复皮肤颜色。省略过渡时间立即改变，不改待机设置。

### 语法

```
<JLINE*(RRGGBB|RRGGBBAA|NULL,过渡时间)>
```

### 示例

```
<JLINE*(00BBFF,8:1)>
<JLINE*(NULL)>
<JLINE*(NULL,0.2)>
```

## TEXT — 字幕

内容必须写在双引号内。不写持续时间时，保持到同 index 的下一条 TEXT；index 为非负整数，各通道可同时显示。

### 语法

```
<TEXT*("内容",持续时间,x,y,字号,字体,index,Fade|Typewriter,过渡时间,颜色RGB,TopLeft|Center)>
```

### 示例

```
<TEXT*("副歌开始",2,0.2,0.3,44,Allerta,0,Fade,0.3)>
<TEXT*("自选字体",2,font=Allerta-Regular.ttf)>
<TEXT*("自选字体",2,font=myfonts/myfont.otf,index=1,style=Typewriter,transition=1)>
<TEXT*("RGB",2,color=00BBFF)>
<TEXT*("居中字幕",2,origin=Center)>
```

- `x` / `y` 控制位置，size 控制字号。font 可写内置字体名或相对程序根目录 Fonts 的字体路径。
- 内置名字：Default、CascadiaMono、CascadiaCode、MicrosoftYaHei、NotoSansSC、SimSun、DengXian、NotoSerifSC、GlobalMonospace、Aileron、Allerta。
- `style=Fade` 时 transition 为渐入时间；Typewriter 时为逐字显示完成时间。
- `color`：6 位十六进制 RGB，默认白色。
- `origin`：默认 TopLeft，以屏幕左上角为原点并左上对齐；Center 以屏幕中心为原点并居中对齐。

## JUDGELINEEXPAND — 附加判定线

True 在原判定线上附加一条白线，从原位置旋转到偏移 22.5°；过渡时间默认 0 秒，方向默认 1 / CW 顺时针，-1 / CCW 逆时针。

### 语法

```
<JUDGELINEEXPAND*(True|False,过渡时间,1|-1|CW|CCW)>
```

### 示例

```
<JUDGELINEEXPAND*(True,8:1,-1)>
<JUDGELINEEXPAND*(False)>
```

## JUDGELINE — 判定线样式

1 默认，2 判定区，3 Magical；0 / False 关闭。4 为扩展预留，尚未实现的编号使用样式 1。

### 语法

```
<JUDGELINE*(0|1|2|3|4|Default,过渡时间)>
```

### 示例

```
<JUDGELINE*(3,8:1)>
<JUDGELINE*(False,0.2)>
<JUDGELINE*(Default)>
```

## SHOWJUDGETEXT — 判定文字

控制 Critical Perfect 等判定文字。Default 恢复 View 设置中的开关；省略过渡时间立即改变。

### 语法

```
<SHOWJUDGETEXT*(True|False|Default,过渡时间)>
```

### 示例

```
<SHOWJUDGETEXT*(False,8:1)>
<SHOWJUDGETEXT*(Default)>
```

## SHOWJUDGEINFO — 判定统计

控制左侧判定统计。Default 恢复 View 设置中的开关；省略过渡时间立即改变。

### 语法

```
<SHOWJUDGEINFO*(True|False|Default,过渡时间)>
```

### 示例

```
<SHOWJUDGEINFO*(True,8:1)>
<SHOWJUDGEINFO*(Default)>
```

## SHOWCOMBOINFO — 右侧信息

控制右侧 Combo / 达成率等信息。Default 恢复 View 设置中的开关；省略过渡时间立即改变。

### 语法

```
<SHOWCOMBOINFO*(True|False|Default,过渡时间)>
```

### 示例

```
<SHOWCOMBOINFO*(False,8:1)>
<SHOWCOMBOINFO*(Default)>
```

## COMBODISPLAY — 中央数据显示

模式可用 None/Off、Combo、Score、Achievement/Acc、AccDown、DxAcc、DxAccDown、DxScore、CScore、CScoreDedxDown。

### 语法

```
<COMBODISPLAY*(模式|Default,过渡时间)>
```

### 示例

```
<COMBODISPLAY*(DxScore,8:1)>
<COMBODISPLAY*(None)>
<COMBODISPLAY*(Default)>
```

## OUTERBRIGHTNESS — 外圈亮度

遮暗值 0 全亮、1 最暗，输入限制为 0–1。Default 恢复 View 的外圈亮度设置；省略过渡时间立即改变。

### 语法

```
<OUTERBRIGHTNESS*(遮暗值|Default,过渡时间)>
```

### 示例

```
<OUTERBRIGHTNESS*(0.8,8:1)>
<OUTERBRIGHTNESS*(Default)>
```

## INNERBRIGHTNESS — 内圈亮度

遮暗值 0 全亮、1 最暗，输入限制为 0–1。Default 恢复 View 的内圈亮度设置；省略过渡时间立即改变。

### 语法

```
<INNERBRIGHTNESS*(遮暗值|Default,过渡时间)>
```

### 示例

```
<INNERBRIGHTNESS*(0.45,8:1)>
<INNERBRIGHTNESS*(Default)>
```

---

# 6 滤镜类 Alpha 命令

统一规则：`True` 开启并保持，`False` 关闭；最后的过渡时间可省略。`Instant` 会立即达到目标值，保持指定持续时间后立即恢复。不同滤镜可叠加，同名 True 会从当前实际值过渡到新目标。

### 语法通式

```
<效果*(False,过渡时间)>
<效果*(Instant,强度,持续时间)>
<Tint*(Instant,RRGGBB,强度,持续时间)>
<Move*(Instant,dx,dy,持续时间)>
<Shake*(Instant,强度,频率,角度,持续时间)>
```

## Gaussian / Neon / Trail

Gaussian 为高斯模糊；Neon 为 RGB 分离与边缘发光；Trail 混合历史画面形成残影。

### 示例

```
<Gaussian*(True,1.2,8:1)>
<Neon*(True,0.7)>
<Trail*(True,0.55,0.4)>
```

## Fade / Flash / Brightness

Fade 压黑，Flash 闪白，Brightness 增加亮度；Fade/Flash 常用范围 0–1。

### 示例

```
<Fade*(True,1,1)>
<Flash*(True,0.8,0.1)>
<Brightness*(True,0.4,8:1)>
```

- Fade 与 Flash 共用同一明暗通道，后写的一个会接替前一个，不能作为两个独立滤镜叠加。

## Saturation / Contrast / Rainbow

Saturation 的 0 为原色、1 接近黑白；Contrast 增强对比；Rainbow 动态混合彩虹色。

### 示例

```
<Saturation*(True,1,1)>
<Contrast*(True,0.6)>
<Rainbow*(True,0.5,8:1)>
```

## Vignette / Zoom / Glitch / TVNoise

### 示例

```
<Vignette*(True,0.5,0.3,True)>
<Zoom*(True,1.5,8:1)>
<Glitch*(True,0.8,0.2)>
<TVNoise*(True,0.5)>
```

- Vignette 收缩圆形可视区；Zoom 直接使用倍率（0.6=60%，1=原大小，1.5=150%，范围 0.1～8）；Glitch 横向分段错位；TVNoise 加入扫描线和噪声。

## 新增画面滤镜

这些滤镜只改变画面，不改变音符判定。支持 True / False / Instant。

| 命令 | 说明 |
|------|------|
| SHATTER | 玻璃碎裂，强度 0～1 |
| RADIALBLUR | 径向模糊，强度 0～1 |
| RIPPLE | 冲击波，强度 0～1 |
| PIXELATE | 像素化，强度 0～1 |
| LENSDISTORT | 镜头畸变，强度 -1～1 |
| SPLIT | 分屏错位，强度 0～1 |
| KALEIDOSCOPE | 万花筒，参数为角度 |
| BLOOM | 高亮泛光，强度 0～4 |
| INVERT | 反色，强度 0～1 |
| POSTERIZE | 色阶压缩，强度 0～1 |

### 示例

```
<SHATTER*(True,0.5,8:1)>
<RADIALBLUR*(Instant,0.5,8:1)>
<RIPPLE*(True,0.5,8:1)>
<PIXELATE*(True,0.5,8:1)>
<LENSDISTORT*(True,0.5,8:1)>
<SPLIT*(True,0.5,8:1)>
<KALEIDOSCOPE*(True,45,8:1)>
<BLOOM*(True,0.5,8:1)>
<INVERT*(True,0.5,8:1)>
<POSTERIZE*(True,0.5,8:1)>
```

## Hue / Tint

Hue 以度旋转色相；Tint 强度 0 保留原画面，1 完全混合到目标色。

### 示例

```
<Hue*(True,180,1)>
<Tint*(True,000000,1,0.5)>
```

## FLIP

画面沿经过中心的轴翻转。0 度是水平轴，90 度是垂直轴。

### 语法

```
<FLIP*(True,角度,仅音符)> / <FLIP*(Instant,角度,持续时间,仅音符)> / <FLIP*(False)>
```

### 示例

```
<FLIP*(Instant,45,0.5,True)>
<FLIP*(True,0,False)>
<FLIP*(False)>
```

## Move / Rotate / Shake

Move 的正 X 向右、正 Y 向上；Rotate 围绕画面中心。Shake 频率单位 Hz，强度 1 约移动画面尺寸的 5%。

### 示例

```
<Move*(True,0.08,-0.04,8:1)>
<Rotate*(True,-15,0.5)>
<Shake*(True,0.5,12)>
<Shake*(True,0.5,12,30,0.2)>
```

---

# 7 媒体类 Alpha 命令

## AUDIO

True 从头播放一次；自然结束后停止，遇到 False 时提前停止。新的 True 会切换到新的附加音频。

### 语法

```
<AUDIO*(True,相对路径)> / <AUDIO*(False)>
```

### 示例

```
<AUDIO*(True,media/voice.ogg)>
<AUDIO*(True,se/alert.wav)>
<AUDIO*(False)>
```

## PVOVERLAY

PNG/JPG 保持到 False 或谱面停止；MP4 播完会自动恢复原 PV。连续 True 会用指定时间从旧媒体交叉渐变到新媒体。

### 语法

```
<PVOVERLAY*(True,相对路径,过渡时间)> / <PVOVERLAY*(False,过渡时间)>
```

### 示例

```
<PVOVERLAY*(True,media/cutin.png,8:1)>
<PVOVERLAY*(True,media/movie.mp4,0.5)>
<PVOVERLAY*(False,8:1)>
```

- 路径相对于谱面文件夹，可含子文件夹，但不能是绝对路径、不能包含 `..`，文件名不要含逗号。

---

# 8 组合示例

```
(160){16}<COLOR*star=FF66CC><SIZE*star=1.15>1-5[8:1],2,3,4,
<TEXT*("间奏",2)><Fade*(True,0.65,8:1)><PVOVERLAY*(True,media/cutin.mp4)>,,
<Fade*(False,8:1)><PVOVERLAY*(False)><COLOR*star=NULL><SIZE*star=NULL>,E
```

- 同一时间点可连续写多个 Alpha 命令；它们不消耗额外逗号。建议按「音符 → 显示 → 滤镜 → 媒体」的顺序排列，便于阅读和补全。
