# 风格与规范

默认是 `thesis`。它是"Nature 式分面板"，**不等于符合 Nature 投稿规范**。

## 三档规范

用环境变量 `CADFIG_PROFILE` 选择。脚本里写 `LETTER`、`TITLE`、`BODY`、`SMALL`、`WIDTH`、`LW[…]`，不写死数字。

| | `thesis`（默认） | `elsevier` | `nature` |
|---|---|---|---|
| 用在 | 学位论文、开题报告、中文期刊 | Elsevier 期刊 | Nature 系列 |
| 宽度 | 180 mm；插入 Word 按版心设 | 90、140、190 mm | 89、120–136、183 mm |
| 最大高度 | 240 mm | 240 mm | 170 mm |
| 字体 | 中文宋体，标题黑体，西文 Times | 同左；全英文图可设 `CADFIG_FAMILY=sans` 用 Arial | Arial，中文黑体 |
| 面板字母、标题、正文、注释 | 11、9.5、8.5、8 pt | 11、9.5、8.8、8.8 pt | 8、7、7、6.7 pt |
| 上下标 | 正文的 0.7 倍 | 0.7 倍，约 6.2 pt | 0.75 倍，不低于 5 pt |
| 线宽 | 0.34–3.5 pt | 0.1–1.5 pt | 0.25–1 pt |
| 文字颜色 | 可以彩色 | 可以彩色 | 一律黑色或白色，由引擎强制 |

换规范必须重排：Nature 版画布更宽、文字更小、文字不能靠颜色区分，所以坐标、分行和标签位置都要重新定，原来靠彩色文字表达的对应关系要改成引线、图例或紧挨着放。用旧图缩放会被检查器报出来。

官方依据（2026-12 查阅，投稿前再看一次）：

- Nature：[图的规格](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)、[制作与导出](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)、[终稿提交](https://www.nature.com/nature/for-authors/final-submission)（线宽 0.25–1 pt，文字不转轮廓）
- Elsevier：[尺寸](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing)（正文约 7 pt，上下标不小于 6 pt）、[类型](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-types)（线宽 0.1–1.5 pt）

其他期刊或会议按它自己的指南：先查尺寸、字体、字号，再选最接近的一档，不够的在脚本里改。

## 颜色

| 名称 | 线 RGB | 底 RGB | 含义 |
|---|---|---|---|
| `OLD` | 190,120,20 | 246,208,164 | 旧数据、原状态、校准 |
| `NEW` | 46,105,176 | 170,198,232 | 新数据、变化后、预测 |
| `CORE` | 98,70,150 | 214,200,234 / 240,234,248 | 核心模块，全图只用一处 |
| `CTRL` | 28,122,120 | 224,241,240 | 控制量、第二层结构 |
| `FLOW` | 31,56,100 | — | 主流程箭头 |
| `ALERT` | 168,62,30 | — | 变化、真值、错误、反馈 |
| `INK` | 45,50,60 | — | 普通线条、数据点 |

换题目时只改"代表什么"，不新增颜色。橙、蓝浅底转成灰度后很接近，所以不能只靠颜色区分，还要配合位置、文字或分界线。

## 线条和面板

- 主流程箭头最粗，面板边框次之，普通线最细；反馈用红虚线。具体数值在 `parts.LW`。
- 面板圆角 3 mm，浅底色加同色系边框。标题在框外上方，写成"这一步做什么"，不写"模块一"。
- 面板间距约 8 mm，放得下箭头和两行两字的说明；箭头两端各留约 0.5 mm。
