# 引擎用法

用代码生成 CAD 图。DXF 里的线、填充和文字都是独立对象，可以在 CAD 软件里继续编辑。

```
脚本调用 Fig 的方法（毫米坐标）
   ├─ 写进 ezdxf 文档 → .dxf → _outline.pdf（文字为轮廓）→ .png（600 dpi）
   └─ 记入 ops 列表  → .pdf（真实文字，嵌入字体子集）
                      → .step（可选，浅浮雕实体）
```

## 图元

原点在左下角，x 向右，y 向上，单位毫米。

| 方法 | 用途 |
|---|---|
| `Fig(name, w, h)` | 新建画布；`name` 是输出文件名，用英文 |
| `text(x, y, t, pt, align, color, bold, hei, rot)` | 文字；`y` 是文字中线，`\n` 换行，`align` 取 `l`、`c`、`r` |
| `rect(x, y, w, h, r)`、`circle(x, y, r)`、`poly(pts)` | 形状；`fill=None` 不填充，`edge=None` 无边线 |
| `box(x, y, w, h, t, pt)` | 带字方框；放不下会直接报错 |
| `arrow(pts, color, lw, dash, head)`、`dash(pts, c, lw)` | 箭头、虚线 |
| `width(t, pt)` | 一行文字的宽度，用来对齐 |
| `save()` | 导出 |

`parts.py` 的零件：`head`、`panel`、`flow`、`feedback`、`curve`、`series`、`axes`、`density`、`grid`、`network`、`node`、`histogram`、`band`。用法看各函数的说明和 `code/aci.py`。

## 文字标记

`*W*_{t,k}` 是斜体 W 加下标，`^{…}` 是上标，`*Q̂*`（字母后跟组合符 U+0302）是帽子。中西文自动切换字体。变量用斜体，下标用正体。

中文与符号之间要留空时，空格写在标记里面：`看到* Y*_{t }后`。

Times 和 Arial 没有 `⊗ ⊕ ∈` 等字符，直接写会变成空白，检查器会报 FAIL。改用 `node(f, p, '×')`、`node(f, p, '+')` 画圆圈加符号，或换成文字。引擎不排分式和根号：分式写成 `a / b`；根号写 `√*d*_{k}`，需要横线时用 `poly` 补一条。

## 要点

- **后画的盖住先画的**：先底色，再连线，再节点，最后文字。
- **随机示意数据固定种子**，并按事先定好的规则选，不挑最好看的。
- **图例要用代码保证**：例如 `assert miss == 1`，图例写了"漏掉"，图里就必须真有红点。
- 圆角和圆在 DXF 里是真圆弧。虚线拆成短线段，避免不同软件的线型比例不同。
- DXF 为 R2010 格式，中文按 UTF-8 存储；读取软件按文件头误判编码时，手动设为 UTF-8。编辑 DXF 需要本机有对应字体。LibreCAD 不支持系统 TrueType 字体，中文会显示成菱形，编辑文字请用支持 TrueType 的 CAD 软件。

## 字体

原字体是宋体、黑体、Times New Roman（`nature` 为 Arial 加黑体），仓库不附带，从本机查找。缺少时 `setup_fonts.py` 按顺序处理：

1. 用 Noto Serif/Sans CJK SC 和 Liberation Serif/Sans 代替。它们的字宽与原字体相同，排版不会错位。
2. 也没有时，用本机已有的字体，优先选风格接近的（宋体类、黑体类、衬线、无衬线）。字宽会变，出图后按检查结果调整文字位置。
3. 本机没有任何能显示中文的字体时才报错，需要安装字体，或把字体目录作为参数传给脚本。

交付时说明实际用了哪种字体。用 Noto 字体时终端可能出现几行 `MuPDF error: format error`，来自取字体子集的过程，实测不影响成图。Debian、Ubuntu 可装 `fonts-noto-cjk` 和 `fonts-liberation`。

## STEP

默认不导出。实测样例图：不导出 3–4 秒，导出 9–20 秒；文件 7–25 MB；额外依赖约 430 MB。STEP 里的文字是轮廓面。

## 检查器

`check_fig.py` 查：越界、文字重叠、线条压字、对比度、缺字形、字号上下限、线宽上下限、栏宽和高度、箭头与反馈线有没有说明，以及交付 PDF 的尺寸、文字、字体和是否过期。

**它查不出**：箭头方向画反、连错对象、图例与图不符、公式写错、图形互相遮挡。这些要看图和盲读。

`../../scripts/check_export.py` 用于 matplotlib、ggplot2 和 Graphviz 的图，会把宋体和 Times 报成不合格，机理图不要用它。
