# R PNG 渲染规则

三条强制规则。跳过任何一条都会产出低质量的 PNG，这是 Academic Figure Skill 中排名第一的反复出现的 bug。

## 1. PNG 用 `png(type="cairo")`，不用 ggsave

ggsave 无法把 `type="cairo"` 传给底层设备。始终使用：
```r
png("output.png", width=2.559, height=2.559, units="in", res=300, type="cairo")
print(plot)
dev.off()
```

PDF 则应当使用 ggsave 配合 cairo_pdf：
```r
ggsave("output.pdf", plot, width=183, height=85, units="mm", device=cairo_pdf, dpi=300)
```

## 2. 调用 png() 前关闭 showtext_auto()

showtext 会把文本字形转换为矢量路径。在 PDF 输出（矢量）中这没有问题，因为路径可以无限缩放。在 PNG 输出（位图）中，路径在 183mm 画布上以 300dpi 栅格化，会产生锯齿状的文本边缘。Cairo 的原生字体渲染器能产生平滑的抗锯齿字形。

```r
showtext_auto(FALSE)
png("output.png", ..., type="cairo")
print(plot)
dev.off()
showtext_auto(TRUE)  # 为后续绘图重新启用
```

如果脚本中从未启用 showtext_auto（没有 `showtext_auto()` 调用），跳过禁用步骤。关键在于：调用 `png(type="cairo")` 时，showtext 绝不能处于启用状态。

## 3. 尺寸与规格一致

绝不要在 R 的 `png()` 调用中硬编码 `width=4, height=4`。宽度和高度必须与组合引擎给出的 panel 规格一致。以 300dpi 的 65mm panel 为例：

```python
# Python — 由 compose.py 提供
spec = {"width_mm": 65, "height_mm": 65, "dpi": 300}
r_call = compose.r_png_device(spec, "panel_output.png")
# → png("panel_output.png", width=2.559, height=2.559, units="in", res=300, type="cairo")
```

## 为什么有这三条规则

在 Windows 上，R 默认的 `png()` 设备使用 GDI 渲染后端，对 < 8pt 的文本没有抗锯齿。Cairo 的文本质量与 Python 的 FreeType/Agg 相当。(1) Cairo 设备 + (2) 原生字体渲染 + (3) 尺寸精确匹配，三者结合可确保 R panel 与 Python panel 在最终组合图中的渲染效果一致。
