# 专门图型：参考现成脚本

`assets/figures/` 有 29 个图型目录，每个含绘图脚本和同名效果图。需要某种专门图型的画法时，从这里取结构，再按 `../../references/figure-standard.md` 重做尺寸、字号、配色和导出。

## 用法

1. 在 [references/directory-map.md](references/directory-map.md) 按中英文名称找到目录，不要只按目录名猜。
2. **先打开效果图**，确认它画的就是用户要的图。例如 `MarginalDensity` 是二维散点加边缘密度，不能拿来画多组一维密度。
3. 读脚本，找出数据入口：读哪个文件、用哪些列。约一半脚本不带数据，不能直接运行；脚本需要的列与用户数据对不上、又有多种对法时，问用户用哪几列。
4. 把脚本复制到工作目录再改，不动 `assets/` 里的原件：
   - 保留：图形结构、几何参数、图层顺序、标注逻辑。
   - 替换：数据读取、配色、字体、字号、线宽、画布尺寸、导出，全部用 `figure-standard.md` 的代码基线。这些脚本多为大画布，直接缩小后文字会低于 5 pt。
   - 检查数据范围：对数轴遇到 ≤0、归一化遇到零方差、除数为 0 时，改掉变换并告诉用户。
5. 缺 R 或某个包时，说明缺什么、给出安装命令；也可以用已有的语言照效果图重写，并说明是重写。

没有对应图型时，用 `nature-figure` 模块从头画。

## 依赖

| 目录 | 需要 |
|---|---|
| `MantelCorrelation` | R 包 `linkET`（只在 GitHub，不在 CRAN） |
| `SankeyDiagram` | Python 模块 `sankeyplot`（常见包源中没有，照效果图用 `matplotlib` 或 `ggalluvial` 重写） |
| `MarginalDensity`、`Violin` | `statannotations` |
| `CorrelationMatrix`、`GroupedCorrelationMatrix` | `GGally`、`MASS` |
| `PCA` | `FactoMineR`、`factoextra` |
| `RidgePlot` | `ggridges` |
| `LineTrend` 的 sweep 和 trend、`heatmap` | 脚本启用了 LaTeX；没装时删掉 `text.usetex` |

## 参考文件

| 文件 | 何时打开 |
|---|---|
| [references/directory-map.md](references/directory-map.md) | 每次使用本模块时 |
| [references/checklist.md](references/checklist.md) | 出图后逐项目检 |
| [references/common-pitfalls.md](references/common-pitfalls.md) | 审查用户已有的图或代码 |
| [references/multipanel-layout.md](references/multipanel-layout.md) | 多 panel 去冗余、排顺序 |
| [references/figure-deconstruction.md](references/figure-deconstruction.md) | 组学热图、UMAP、曼哈顿图、蛋白结构图的构图思路 |
| [references/revision-cases.md](references/revision-cases.md) | 用户问“这能过审吗” |
| [references/journal-intel.md](references/journal-intel.md) | 用户指定了 Nature Genetics、Cell Systems 等期刊，想了解常见偏好 |

## 模拟审稿

用户问“这能过审吗”时，从五方面看：3 秒内能否看出结论、视觉重点是否落在结论上、色盲和灰度下能否分辨、印刷尺寸下能否读清、统计信息是否完整。分成“必须改”和“建议改”，每条给出改法。
