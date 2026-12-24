# 矢量结构图模板

尺寸、字号和配色按 `../../../references/figure-standard.md`。

## Graphviz

```dot
digraph G {
  graph [rankdir=LR, nodesep=0.15, ranksep=0.35, fontname="Arial", fontsize=7];
  node  [shape=box, style="filled,rounded", fontname="Arial", fontsize=7, penwidth=0.6,
         color="#4D4D4D", fillcolor="#FFFFFF", height=0.32, margin="0.09,0.05"];
  edge  [fontname="Arial", fontsize=6, penwidth=0.7, arrowsize=0.45, color="#4D4D4D"];

  subgraph cluster_enc {
    label="Encoders"; color="#A6A6A6"; penwidth=0.5;
    vit [label="ViT encoder", fillcolor="#D6E6F2"];
    txt [label="Text encoder", fillcolor="#D6E6F2"];
  }
  img  [label="Input image\n(H × W × 3)"];  prompt [label="Text prompt"];
  fuse [label="Cross-attention\nfusion", fillcolor="#FBE3CC"];
  dec  [label="Decoder"];  mask [label="Segmentation\nmask"];

  img -> vit;  prompt -> txt;
  vit -> fuse [label="Q"];  txt -> fuse [label="K, V"];
  fuse -> dec -> mask;
}
```

```bash
python3 "{SKILL_DIR}/modules/tech-diagrams/scripts/render_dot.py" fig1.dot --width 183
python3 "{SKILL_DIR}/scripts/check_export.py" fig1.pdf fig1.svg --width 183
```

浅色填充可选 `#D6E6F2`（蓝）、`#FBE3CC`（橙）、`#D5EDE3`（绿）、`#EFEFEF`（灰）。

常见坑：

- 不写 `size`、`ratio`、`viewport`，它们会连文字一起缩放。宽度交给 `--width`；放不下时脚本会报错，按提示改布局。
- 连线有标签时用默认的曲线或 `splines=polyline`。`splines=ortho` 不支持普通的边标签，`xlabel` 又容易重叠；只在没有边标签时用直角线。
- 需要让节点对齐时用 `{rank=same; a; b;}`；反馈回路的边加 `constraint=false`，避免打乱主流程方向。
- 残差连接和跨层连接用 `style=dashed`，并在图注说明含义。
- 双栏放不下的长流水线，改成 `rankdir=TB` 或拆成两行。

## 时序图

Graphviz 不适合画时序图。用 `figure-standard.md` 的代码基线加这段：

```python
actors = ["User", "Agent", "Retriever", "LLM"]
msgs = [(0, 1, "Ask question", "-"), (1, 2, "Search passages", "-"), (2, 1, "Top-k passages", "--"),
        (1, 3, "Prompt + passages", "-"), (3, 1, "Answer", "--"), (1, 0, "Answer with citations", "--")]
fig, ax = new_figure(89, 12 + 7 * len(msgs))
n = len(msgs)
for i, a in enumerate(actors):
    ax.plot([i, i], [0.2, n + 0.6], color="#A6A6A6", lw=0.5, zorder=0)
    ax.text(i, n + 0.9, a, ha="center", va="center", fontsize=7,
            bbox=dict(boxstyle="round,pad=0.35", fc="#D6E6F2", ec="#4D4D4D", lw=0.6))
for k, (s, t, label, ls) in enumerate(msgs):
    y = n - k
    ax.annotate("", (t, y), (s, y), arrowprops=dict(arrowstyle="-|>", lw=0.7, ls=ls, color="#4D4D4D",
                shrinkA=0, shrinkB=0, mutation_scale=6))
    ax.text((s + t) / 2, y + 0.12, label, ha="center", va="bottom", fontsize=6,
            bbox=dict(fc="white", ec="none", pad=0.3))
ax.set_xlim(-0.6, len(actors) - 0.4); ax.set_ylim(0, n + 1.4); ax.axis("off")
save_figure(fig, "sequence")
```

实线是调用，虚线是返回。参与者不超过 6 个，消息不超过 15 条。
