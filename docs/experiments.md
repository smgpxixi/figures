# 八种实验图与两种示意图

[返回模板目录](../README.md) · [查看绘图总则](guide.md) · [修改两页 PPT](diagrams.pptx)

## 从读者的问题开始

同一份日志可以支持多种图。先写一句图注，把**哪些数据要对齐、哪些值可以平均、哪些值应单独保留**写清楚。

| 需要回答的问题 | 选择 | 先核对 |
|---|---|---|
| 规模实验既有多次训练又有单次结果 | [scaling](../examples/scaling.csv) | 未测的标准差留空 |
| 各超参数设定是否稳定 | [ribbons](../examples/ribbons.csv) | 默认配置要在真实的采样点上 |
| 主方法在哪一轮开始领先，领先多少 | [convergence](../examples/convergence.csv) | 同一轮、同一批种子、同一基线 |
| 某个事件是否恰好和变化重合 | [events](../examples/events.csv) | 事件来自记录，沿用真实轮次 |
| 相同预算下，改动前后是否都更好 | [bubbles](../examples/bubbles.csv) | 每组只有一个前态和一个后态 |
| 改数据与改初始化各有什么结果 | [ablation](../examples/ablation.csv) | 组内只改变要检验的条件 |
| 同一批样本的局部类别结构是否更清楚 | [projections](../examples/projections.csv) | 样本 ID、类别、投影参数和邻居数 |
| 平均曲线隐藏了哪些参与差异 | [schedule](../examples/schedule.csv) | 区分确实未参与和记录缺失 |

**实用判断。** 两次训练的两轮得分分别为 (80, 60) 和 (60, 80)。各自取峰值再平均得到 80。先逐轮平均，两轮均为 70，平均曲线的最高点只有 70。两种计算都能成立，图例和表头应说明采用哪种。要比较同一模型的多个指标，先选定检查点，再在该检查点读取所有指标。

以下命令均从项目根目录运行。每份 CSV 使用 UTF-8 编码，保持首行字段名。换数据时复制到 private 目录，加上 `--csv private/文件名.csv`。示例图注只描述本包的模拟数据，请按实际实验修改。

## 1　收敛速度、差值与局部放大

![收敛与增益](gallery/convergence.png)

```bash
python make_figures.py --only convergence --svg
```

[输入示例](../examples/convergence.csv) 的字段是 `condition,seed,round,method,role,score_pct`。每行表示某个条件下，一种方法、一次训练、一个轮次的得分。分数写成 76.2，表示 76.2%。用一个 `baseline` 和一个 `focus` 指定减法方向。其他对照填 `other`，共支持 2–7 种方法。

- 同一条件下，各轮需要同一批种子和方法。按轮求均值，保留负增益。主图显示水平，底图只回答“领先多少”。
- 至少四轮时，插图用同一批数据重画最后三个实测点。换数据后检查插图和引线是否遮住主要轨迹。若末三轮没有值得放大的差异，删去函数中的 `_zoom(...)` 调用。
- 74% 与 70% 的差是 4 个百分点。图中 Δ 的阴影显示差值相对零线的范围。若增加误差带，请同时写明样本数和统计定义。

> Mean scores across seeds at each round. Insets show the last three sampled rounds. Lower panels show Proposed minus Standard in percentage points.

## 2　事件竖带与逐案例曲线

![真实轮次上的事件带](gallery/events.png)

```bash
python make_figures.py --only events --chance-pct 33.3333
```

[输入示例](../examples/events.csv) 在收敛图字段后增加 `event`，事件发生填 1，未发生填 0。同一条件、种子、轮次下，每种方法使用相同标记。该轮内每个方法都需有观测值。每个面板显示一个种子。图册预览采用默认命令，未添加机会线。

将竖带画在实际发生的轮次，两侧各留 0.42 轮。即使没有性能变化，也保留事件记录。机会线取决于评价指标，确认对应的随机水平后再传 `--chance-pct`。竖带与曲线同时变化只能说明时间上重合。若要论证因果，还需单独的对照设计。

> Shaded columns mark recorded update rounds. Each panel shows a separate seed on a shared score scale.

## 3　配对气泡与标准差

![干预前后配对](gallery/bubbles.png)

```bash
python make_figures.py --only bubbles
```

