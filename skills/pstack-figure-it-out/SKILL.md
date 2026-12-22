---
name: pstack-figure-it-out
description: "没有更窄的 playbook 适用时，设计一份可审计的 playbook：大型迁移、雄心勃勃的多部分改动，或需要人离开后回来评审的工作。按任务调整严谨程度，运行假设循环，并记录决策。触发词：/pstack-figure-it-out、“自己想办法搞定”、figure it out。"
disable-model-invocation: true
---

# Figure it out（自己想办法）

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

当任务不匹配任何 playbook 时，就设计一份。写代码之前的交付物就是工作流本身：一系列阶段，按任务调整严谨程度，运用科学方法，并留下一条决策轨迹，让人离开之后回来也能审计。

## 开始

建一个待办列表，第一项是阅读 **pstack-poteto-mode** skill 的“原则”一节。然后把下面的阶段加为待办。

## 阶段 A：定题

先摸清情况，再做承诺。在你能说清以下几点之前，不要开始运行：

- 以可证伪的谓词形式给出完成的定义（**pstack-principle-prove-it-works** 原则 skill）。
- 量化后的范围：大致的单元数和工作量，以及摸底时发现的阻塞项。
- 严谨程度，倾向于偏高。单向门和影响范围大的步骤要更严谨，可逆且低风险的步骤可以放松。严谨指的是关卡和产物，不是“更努力”。

在承诺一次长时间运行之前，先呈现定题结果和取舍。可逆的工作直接推进（**pstack-principle-never-block-on-the-human** 原则 skill），但长达数小时的运行值得设一次检查点。

## 阶段 B：设计工作流

拆解成原子的、可独立落地的单元。风险最大的未知排在最前。脚手架和验证先于功能（**pstack-principle-foundational-thinking** 原则 skill）。

- 先建验证框架再动工，并在改动之前的状态上采集基线，让检查读起来是“旧值对新值”。
- 对于单向门式的设计决策，运行 **pstack-architect** skill（它会运行 **pstack-arena**）。形状已经明确的机械性工作可以跳过。对已经敲定的设计再跑一次 arena 属于过度工程（**pstack-principle-laziness-protocol** 原则 skill）。
- 决定哪些工作分发出去。只在接缝处并行，并给每个 worker 自己的 worktree 或分支（**pstack-principle-separate-before-serializing-shared-state** 原则 skill）。不要过度分发。每个子 agent 的推理级别按 **pstack-poteto-mode** skill 的“子 agent”一节，根据工作内容选择。
- 把设计好的阶段列表写下来。人评审的就是这份列表。

然后执行设计。把它的步骤作为具体条目加进待办列表，放在阶段 C 和阶段 D 的条目之间。每一步都按阶段 C 的循环纪律运行，并让阶段 D 的日志贯穿其中，每完成一步就记一行，不要把整条轨迹留到最后才补。

## 阶段 C：运行循环

每个单元都是一次实验。陈述假设，做最小的改动，在真实产物上对照谓词测量；有推进就保留，没有就回退。应用 **pstack-principle-sequence-verifiable-units** 原则 skill，验证完一个单元再开始下一个，不要把检查攒到最后。

- 通过检查产物来验证，绝不依赖自我报告。如果某样东西过于轻松地通过，先怀疑观察方法，再怀疑系统。
- 给委派出去的工作配一个评委。如果 worker 钻了关卡的空子，就重置并加固契约。如果关卡本身错了，就用单独的改动修好关卡，而不是绕过它。
- 结论只有 VERIFIED（已验证）、NOT VERIFIED（未验证）或 INCONCLUSIVE（无法下结论）。无法下结论不等于通过。不要隐瞒否定结果。

## 阶段 D：保留审计轨迹

通过 **pstack-show-me-your-work** skill 记录这次运行。用到 figure-it-out 的工作通常足够重大，值得把轨迹提交进仓库，让评审者在 PR 里读到。轨迹加上 diff，才能让人回来之后信任这份工作。

## 阶段 E：验证并交还

在真实产品上，而不只是在验证框架里，对照阶段 A 的谓词检查整体。把任何反复出现的纠正编码成关卡、lint 规则、检查或脚本（**pstack-principle-encode-lessons-in-structure** 原则 skill）。

**回复：** 你设计的 playbook、严谨程度及原因、决策轨迹的路径、对照谓词已验证了什么，以及还有什么没有完成。
