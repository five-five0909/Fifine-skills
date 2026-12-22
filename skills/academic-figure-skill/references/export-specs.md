# 导出规范

> **BASELINE — COPY VERBATIM（基线，逐字复制）：** 每个生成的脚本都必须包含下面的代码块，放在字体排版基线之后、任何绘图代码之前。

```python
# Academic Figure Skill Export Baseline — COPY VERBATIM
mpl.rcParams.update({
    "pdf.fonttype": 42,         # TrueType font embedding
    "svg.fonttype": "none",     # editable text in SVG
    "savefig.bbox": "tight",    # trim whitespace
    "savefig.dpi": 300,
})

def save_cns_figure(fig, filename):
    """Standard Academic Figure Skill export: vector PDF + 300dpi PNG preview."""
    fig.savefig(f"{filename}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(f"{filename}.png", bbox_inches="tight", dpi=300)
```

```r
# Academic Figure Skill Export Baseline — COPY VERBATIM
save_cns_figure <- function(plot, filename, width_mm = 183, height_mm = NULL) {
  ggsave(paste0(filename, ".pdf"), plot, device = cairo_pdf,
         width = width_mm, height = height_mm, units = "mm", dpi = 300)
  png(paste0(filename, ".png"), width = width_mm, height = height_mm,
      units = "mm", res = 300, type = "cairo")
  print(plot)
  dev.off()
}
```

---

## 格式选择

| 内容类型 | 格式 | 说明 |
|-------------|--------|-------|
| 折线图、散点图、柱状图、箱线图 | PDF、SVG 或 EPS | 矢量元素（线条、文本、形状）必须保持矢量 |
| 热图色块、显微图像、照片 | ≥300 dpi 的 TIFF 或 PNG | 仅限真正的位图内容 |
| 混合内容（矢量坐标轴上有 >100K 个栅格化点的散点图） | PDF，数据层设置 `rasterized=True` | 坐标轴/标签保持为矢量文本 |

**始终交付：**
1. 一个矢量主文件（首选 PDF；期刊指定时用 SVG/EPS）
2. 一个 300 dpi PNG 预览（用于快速查看、聊天分享和稿件草稿）

## Python Matplotlib 导出

```python
# 矢量主文件（可直接投稿）
fig.savefig("figure.pdf", bbox_inches="tight", dpi=300,
            pdf.fonttype=42,    # 以文本形式嵌入 TrueType 字体，而非轮廓
            svg.fonttype="none") # SVG 中文本保持可编辑

# 位图预览
fig.savefig("figure.png", bbox_inches="tight", dpi=300)

# 点数非常多的散点图：
ax.scatter(x, y, s=2, rasterized=True)  # 只栅格化数据层
```

关键 matplotlib rcParams：
```python
mpl.rcParams.update({
    "svg.fonttype": "none",     # SVG 中文本可编辑
    "pdf.fonttype": 42,         # 在 PDF 中嵌入 TrueType 字体
    "savefig.bbox": "tight",    # 裁掉空白边缘
    "savefig.dpi": 300,
})
```

## R ggplot2 导出

```r
# 矢量主文件
ggsave("figure.pdf", width = 89, height = 70, units = "mm",
       device = cairo_pdf, dpi = 300)

# 位图预览
ggsave("figure.png", width = 89, height = 70, units = "mm", dpi = 300)
```

## R ComplexHeatmap 导出

```r
# 矢量主文件
cairo_pdf("heatmap.pdf", width = 183/25.4, height = 120/25.4)
draw(ht)
dev.off()

# 位图预览
png("heatmap_preview.png", width = 183, height = 120, units = "mm", res = 300)
draw(ht)
dev.off()
```

## 各期刊的分辨率要求

| 期刊系列 | 线稿 | 位图/照片 |
|---------------|----------|-------------|
| Nature | ≥600 dpi（线稿），≥300 dpi（照片） | ≥300 dpi |
| Cell | ≥600 dpi（线稿），≥300 dpi（照片） | ≥300 dpi |
| Science | ≥600 dpi（线稿），≥300 dpi（照片） | ≥300 dpi |

**准则：** 拿不准时，线稿按 600 dpi 导出，其他内容按 300 dpi 导出。

## 文件命名约定

- 使用描述性名称：用 `fig1_microbiome_heatmap.pdf`，不用 `figure1.pdf`
- 与稿件中的编号一致：`fig2a_volcano.pdf`、`fig2b_pathway.pdf`
- 补充图：`figS1_quality_control.pdf`