[输入示例](../examples/bubbles.csv) 的字段是 `panel,pair,phase,x,y,sd`。每个面板里的同名配对必须各有一行 `before` 和一行 `after`。空心圆指向实心圆。默认横轴是平均得分，纵轴是峰值得分，sd 在示例中表示各次训练峰值的样本标准差，单位为百分点。函数直接读取汇总值，支持 1–6 个面板和最多 3 种配对。自定义轴名、状态名可调用 `bubbles(rows, xlabel=..., ylabel=..., phases=(..., ...))`。

若每轮资源消耗不同，先在同一种子内计算 `Σ(当轮消耗 × 当轮得分) / Σ当轮消耗`，再跨种子平均。在图注里写清权重的含义。同时确认配对双方的总预算相同，避免把更多计算量当成方法改进。

整个画布共用 `s = 16 + 160 × sd / max(sd)`。所有 sd 都为零时，统一用 16 pt²。最小面积使零值可见，图例圆的直径用 √s。图间独立归一，跨图比较大小时请固定分母。两个状态坐标完全相同时，实心点会覆盖空心点，应另标“无变化”或用表格列出。

> Arrows connect paired settings before and after the intervention. Larger bubbles indicate higher standard deviations of peak scores across runs.

## 4　把消融实验按问题分组

![分区与随机线](gallery/ablation.png)

```bash
python make_figures.py --only ablation
```

[输入示例](../examples/ablation.csv) 的字段是 `group,variant,metric,value,chance`。group 是干预类别，variant 是组内方案，metric 是柱的类别。所有方案必须具备相同的 1–7 个指标。value 和 chance 按 0–100 填写。当前模板要求所有指标共用一条有实际意义的机会线，若各任务的类别数不同，可分别作图。

背景色对应不同问题，柱从零开始。标签较多时自动竖排。如果希望突出默认配置，给它独立符号，并在图例里说明是否为预先选择。若绘制均值 ± SD，导出前计算所有上下端点，用数据范围检查轴限，避免图中只剩半根误差线。

> Background regions separate the two ablation families. The dashed line indicates chance performance for the shared metric.

## 5　三张小投影与一张主投影

![固定二维坐标与邻域纯度](gallery/projections.png)

```bash
python make_figures.py --only projections --neighbors 5
```

[输入示例](../examples/projections.csv) 的字段是 `panel,sample,label,x,y`。四组投影按首次出现顺序排列，前三组放左侧，最后一组为主图。每组必须使用同一批样本 ID 及一致的类别，最多 7 类。先在实验端计算投影，再把二维坐标写进输入文件。模板只读取二维坐标。

样本纯度按每个点的 k 个最近邻中有多少同类来算，剔除自身，所有样本等权。距离相同时以首个面板的样本顺序裁决。k 必须小于样本数。此处的纯度描述二维图上的邻接关系，不能据此断言原高维空间或分类性能如何变化。

各面板保持横纵等比例。标签引线指向各类最接近坐标中位数的观测点。先锁定坐标，再微调文字。应保存生成这些坐标的模型版本、样本筛选、降维种子和参数。样本数很大时，建议提前在实验端核算近邻，当前脚本逐点查找近邻，耗时随样本数快速增加。

> Each panel uses the same samples. Purity is the proportion of same-class neighbors among the five nearest neighbors in each two-dimensional projection.

## 6　参与日程与行计数

![参与矩阵](gallery/schedule.png)

```bash
python make_figures.py --only schedule
```

[输入示例](../examples/schedule.csv) 的字段是 `seed,round,client,group,active`。对每个种子、轮次、客户端都显式写一行，轮次为连续整数，active 填 0 或 1。group 对应类别，最多 7 组。一个客户端的类别保持固定。

每行颜色代表类别，灰色代表该轮未参与，末列 n 直接从各行求和。完全没有参与的行也保留并显示 0。若实验约定每轮抽取固定数量的客户端，另外核对每列之和。若还要画单个对象的事件图，可用同一张日程表按种子、轮次匹配，生成 event 列。

> Colored cells indicate participation, with colors denoting groups. Row totals count active rounds for each client.

## 7　七色分组柱图和完整误差棒

![分面规模实验](gallery/scaling.png)

```bash
python make_figures.py --only scaling
```

[输入示例](../examples/scaling.csv) 的字段是 `panel,level,method,mean_pct,sd_pct,focus`。panel 是面板名，level 是直接显示的条件，如 20%。所有条件应包含同一批方法，选一个方法在全部行填 focus=1，其余填 0。1–4 个面板共用纵轴，最多 7 种方法。数据按首次出现顺序排列。

