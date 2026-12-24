# 架构图、流程图和时序图

默认输出可编辑的矢量图（PDF 加 SVG）：同一份源文件每次渲染结果相同，标签可以直接改。

| 要画什么 | 怎么画 |
|---|---|
| 模型架构、数据流水线、计算图、流程图、决策树、RAG/Agent、C4、部署图 | Graphviz + `scripts/render_dot.py` |
| 时序图、泳道图 | matplotlib，代码见 [references/vector-diagrams.md](references/vector-diagrams.md) |
| 用户点名要 Gemini 生图，或要云厂商风格的展示海报 | [references/gemini-showcase.md](references/gemini-showcase.md)；只出 PNG，不能投稿 |

没有 Graphviz 时告诉用户安装（`apt install graphviz`、`brew install graphviz` 或 `conda install graphviz`），不要改用生图模型代替。

## 流程

1. **定内容**：从代码、方法描述或文档里取出真实的模块名、连接和方向。不确定的连接问用户，不编造。
2. **控密度**：一张图回答一个问题，主要节点不超过 8–12 个，超过就拆图或折叠成一个模块。
3. **看类型规则**：先读 [references/diagram-types.md](references/diagram-types.md) 中对应的一节，需要时再读该类型的专门文件（`c1-system-context`、`c2-container`、`c3-component`、`data-flow`、`sequence`、`network`、`deployment-topology`、`threat-model`、`decision-tree`、`comparison`、`roadmap`、`layered-ecosystem`、`cyclical-loop`、`concentric-rings`）。这些文件里的配色、像素尺寸和图标是展示图用的，论文图按 `../../references/figure-standard.md`。
4. **写源文件并渲染**：模板和常见坑见 [references/vector-diagrams.md](references/vector-diagrams.md)。
5. **检查**：运行 `check_export.py`，再打开 PNG，逐条核对节点、连线方向和标签；看有没有标签压线。

## 规则

- 箭头表示数据流或调用，含义在图内统一；两种含义就用实线和虚线，并给图例。
- 同类模块同色，最多 3 种填充色，用浅色填充配黑字。
- 论文图不放品牌图标和装饰图标，用文字说明。只有给客户或内部汇报的云架构图才用 `icons/`，在 Graphviz 节点里写 `image="<绝对路径>"`。
- 系统结构图里不写性能数字；要展示性能就另画数据图。
