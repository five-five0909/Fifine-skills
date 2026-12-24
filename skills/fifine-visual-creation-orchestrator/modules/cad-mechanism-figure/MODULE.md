# 机制图、机理图、方法框架图、技术路线图

用 Python 按毫米坐标画"分面板"的机理图，同一份图元导出 DXF、PDF 和 PNG。不用 AI 生图。

适合：讲清方法为什么有效、怎样起作用，需要画出曲线、分布、矩阵、权重、区间这些"看得见的机制"。
不适合：节点加箭头就能说清的图（C4、时序、部署、普通流程图、逐层网络结构），用 `../tech-diagrams/`；数据统计图用 `../nature-figure/`；照片级、手绘式插画和图形摘要插画不接。

## 准备环境

环境是所有项目共用的，先看有没有现成的：

```bash
C="{SKILL_DIR}/modules/cad-mechanism-figure/code"
~/.cache/cad-mechanism-figure/venv/bin/python "$C/setup_fonts.py"
```

能列出字体就可以直接画图。提示找不到文件时才新建（需要 Python 3.12 或更新版本，不要装进系统 Python）：

```bash
python3 -m venv ~/.cache/cad-mechanism-figure/venv
~/.cache/cad-mechanism-figure/venv/bin/python -m pip install -r "$C/requirements.txt"
~/.cache/cad-mechanism-figure/venv/bin/python "$C/setup_fonts.py"     # 查找并链接本机字体
```

**装不上或没有权限时，停下来告诉用户缺什么、要运行哪条命令，不要改用 matplotlib、Graphviz 或生图模型代替**：那样没有 DXF，风格和检查也都不对。`setup_fonts.py` 报缺字体时，按提示安装，或把含字体的目录作为参数再运行一次。仓库不附带字体：先找宋体、黑体、Times、Arial，再找开源替代，都没有就用本机已有的字体。脚本提示用了“本机默认字体”时，字宽会变，出图后按检查结果调整，并在交付时说明实际用了哪种字体。

## 步骤

1. **读原始材料**：公式、算法或代码，不要只读别人的总结。列出"符号 → 含义 → 出处"。材料互相矛盾时先告诉用户，不要自己选一个。
2. **填任务书**：按 `docs/brief-template.md` 写清一句话主线、每个面板回答什么、颜色各代表什么。用户没给的按默认写上并标明。怎样把方法拆成面板见 `docs/thinking.md`。
3. **定规范**：默认 `thesis`。用户指定期刊时，先查该期刊现行的作者指南，再选 `nature` 或 `elsevier`，并按那个宽度和字号重新排版，见 `docs/style.md`。不能只改开关或缩放旧图。
4. **画并检查**：把 `code/template.py` 复制到用户的工作目录再改，优先用 `parts.py` 的零件，需要时看 `docs/engine.md`。完整范例是 `code/aci.py`，成图在 `examples/aci.png`；更多范例见下文“样例”。一条命令出图并检查：

   ```bash
   ~/.cache/cad-mechanism-figure/venv/bin/python "$C/check_fig.py" fig1.py --out .
   ```

   投 Nature 加 `--profile nature`，投 Elsevier 加 `--profile elsevier`。单独运行绘图脚本时才需要 `PYTHONPATH="$C"`。
5. **处理检查结果**：FAIL 必须为 0，WARN 逐条看并说明。
6. **看图**：打开 PNG 整体看一遍，再放大看每个面板。对照任务书核对箭头方向、符号、图例与图中元素。检查器看不出这些错误。
7. **找没参与的 AI 盲读**（能开子任务时）：只给它图，让它复述方法，再与原文公式对照。读错的地方就是图没讲清楚的地方。

## 必须遵守的规则

- **面板之间的每个箭头都写明传了什么**：`flow(f, a, b, '*q*_{t}')`。
- **每条反馈线的每个终点都要说明更新了什么**：有几个终点就调用几次 `feedback(…, label)`。
- **同一对象换面板不换颜色**，也不换符号；每个量带全下标。
- **第一个面板提出的难点，最后一个面板必须给出结果**，最好用同一份数据。
- 数值大小容易读反时，直接写含义，例如"0.8 忘得快 … 0.99 忘得慢"。
- 每个面板画出内部机制，不要只放方框加文字。
- 示意内容写明"示意"，不写成实验结果；用真实数据时写明来源。不为好看改动结构、公式或数值。

## 样例

| 成图 | 源码 | 看什么 |
|---|---|---|
| `examples/aci.png` | `code/aci.py` | 首选范例，符合上面全部规则 |
| `examples/template.png` | `code/template.py` | 空白起点 |
| `examples/fig3_method_zh.png`、`fig3_method_en.png` | `code/arch.py` | 六面板、跨行回流曲线、中英文两版；`_sans` 是无衬线效果 |
| `examples/fig2_roadmap.png` | `code/draw.py roadmap` | 技术路线图的分行排列 |
| `examples/fig1_shift.png` | `code/draw.py mech` | 示意加实测曲线，数据在 `weights_shift.npz` |

图 1 至图 3 保留当时的原稿，写法较早，**不要照抄它们的不足**：图 3 的 e→f 没说明 q_t 怎样加到区间上，指向 e 的反馈没有说明，W₂ 在 c、d 两处颜色不同；英文版有一处标签压到回流曲线。新图从 `template.py` 开始。`prompts/` 是当时的提示词和整理后的版本，可以交给别的 AI 使用。

## 交付

`名称.pdf`（文字可选、字体已嵌入，投稿用）、`.dxf`（继续在 CAD 里改）、`.png`（600 dpi，插入 Word）、绘图脚本，以及图注：写明哪些是示意、哪些是实测，依据哪篇文献的哪个公式。`_outline.pdf` 的文字是轮廓，只在对方打开显示异常时备用，不要拿去投稿。

STEP 三维文件默认不导出；用户要三维展示或雕刻时，另装 `requirements-step.txt` 并设 `CADFIG_STEP=1`。

已验证和没验证的内容见 `docs/verification.md`。
