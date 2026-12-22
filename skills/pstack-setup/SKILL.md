---
name: pstack-setup
description: "配置 pstack 每个角色使用哪个模型，以及多大的推理预算。检测你可用的模型，并写入一条始终应用的规则来覆盖 skill 的默认值。触发词：/pstack-setup、“配置 pstack 模型”、“pstack 预算”，或更改 pstack 的模型选择。"
---

# 配置 pstack

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

写入 `~/.cursor/rules/pstack-models.mdc`，这是一条始终应用的规则，为每个角色设定 pstack 的模型。

## 步骤

### 1. 检测可用模型

列举本次会话中可以传给 `Task` 子 agent 的模型 slug。这是可靠的来源。如果 Cursor 还提供了能列出用户可用模型的 API 或 CLI，为了完整，优先使用它。如果一个都检测不到，就请用户粘贴他们能访问的 slug。绝不写入没有确认可用的真实 slug。别名 `inherit-parent` 和 `auto` 始终有效，即使它们不是检测到的 slug。

### 2. 加载当前状态

默认的角色与模型对应关系，就是下面第 5 步展示的规则形状。如果 `~/.cursor/rules/pstack-models.mdc` 已经存在，就读取它，并把其中的 `# budget` 行和各角色的值当作当前选择。否则从默认值开始。如果某一行的角色不在第 5 步里，例如 `hardest tasks`、`architect runners`、`reflect tooling` 或 `why investigators`，它就来自已退役的角色。删掉这一行。

较早的默认值先是在评审席位上放了另一个 Gemini 模型，后来是 `gemini-4-neon-high`。所以在任何规则里，评审席位角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）中的 `gemini-4-neon-high` 条目，或 `gemini-4-neon-*` 以外的 `gemini-4-*` 条目，都是旧默认值。每一个都改为 `gemini-4-neon-xhigh`。处于其他级别的 Gemini 4 Neon 条目是用户的选择，保持不变。告诉用户你替换了哪些条目。

没有 `# defaults: 3` 行的规则来自较早的配置。那次配置为每个角色都写了一行，所以其中有些值是旧默认值，而不是选择。在第 3 步之前，替换这些值：

- `arena cross-judge pool` 列表如果恰好由一个 `claude-fable-*` 条目、一个 `claude-opus-*` 条目和一个 `gemini-*` 条目组成（顺序不限），就改用第 5 步中该角色的列表。Fable 和 Opus 属于同一厂商，所以 Fable 条目能评判的地方，Opus 条目也都能评判。
- `# budget: unlimited` 行改为 `large`，因为没有角色会高于 `xhigh`。
- 如果规则也没有 `# defaults: 2` 行，那么匹配 `grok-*` 的就是旧 slug。`feature, refactoring`、`bug-fix`、`perf-issue`、`hillclimb` 或 `swarm workers` 中的旧 slug，改用第 5 步中该角色的默认值。在评审席位角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）中，恰好由一个 `claude-opus-*` 条目和一个旧 slug 组成的列表（顺序不限），改用第 5 步中该角色的列表。在其他列表中，每个旧 slug 改为 `claude-opus-5-5-high-fast`。

其余每个值都是用户的选择，保持不变，包括任何其他角色中的旧 slug，以及每个 `inherit-parent` 或 `auto` 值。告诉用户你替换了哪些值。

### 3. 预算、映射与确认

**（a）询问预算。** 优先使用 AskQuestion，而不是自由文本。提供以下三个选项，标签原样使用；如果规则记录了当前预算，就说明是哪一个。没有规则时，说明 `large` 与 skill 默认值一致。

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**（b）应用预算。** 从 skill 默认值构建工作表；重新运行时，保留你按家族、列表或别名（`inherit-parent`、`auto`）改过的角色。家族以 **pstack-arena** skill 阶段 A 的定义为准，所以 Fable 自成一个家族。每个角色都有一个目标推理级别，即其默认级别按预算移动之后的结果。在 `xhigh` > `high` > `medium` > `low` 这个阶梯上，`large` 保持不变，`medium` 降一级，`small` 降两级。没有角色会高于 `xhigh`，已在阶梯底部的目标保持不动。大多数默认值是 `xhigh`，每个预算标签写的就是它们会落在哪一级。把角色中每个真实 slug（包括评审席位条目）的级别标记设为该角色的目标。级别标记是最后一段，如果末尾是 `fast`，则是它前面的一段。如果结果不是检测到的 slug，就使用同家族中检测到的、级别不高于目标的最高级 slug；如果没有，就把该角色标为需要选择。`inherit-parent` 和 `auto` 不变。所以 `medium` 把 `claude-opus-5-5-xhigh-fast` 变成 `claude-opus-5-5-high-fast`，把 `claude-opus-5-5-high-fast` 变成 `claude-opus-5-5-medium-fast`；`small` 则分别变成 `claude-opus-5-5-medium-fast` 和 `claude-opus-5-5-low-fast`。Opus 5.5 始终使用它的 `-fast` slug，所以每个 Opus 5.5 的值都以 `-fast` 结尾。Fable 5.2 和 Gemini 没有 fast slug，所以绝不要写。Gemini 4 Neon 的 slug 从 `low` 到 `xhigh`，没有 `max` 或 `fast`，所以它的席位使用 `gemini-4-neon-xhigh`，即它的最高级 slug。评审席位角色中的 Gemini 4 Neon 条目使用自己的目标，即 `xhigh` 按预算移动的结果，所以 `large` 保持 `gemini-4-neon-xhigh`，`medium` 写入 `gemini-4-neon-high`，`small` 写入 `gemini-4-neon-medium`。

