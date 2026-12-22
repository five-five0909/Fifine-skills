---
name: pstack-statechart
description: "用 TLC 检查 TLA+ 模型，或检查 Lean 4 证明，并画成 Mermaid 图。TLA+ 汇报最短 bug 路径；Lean 4 汇报用平实语言写的引理图、证明树、缺口、失败步骤、原生代码和自定义公理。触发词：/pstack-statechart、状态图、TLA+、Lean 4 证明图。"
disable-model-invocation: true
---

# Statechart（状态图）

用操作者的语言，画出一个 TLA+ 系统如何在状态之间移动，或一个 Lean 4 证明如何成立。

## 运行

`scripts/statechart` 用以下任一运行时执行 `scripts/statechart.ts`：Node 22.18 到 22.x、Node 23.6 或更高、Bun 1.1.5 或更高、Deno 2.0 或更高。在原生 Windows 上，用 Node 22.18 到 22.x，或 Node 23.6 或更高，运行 `node --disable-warning=ExperimentalWarning <skill dir>/scripts/statechart.ts`。第一个位置参数决定使用 TLA+ 模式还是 Lean 4 模式。两种模式下，`--out DIR` 都必须是新目录或空目录。脚本的命令行输出、`report.md` 和图例是英文，汇报时用操作者的语言转述。

### TLA+ 模型

在仓库之外的临时文件夹中工作，写一份 TLA+ 规格及其配置，然后运行：

```sh
<skill dir>/scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

第一次运行 TLA+ 会用 mise 安装 TLC 和 Java，需要网络访问。`--tactics` 只适用于 `.lean` 文件，用在 `.tla` 输入上会以 2 退出。

### Lean 4 证明

对锁定为 Lean `v4.34.1` 的 `.lean` 文件，或没有 `lean-toolchain` 的独立 `.lean` 文件运行：

```sh
<skill dir>/scripts/statechart FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

- `THEOREM` 接受完整的声明名，或 `FILE.lean` 中唯一的点分后缀。unsafe 声明和非定理的定义以 2 退出。
- 把 `--out` 指向仓库之外的临时文件夹，让图表不进入你的检出目录。没有 `--out` 时，输出写到 `FILE.lean` 旁边的 `<short-theorem>-proof`。
- `--view FILE` 把一个平实语言的视图模块应用到 `lemmas.mmd` 和 `proof.mmd`。
- `--tactics` 在 `proof.mmd` 的方框中显示原始的 Lean tactic 行。
- `--config` 只适用于 TLA+ 规格，用在 `.lean` 输入上会以 2 退出。
- 工具链查找依次检查 `LEAN_SYSROOT`，然后从包根目录检查 `PATH` 上的 `lean` 和 `lake`，最后是 `mise` 锁定安装的 `http:lean` `v4.34.1`。解析到的每个二进制都必须报告 `v4.34.1`。任何其他锁定或版本都以 2 退出。
- 在 Lake 包上运行时会就地调用 `lake setup-file`。`lake setup-file` 会写入被 gitignore 的 `.lake/` 文件夹，并可能在包没有 `lake-manifest.json` 时创建它。先把 Lake 包复制到临时文件夹，让 `.lake/` 不进入你的检出目录。

## TLA+ 工作流

### 写规格

- 把操作者同意的每条规则写成一个 `INVARIANT`。规则可以检查一个屏幕、一个结果、一个存储值或一条消息。规则需要什么变量就加上，绝不为了让规则成立而削弱它。
- 把 `Next` 写成动作的析取，例如 `YouPressPlay \/ YouPressStop`。否则 TLC 会把每一步都命名为 `Next`。
- 没有出口的状态会违反 `NoDeadlock`，即使它是合法的结束状态。如果已有 `INVARIANT` 或 `PROPERTY` 使用了 `NoDeadlock` 这个名字，规则名就是 `CHECK_DEADLOCK`。在 `Next` 中加一个结束状态的空动作，例如 `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`，并在 `step()` 中给它加标签。

### 选择 TLA+ 图

把操作者的状态标签、箭头标签、阶段、颜色和标题放进一个 `--view FILE` 模块。它导出的 `state(vars)` 决定图的形状：

