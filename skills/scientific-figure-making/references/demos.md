# 真实演示与绘图脚本

本 skill 的设计理论、模式和指导均提炼自 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 仓库中的绘图脚本。这些脚本是本 skill 的规范演示。

**仓库**：[https://github.com/ChenLiu-1996/figures4papers](https://github.com/ChenLiu-1996/figures4papers)

## 项目文件夹（演示）

每个文件夹都包含 Python 脚本和（位于 `figures/` 中的）输出，遵循本 skill 的统一风格。制作柱状图、趋势与折线 panel、热图、雷达图或极坐标比较以及多 panel 布局时，以它们为参考。

| 项目 | 链接 | 说明 |
|--------|------|--------|
| **figure_ImmunoStruct** | [figures4papers/figure_ImmunoStruct](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_ImmunoStruct) | 用于定量比较的柱状图 |
| **figure_CellSpliceNet** | [figures4papers/figure_CellSpliceNet](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_CellSpliceNet) | 柱状图比较、消融 |
| **figure_Brainteaser** | [figures4papers/figure_Brainteaser](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_Brainteaser) | 柱状图组成分解 |
| **figure_VIGIL** | [figures4papers/figure_VIGIL](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_VIGIL) | 雷达图、折线图 |
| **figure_ophthal_review** | [figures4papers/figure_ophthal_review](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_ophthal_review) | 趋势图 |
| **figure_RNAGenScape** | [figures4papers/figure_RNAGenScape](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_RNAGenScape) | 热图 |
| **figure_Dispersion** | [figures4papers/figure_Dispersion](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_Dispersion) | 3D 风格球体、性能图 |
| **figure_Cflows** | [figures4papers/figure_Cflows](https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_Cflows) | 比较、消融、轨迹图 |

完整脚本、输出和数据，请克隆或浏览该仓库。figure_* 文件夹是本 skill 风格的规范实现。

## 相关文件

- [SKILL.md](../SKILL.md) — 何时加载本 skill
- [api.md](api.md) — 常量、辅助函数、校验
- [common-patterns.md](common-patterns.md) — 布局与图例模式
- [design-theory.md](design-theory.md) — 风格理论与复现规则
- [tutorials.md](tutorials.md) — 分步制作图表
