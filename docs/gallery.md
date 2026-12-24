# 论文图集

[返回首页](../README.md) · [安装与运行](../README.md#快速开始) · [多面板图的统计说明](experiments.md) · [绘图技巧](guide.md)

所有预览均使用模拟数据。下载项目并安装依赖后，可以在根目录直接运行每张图下方的命令。加上 `--svg` 可同时导出带可编辑文字的 SVG。更换数据时保留示例文件，给支持 CSV 的命令追加 `--csv private/results.csv`。

## 多面板实验图

### 01　收敛与逐轮增益

比较相同轮次的种子均值。底图保留带符号的百分点差，插图放大末三次观测。

![收敛与逐轮增益](gallery/convergence.png)

`python make_figures.py --only convergence`

[绘图函数](../figrecipes/trajectories.py) · [模拟 CSV](../examples/convergence.csv)

### 02　事件与轨迹

灰带来自事件记录。只有确认随机水平后，才用 `--chance-pct` 添加参考线。

![事件与轨迹](gallery/events.png)

`python make_figures.py --only events`

[绘图函数](../figrecipes/trajectories.py) · [模拟 CSV](../examples/events.csv)

### 03　规模实验与误差棒

每个条件使用相同的方法顺序。单次实验的 SD 留空，真实的零波动填 0。

![规模实验与误差棒](gallery/scaling.png)

`python make_figures.py --only scaling`

[绘图函数](../figrecipes/scaling.py) · [模拟 CSV](../examples/scaling.csv)

### 04　敏感性与误差带

红星表示预先设定的默认点。带状区域表示均值上下各一个标准差。

![敏感性与误差带](gallery/ribbons.png)

`python make_figures.py --only ribbons`

[绘图函数](../figrecipes/ribbons.py) · [模拟 CSV](../examples/ribbons.csv)

### 05　配对气泡

在同一预算内比较干预前后。颜色区分配对，气泡大小反映波动，箭头表示变化方向。

![配对气泡](gallery/bubbles.png)

`python make_figures.py --only bubbles`

[绘图函数](../figrecipes/controls.py) · [模拟 CSV](../examples/bubbles.csv)

### 06　分组消融

按实验问题分区。同一检查点读取多个指标，避免拼接不同轮次的峰值。

![分组消融](gallery/ablation.png)

`python make_figures.py --only ablation`

[绘图函数](../figrecipes/controls.py) · [模拟 CSV](../examples/ablation.csv)

### 07　参与日程

灰格表示已确认的缺席，行尾汇总次数。保留零次参与的对象。

![参与日程](gallery/schedule.png)

`python make_figures.py --only schedule`

[绘图函数](../figrecipes/panels.py) · [模拟 CSV](../examples/schedule.csv)

### 08　四组投影对比

四组样本 ID 与类别一致。近邻纯度反映二维投影上的关系，默认剔除自身后取五个邻居。

![四组投影对比](gallery/projections.png)

`python make_figures.py --only projections`

[绘图函数](../figrecipes/panels.py) · [模拟 CSV](../examples/projections.csv)

## 基础比较与时间序列

### 09　速度、规模与得分

时间轴采用对数刻度。圆面积与参数量成正比，图例共用同一比例。

![速度、规模与得分](gallery/tradeoff.png)

`python make_figures.py --only tradeoff`

[绘图函数](../figrecipes/comparison.py) · [模拟 CSV](../examples/tradeoff.csv)

### 10　分组柱图

柱形共用零基线，重点系列用斜纹和数字标记。

![分组柱图](gallery/bars.png)

`python make_figures.py --only bars`

[绘图函数](../figrecipes/comparison.py) · [调用示例](../make_figures.py)

### 11　正负变化量

用零线区分提升和退步。标签跟随正负方向移动。

![正负变化量](gallery/change.png)

`python make_figures.py --only change`

[绘图函数](../figrecipes/comparison.py) · [调用示例](../make_figures.py)

### 12　多面板时距曲线

连续曲线与独立采样点保留各自的横坐标。

![多面板时距曲线](gallery/horizons.png)

`python make_figures.py --only horizons`

[绘图函数](../figrecipes/comparison.py) · [调用示例](../make_figures.py)

### 13　参数扫描

星号取实际测过的默认点，多个面板共用纵轴。

![参数扫描](gallery/sensitivity.png)

`python make_figures.py --only sensitivity`

[绘图函数](../figrecipes/sweeps.py) · [调用示例](../make_figures.py)

### 14　逐案例归一化

先按每个案例自己的参照值归一，再对案例等权平均。

![逐案例归一化](gallery/paired.png)

`python make_figures.py --only paired`

[绘图函数](../figrecipes/sweeps.py) · [调用示例](../make_figures.py)

### 15　固定二维投影

保留横纵比例，密集散点可单独栅格化。

![固定二维投影](gallery/embedding.png)

`python make_figures.py --only embedding`

[绘图函数](../figrecipes/sweeps.py) · [调用示例](../make_figures.py)

### 16　时间线与阶段条

阶段边界和轨迹共用时间坐标，缺测位置留空。

![时间线与阶段条](gallery/timeline.png)

`python make_figures.py --only timeline`

[绘图函数](../figrecipes/sequence.py) · [调用示例](../make_figures.py)

### 17　连续帧对比

图像与帧号一同排序，明确采样间隔和时间方向。

![连续帧对比](gallery/frames.png)

`python make_figures.py --only frames`

[绘图函数](../figrecipes/sequence.py) · [调用示例](../make_figures.py)

## 可编辑示意图

[打开包含两页的 PowerPoint 文件](diagrams.pptx)。在选择窗格中定位模块，复制或修改对应的图形组。两页都可导出成矢量 PDF。

### 18　机制对照

上下两行对齐相同输入和输出，只在中间替换比较的结构。右侧用时间顺序说明事件发生前、中、后的变化。

![对照结构和事件](gallery/diagram-comparison.png)

### 19　方法流程

同一张图中区分一次性初始化和重复执行的更新步骤，未参与的单元保留原位并标灰。

![一次性初始化与重复更新](gallery/diagram-workflow.png)
