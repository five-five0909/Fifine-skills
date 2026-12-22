---
name: pstack-arena
description: "让 N 个候选者并行做同一项任务，选出一个作为基础，再把落选者最强的部分嫁接进来。适用于 /pstack-arena、“arena 一下”、“丢进竞技场”，或单次尝试会让非琐碎产物锁定错误形状的场景。"
disable-model-invocation: true
---

# Arena（竞技场）

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

启动任何东西之前，先建一个待办列表，每个阶段一项（定题、分发、交叉评判、选定、嫁接、验证）。

## 阶段 A：定题（Frame）

每个候选者拿到同一份提示词，所以提示词就是契约。

1. 说明每个候选者要产出的产物。
2. 推导评分标准：3 到 6 条具体、可打分的准则，描述*这项*任务做成功是什么样。它是阶段 D 中挑选者的工具。候选者只看得到任务。
3. 从 `~/.cursor/rules/pstack-models.mdc` 的 `arena runners` 行选取执行者，默认为 `claude-fable-5-2-high`、`claude-opus-5-5-high-fast` 和 `gemini-4-neon-xhigh`。值为 `auto` 或 `inherit-parent` 的条目表示父级模型，因此省略 `model` 并启动 `generalPurpose`。如果 Task 工具拒绝某个 slug，就改用同家族中最接近的有效 slug，或去掉这个席位，但至少保留两个执行者，并说明情况。家族按前缀划分，最长匹配优先：去掉开头的 `cursor-` 之后，依次为 `claude-fable-*`、`claude-*` 和 `gemini-*`。其他 slug 的家族是第一个连字符之前的文本。有多个设计方向时启动更多执行者；如果工作受限于生成量而不依赖判断力，就重复使用同一个模型。每个子 agent 的推理级别按 **pstack-poteto-mode** skill 的“子 agent”一节选择。
4. 按 **pstack-principle-separate-before-serializing-shared-state** 原则 skill，给每个候选者独立的输出位置（尽可能用 git worktree，否则用 `/tmp/arena-<slug>/candidate-<n>/`）。

## 阶段 B：分发（Fan out）

在一条消息里启动全部 N 个子 agent，使用 `run_in_background: true`。每个子 agent 都拿到任务、共享背景资料的路径、自己的输出路径，以及这样的要求：产出产物，并附一份简短的理由，说明考虑过哪些替代方案、否决了什么。

如果某个候选者没有产出，就以 N-1 继续，并记录这次缺席。

## 阶段 C：交叉评判（Cross-judge）

阶段 B 的所有候选者完成之后，从 `~/.cursor/rules/pstack-models.mdc` 的 `arena cross-judge pool` 行启动一个只读评委，默认为 `claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh`。评委绝不能与父级来自同一厂商，做这项检查时 Fable 算作 Claude，所以使用第一个来自其他厂商的条目。值为 `auto` 或 `inherit-parent` 的条目表示父级模型。如果你不知道父级的模型，就用第一个真实 slug，并说明没有执行厂商检查。如果 Task 工具拒绝某个 slug，就改用同家族中最接近的有效 slug，再不行就用下一个符合条件的条目，或跳过评委，并说明情况。你在阶段 D 阅读的同时，评委按路径标签，依据每一条准则给每个候选者打分，并推荐一个基础。

## 阶段 D：选定基础（Pick a base）

选定之前，把每个候选者从头到尾读完。逐条对照准则打分，不凭整体感觉；如果运行过阶段 C，就与交叉评委的结果比较。双方在基础上意见一致，选择就得到确认。意见不一致，说明你们中有一方存在偏见，或评分标准有歧义。先读完双方的理由再决定。

选择未来维护者最容易扩展而不破坏不变量的那个基础。两者难分高下时，按“懒惰协议”选择边界更清晰或 API 更小的那个。

## 阶段 E：嫁接（Graft）

把每个落选的候选者再过一遍，找出值得移植到基础上的东西，通常每个候选者只有一两处，不会是大部分内容。按 **pstack-principle-redesign-from-first-principles** 原则 skill 手工融入每一处嫁接，让结果在同一个心智模型下保持连贯。不要机械地粘贴。

如果候选者都收敛到同一种形状，那就是强烈的共识。记录下来，直接交付这个共识形状，不需要嫁接。如果它们差异极大，说明阶段 A 定义得不够清楚。重新定题并重跑，不要把分歧取平均。

## 阶段 F：验证（Verify）

按 **pstack-principle-prove-it-works** 原则 skill，像验证其他任何输出一样验证合成后的产物。如果验证发现了竞技场漏掉的问题，要么是阶段 A 错了（重新定题并重跑），要么是某个候选者抓到了它而你漏掉了嫁接（回到阶段 E）。不要掩盖问题。

## 输出

一份合成后的产物，并附一份简短的合成说明，写明：选了哪个基础及原因，交叉评委的结论（或阶段 C 跳过了评委），每处嫁接及其来源候选者，否决了什么及原因，是否出现收敛或缺席，以及验证结果。