有重复实验时，先按相同口径求每次实验的值，再将均值和样本标准差填入表格。只有一次观测时，sd_pct 留空。模板按均值和 SD 的上下端点一起决定轴限，标签位于误差棒上方。白色斜纹及七种底色沿用原图。若两个面板的样本量不同，图注分开写明。

> Bars show mean scores. Error bars indicate one standard deviation where repeated runs are available. The second panel shows single runs.

## 8　蓝色敏感性曲线、误差带和默认值

![分面敏感性实验](gallery/ribbons.png)

```bash
python make_figures.py --only ribbons
```

[输入示例](../examples/ribbons.csv) 的字段是 `panel,series,x,mean_pct,sd_pct,default`。横轴为线性数值，面板与系列根据首次出现顺序排列。全图最多三个系列。每条线至少两个点，只允许一个真实采样点填 default=1。其余填 0。

三档蓝色分别搭配圆形、方形和三角形。半透明带用同一条线的颜色，透明度 0.12。SD 应由重复测量计算，不要用零填补未知的波动。各面板按自身的完整误差范围缩放纵轴。默认点用红星，避免把调参后最高点误认为预先指定的默认值。

> Bands show one standard deviation across runs. Red stars identify the predefined settings. Vertical scales vary by panel.

## 分图配色的固定规则

| 模板 | 对应色值与分配方法 |
|---|---|
| scaling | 主方法 `#1F5EA8`。其余依次为 `#F0B27A`、`#BDBDBD`、`#E8A0A0`、`#9FCFAC`、`#C2AEDB`、`#A9C4E8` |
| ribbons | `#1F5EA8`、`#4F8BCF`、`#93B9E6`，默认点 `#C8414B` |
| convergence | 基线 `#D98931`、虚线参照 `#75869B`、主方法 `#1F5EA8`。多条 other 按方法名排序 |
| events | 基线 `#E08A2E`，虚线参照与主方法共用 `#1F5EA8`，以空心与实心区分。事件带 `#E9E9E9` |
| ablation、schedule | Image、Video、Text、Macro 按名称绑定 `#79B8B1`、`#A78BC9`、`#F0B46E`、`#1F5EA8`。日程中未参与的格子为 `#F0F0F0` |
| bubbles | 三种配对按首次出现顺序用 `#2F6DB5`、`#2A8C6E`、`#8A63B3`，连接箭头 `#A3A3A3` |
| projections | 采用原投影的五个色系，选取与类别数量对应的明暗层级。保持 label 首次出现顺序一致 |

原稿中同一角色在不同图里的颜色可能不同。各模板按图型保存到 [palette.py](../figrecipes/palette.py)。图片的透明度、白色描边和显示器色彩管理都会影响观感。核对配色时请比较源色值和透明度。

## 两种可以在 PPT 中修改的示意图

[下载或打开两页原生形状模板](diagrams.pptx)。所有文字、色块和箭头都可编辑。先复制一页，在副本中修改，图形组可通过选择窗格定位。模板中的标签用于示意，请替换成真实的流程和状态。

![上下对照与阶段示意](gallery/diagram-comparison.png)

**第一页适合引言。** 上下两行复用相同输入、编码器和输出的位置，只在中间替换待比较的结构。右边按阶段对齐可用性与响应状态，用一个浅灰区域贯穿同一事件。机制推测使用状态文字，实测轨迹另用事件图并标出刻度。

![两阶段工作流](gallery/diagram-workflow.png)

**第二页适合方法。** 左侧摆放一次性操作，右侧表现每轮执行的流程。先复制一张单元卡片，再换名字和状态。灰掉未参与单元，同时去掉它的有效输入和输出箭头。若实际流程有回路，在外围画一条返回路径，尽量避免穿过模块。

两页的原始尺寸均为 12 × 4.83 英寸，建议跨栏使用。缩至 6.9 英寸时，原图 14 pt 的字约为 8.1 pt。若放单栏，拆成两幅或减少模块。导出矢量 PDF 并检查裁边、公式和箭头方向。

## 下次可直接复制的画图请求

> 请使用本地 paper-figure-recipes 里的模板。数据在【文件】，希望读者比较【对象与条件】，图宽为【单栏或双栏及尺寸】。判断应选哪一个模板，先核对统计单位、基线、配对条件、种子和缺失记录，再用真实数据作图。把原始 CSV、必要的数据转换、命令、PDF、PNG、SVG、同名 JSON 和图注放到单独版本目录。列出不能确认的数据和需要人工查看的位置。
