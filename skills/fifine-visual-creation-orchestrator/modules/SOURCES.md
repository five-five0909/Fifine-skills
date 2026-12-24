# 模块来源

五个模块原是独立 skill 或工具包，现作为本 skill 的内部模块。入口文件从 `SKILL.md` 改名为 `MODULE.md`，避免被当成单独的 skill 安装。

| 模块 | 上游 | 许可 | 主要改动 |
|---|---|---|---|
| `nature-figure` | 源自 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 的绘图脚本 | 上游包未附许可证文件 | 尺寸、字号、配色、导出统一到 `references/figure-standard.md`；不再为选 Python/R 停下提问 |
| `scientific-figure-making` | 源自 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) | 上游包未附许可证文件 | 定位改为幻灯片和报告用图 |
| `academic-figure-skill` | [TingxiYu/academic-figure-skill](https://github.com/TingxiYu/academic-figure-skill) | 见 `academic-figure-skill/LICENSE` | 去掉把 PNG 贴进画布的拼图方式；预览图压缩；移除安装适配器和维护用脚本 |
| `tech-diagrams` | [smwitkowski/tech-diagrams](https://github.com/smwitkowski/tech-diagrams) | 见 `tech-diagrams/LICENSE` | 默认改为 Graphviz 矢量输出；Gemini 只在用户点名时用 |
| `cad-mechanism-figure` | 仓库作者自制的 CAD 机理图工具包 | 同本仓库 | 规范分三档并限制线宽；STEP 默认关闭；不附带字体，依次用本机原字体、开源替代、本机默认字体；检查器增加缺字形、箭头说明和交付文件检查 |

前四个模块改动前的原始版本见仓库提交 `c6db9e2`。