- 返回字符串，画平面图：`export const state = (v) => (v.paid ? "Paid" : "Paying");`
- 返回数组，画父状态：`export const state = (v) => v.main.split(".");`
- 返回对象，每个键画一个并行区域：`export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

用操作者看到或关心的东西给状态命名，例如“付款中”或“持有租约，写入待完成”，不出现变量名。在 `vars` 中，TLA+ 序列是键从 1 开始的对象，所以 `v.pc[1]` 就是 `pc[1]`。集合是数组。

导出 `step(action, from, to)`，依据 TLC 动作名和前后的 `vars` 给箭头加标签。写操作者看到发生了什么，例如“你按下播放”或“连接失败”，不出现代码或 TLA+ 动作名。两个动作产生相同的图上转移时，给它们相同的标签，让它们共用一个箭头。

某一步需要条件时，用操作者的话写在方括号里，追加在后面，例如 `你按下播放 [文件加载期间]`。在区域图中，不写涉及其他区域的方括号。命令会自动添加其他区域的条件，例如 `[when Offline]`，而自定义的方括号会覆盖它们。如果某个没有标签的值决定了目标状态，就在标签中写出结果，例如“读取名单失败”。

视图还可以导出三个可选属性：

- `group(vars)` 返回阶段名。如果一个图上状态的多个模型状态属于不同分组，这个图上状态就没有颜色。
- `colors` 把每个分组名映射到 `blue`、`orange`、`purple`、`yellow`、`teal`、`tan` 或 `pink`。
- `title` 设置图的标题。

让 `state()`、`group()` 和 `step()` 只依赖它们的参数。命令对每个模型状态最多调用一次 `state()` 和 `group()`，对每一步最多调用一次 `step()`，并在图和 `report.md` 中复用这些结果。

停留在同一个状态标签内的步骤，图上会省略。操作者必须看到这样的步骤时，就把标签拆开。

目标是 20 个箭头以内。先让 `state()` 的标签更粗。合并行为相似的值，去掉操作者不需要的细节，例如返回后什么也不改变的进行中调用。保留 bug 路径上的每个状态和每个标记。绝不把 `breaks` 状态变成 `mayBreak`，也不合并违反不同规则的状态。如果图仍然太繁杂，就让 `step()` 对不需要的步骤返回 `null`，例如通用的重置或重复的箭头。隐藏步骤时遵守四条规则：

- 让每个图上状态仍能从某个起始状态沿箭头到达。
- 模型中能继续走步的每个图上状态，至少保留一个向外的箭头。
- 一个箭头背后的步骤要么全部隐藏，要么都不隐藏，这样就不会收窄它的条件。
- 在交接中列出隐藏的步骤。

### 解读 TLA+ 报告

- 当一个状态背后的每个模型状态都违反规则时，它得到 `breaks`；只有一部分违反时，得到 `mayBreak`。图例按标记列出被违反的规则，并把多条规则合并到一个标记上，所以要在交接中说明哪个状态违反哪条规则。在区域图中，如果包含某个状态的每种区域状态组合都可能违反规则，这个状态就得到标记。如果某个组合可能违反规则，而其中没有任何状态带标记，那么该组合中的每个状态都得到标记。
- TLC 会越过违规状态继续探索，所以图中包含 bug 之后的状态，无界模型可能永远运行下去。保持常量较小，或添加 `CONSTRAINT`。
- 使用 `VIEW` 或 `SYMMETRY` 时，TLC 把等价状态折叠为一个代表。箭头可能指向该代表，而不是这一步到达的状态，`report.md` 会注明这种情况。
- TLC 会对越过 `CONSTRAINT` 或 `ACTION_CONSTRAINT` 的状态检查规则，但不会探索它们，也不会检查它们是否死锁。只有当最短 bug 路径在那里结束时，图才会画出越界状态，`report.md` 会给出那条路径。TLC 还会在被 `ACTION_CONSTRAINT` 排除的步骤之后检查规则，即使另一条路径也能到达下一个状态。只有当最短 bug 路径以被排除的步骤结束时，图才会画出它。
- 命令用一个 worker 按原样的配置运行 TLC。当某条规则被违反时，它去掉这条规则并重跑 TLC，直到没有规则被违反。第一次违反之后的重跑在 100,000 个不同状态处停止。如果某次重跑触及上限或因错误停止，`report.md` 会在 “Rules not checked” 下列出跳过的规则，图中不给它们加标记。这些规则可能成立，也可能被违反。要检查它们，就从配置中移除已被违反的规则，或缩小模型。因为上限模块会改变 TLC 的变量顺序，`PROPERTY` 的重跑可能返回不同的反例。
- `tlc.out` 保存 TLC 在原样配置上的输出。如果图中省略了某条被违反规则的 bug 路径，`tlc-RULE.out` 保存找到它的那次运行的输出。当 Java 使用 `-XX:+UseParallelGC` 运行而 TLC 重复它的第一条警告时，`tlc.out` 只记录一次该警告，因为 TLC 会从 `-tool` 输出中省略重复项。

## Lean 4 工作流

一次运行会对 `FILE.lean` 做一次展开（elaborate），并向 `--out` 写入最多四个文件：

- `lemmas.mmd` 画出定理依赖的 `flowchart TD`，上限 60 个节点。每个引理先显示其文档字符串摘要（在词或分句边界处截断），下面是它的短名，图例注明 `Arrows mean uses`（箭头表示使用）。实线边只跨越编译器辅助声明。标注 `via def` 的虚线边跨越用户的定义、opaque 或归纳类型。粗边标出最短的未证明路径。
- 定理有 tactic 步骤时，`proof.mmd` 画出证明树的 `flowchart TD`，上限 40 个块。方框省略类型和绑定器前言，并从嵌套拆分中去掉重复的父级前缀，例如 `mp.`。它们把标准的 Lean 情形标签 `mp`、`mpr`、`inl`、`inr`、`zero`、`succ`、`nil`、`cons`、`true` 和 `false` 翻译成平实的英文。没有 `--tactics` 时，方框省略原始 tactic 脚本，显示声明、新的局部假设、调用的引理和结果：`Proven`（已证明）、`Unproven gap (sorry)`（未证明的缺口）、`Failing step`（失败步骤）、`Open goal`（未完成目标）或 `Depends on unproven gap`（依赖未证明的缺口）。
- `report.md` 列出审计结论、最短的未证明路径、完整的公理列表，每个块未截断的假设、目标和 tactic 脚本，引理陈述，以及限定在目标定理范围内的 Lean 诊断。
- `facts.json` 保存来自 `scripts/lean/Extract.lean` 的 `format: 1` JSON。

### 写 Lean 4 视图

把平实语言的标题、声明摘要、分组名和分支描述放进一个 `--view FILE` 模块：

- `title` 是字符串或 `{ lemmas?: string, proof?: string }`。
- `lemma(info)` 返回平实语言的字符串、`{ label, group?, hide? }`、用于隐藏没有问题的辅助引理的 `null`，或 `undefined`。
- `group(info)` 返回用来替换原始模块名的平实语言子图标题、`null` 或 `undefined`。
- `branch(info)` 为证明树节点返回平实语言的字符串或 `{ label, detail? }`。`info` 带有稳定的 `id` 值，例如 `"root"` 和 `"root.0"`，以及 `goal`、`newHyps`、`tactics`、`lemmas`、`status`、`caseTag`、`rawCaseTag`、`depth`、`isRoot`、`isLeaf` 和 `times`。当 `times > 1` 折叠了目标不同的分支时，`info.goal` 为 `""`，`info.newHyps` 为空。
- `caseLabel(tag, info)` 为拆分的分支返回平实语言的边标签，或 `undefined`。

编译器强制执行三条可靠性规则：

- 视图绝不能隐藏目标定理、任何带 `sorry` 或失败步骤的节点、任何自定义公理、任何原生计算节点，或任何依赖未证明缺口或公理的引理。如果视图试图隐藏其中之一，命令以 2 退出。
- 视图绝不能改变信任类别，也不能把未证明的分支变成绿色。状态类别、红色或琥珀色的形状、粗边和信任徽标始终来自 Lean 的事实。
- 当视图隐藏一个没有问题的辅助引理时，编译器会跨过它桥接传递依赖边，保留全部公理，使 `checkAxioms` 仍与 `Lean.collectAxioms` 一致，并在图例和 `report.md` 中记录隐藏数量。

### 退出码与信任边界

- 退出码 `0` 表示证明已闭合，且最多只使用 `propext`、`Classical.choice` 和 `Quot.sound`。
- 退出码 `1` 表示有审计发现：`sorry`、目标定理中的失败步骤、未完成的目标、未经检查的原生代码（例如 `native_decide` 或 `Lean.ofReduceBool`），或自定义公理。
- 退出码 `2` 表示参数无效、`--view` 导出有误或违反可靠性规则、不支持的 Lean 锁定版本、带 `module` 头的文件、定理缺失或有歧义，或 `checkAxioms` 或 `checkTree` 不变量失败。
- 退出码 `130` 或 `143` 表示 `SIGINT` 或 `SIGTERM` 停止了运行，杀掉了 worker 进程组，并且没有写入任何内容。

tactic 提取会展开包中的代码，所以 Lean 图用来解释证明，不能代替独立的构建或公理验证关卡。

## 展示图表

TLA+ 展示 `chart.mmd`；Lean 4 先展示 `lemmas.mmd`，再把 `proof.mmd` 作为可选的深入内容。都用 `mermaid` 代码块展示。

对于 TLA+，图的预算是 500 个状态，由 TLC 在原样配置上统计。超过 500 个状态时，命令只画 bug 路径；如果没有规则被违反，就不写 `chart.mmd`。它仍会检查每条规则，`report.md` 会给出状态数和每条 bug 路径。要画出整张图，就缩小模型。

操作者想要图片，或图太大、无法以文本阅读时，按 `references/render.md` 用 Pele 渲染图表。除非操作者要求，不要使用其他渲染器。

## 交接

把每张图、它的 Mermaid 文本，以及在新的 `--out` 文件夹中重新生成这些文件的命令交给操作者。

- 对于 TLA+，每个 bug 加一行，写明规则、操作者对该规则的表述，以及来自 `report.md` 的编号路径。说明模型遗漏了什么，以及 `--view` 隐藏了哪些步骤。
- 对于 Lean 4，以平实语言的引理图 `lemmas.mmd` 开头，把 `proof.mmd` 作为可选的深入内容。列出每条未证明的路径和 `report.md` 中的退出结论，并注明 `--view` 隐藏的辅助引理。

如果 TLA+ 模型描述的是代码，就把每条 bug 路径作为测试或真实复现，在真实代码上重放，每个动作一步。如果某个 bug 没有出现，在证明相反之前，先认定是模型错了。
