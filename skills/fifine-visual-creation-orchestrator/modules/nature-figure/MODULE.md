# 论文数据图与多 panel 图

默认模块。尺寸、字号、配色、后端和导出代码都用 `../../references/figure-standard.md`，这里只讲怎样把图做成论证。

## 先写图契约

动手前写清五项，单张图各一句话即可：

1. **结论**：一句带动词的话，例如“X 在 4 个数据集上都优于 Y”。
2. **证据链**：每个 panel 回答什么问题；不承载独立证据的删掉。
3. **原型**：定量网格、示意图主导、图像板加定量、非对称混合，四选一。
4. **尺寸和后端**：按 `figure-standard.md` 决定，不为选语言停下来问。
5. **审稿风险**：`n`、误差定义、检验方法、基线是否公平、图像处理记录。

模板细节见 [references/figure-contract.md](references/figure-contract.md)。

## 布局

- 证据分量不同时，让一个主 panel 占更大面积，其余从属；分量相同时用等分网格。
- 展示配对或重复数据时，优先画原始点加均值和区间，不只画均值柱。
- 类别位置固定或线条不多时，用直接标签代替图例。同一图例不重复画。
- 数据图和示意图用白底；只有显微图、体渲染的图像区用黑底。
- 相同量纲、需要互相比较的 panel 共用坐标范围。

## 用户的私有材料

用户提供的模板、草稿和数据路径不要写进图注、代码注释或对外文字。改编 R 模板时见 [references/r-template-index.md](references/r-template-index.md)。

## 参考文件

按需打开，不要全部加载：

| 文件 | 何时打开 |
|---|---|
| [references/figure-contract.md](references/figure-contract.md) | 多 panel 图，或用户说不清要证明什么 |
| [references/api.md](references/api.md) | 用 matplotlib 画分组柱、趋势、森林图、热图 |
| [references/common-patterns.md](references/common-patterns.md) | 主 panel、图例 panel、图像板、临床三联图等布局代码 |
| [references/chart-types.md](references/chart-types.md) | 雷达图、堆叠面积、对数轴、3D 散点 |
| [references/r-workflow.md](references/r-workflow.md) | 用 R：patchwork 布局、ComplexHeatmap |
| [references/design-theory.md](references/design-theory.md) | 布局依据、分模态配色、多 panel 去冗余 |
| [references/nature-2026-observations.md](references/nature-2026-observations.md) | 参考真实 Nature 页面的版式 |
| [references/qa-contract.md](references/qa-contract.md) | 投稿前检查，或图中有显微图、印迹图 |

`assets/chart-atlas/` 和 `assets/gallery/` 是效果预览，想看某类图的样子时打开对应的 PNG；其中的数值和字号不作为标准。