**（c）展示角色并确认。** 展示每个角色及其模型，把不在检测集合中的真实 slug 标为需要选择。同时列出第 2 步删掉的每一行。询问是照此接受，还是更改特定角色，提供的选项是检测到的 `xhigh` 及以下的模型，加上 `inherit-parent` 和 `auto`（两者都表示：该角色使用父级聊天的模型，Auto 用户就是这样保持使用 Auto 的）。优先使用 AskQuestion，而不是自由文本。对评审席位角色（arena runners、interrogate reviewers），值是一个列表，每个条目（包括别名条目）运行一个子 agent，所以列表长度决定数量。`arena cross-judge pool` 也是列表，但 Arena 只运行一个评委。它只按列表顺序尝试与父级不同厂商的值，所以要按偏好排序。Fable 和其他 Claude 模型属于同一厂商。`inherit-parent` 或 `auto` 值绝不担任评委。`swarm workers` 是每个 worker 的默认模型，除非竞速或比较为每一组指定了其他模型。

### 4. 校验

写入的每个真实 slug 都必须在检测集合中，且不高于 `xhigh`。`inherit-parent` 和 `auto` 始终通过。如果选中的真实 slug 不可用，就停下来重新询问。

### 5. 写入规则

写入 `~/.cursor/rules/pstack-models.mdc`，包含 `alwaysApply: true`、`# defaults: 3` 行、一行带有所选标签及其对应级别的 `# budget`，以及每个角色一行，使用与 pstack-poteto-mode 相同的标签。覆盖整个文件，让重复运行保持幂等。角色标签、`# defaults` 和 `# budget` 行会被其他 skill 逐字读取，不要翻译。形状：

```
---
description: pstack 各角色的模型选择（覆盖 skill 默认值）
alwaysApply: true
---
# pstack 模型配置。每个角色一行。删除一行即回退到 skill 默认值。
# 值为 `inherit-parent` 或 `auto`：该角色使用父级聊天模型（省略 Task 的 `model`，启动 `generalPurpose`）。评审席位列表中的别名条目仍计入分发数量。
# defaults: 3
# budget: large (xhigh)
feature, refactoring: claude-opus-5-5-xhigh-fast
bug-fix: claude-opus-5-5-xhigh-fast
perf-issue: claude-opus-5-5-xhigh-fast
hillclimb: claude-opus-5-5-xhigh-fast
judgment and prose: claude-opus-5-5-xhigh-fast
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
```

### 6. 确认

告诉用户规则已写入，并且对新会话生效。重新运行本 skill 会更新它。

### 7. 提议创建验证 skill（可选）

检查项目是否有办法驱动真实应用来取得证明（一个 `verify-*` skill，或现有的框架）。如果没有，提议一次：“要不要一个项目本地的验证 skill，让 agent 能像用户那样操作应用，证明改动有效？我可以用 /pstack-create-verification-skill 生成一个。”用户同意，就调用 `/pstack-create-verification-skill`（无论 pstack 安装在工作区、用户目录还是插件里都能解析）。用户不同意，就继续，不要催促。

### 8. 提议创建形式化验证 skill（可选）

检查项目是否已有形式化验证 skill（对代码运行模型检查器、证明或其他验证器的项目 skill）。如果没有，提议一次：“要不要一个形式化验证 skill，让 agent 能证明你的代码的某个关键性质在范围内的每种情形下都成立，而不只是测试触及的情形？我可以用 /pstack-create-formal-verification-skill 生成一个。”用户同意，就调用 `/pstack-create-formal-verification-skill`（无论 pstack 安装在工作区、用户目录还是插件里都能解析）。用户不同意，就继续，不要催促。
