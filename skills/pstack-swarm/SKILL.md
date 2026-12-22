---
name: pstack-swarm
description: "并行分发 N 个 worker，收齐结果，返回一份报告。触发词：/pstack-swarm、“swarm 一下”，或需要并行覆盖、竞速、车轮式检验和探索时。"
disable-model-invocation: true
---

# Swarm（蜂群）

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

## 开始

启动任何东西之前，先建一个待办列表，每个阶段一项。

1. 定题
2. 分发
3. 汇总
4. 汇报

## 阶段 A：定题

1. 说明完成的谓词，以及蜂群必须返回的产物或报告。
2. 选择形状。切分成片，让 N 个 worker 用相同的说明竞速，或两者混合。竞速或混合形状要在启动之前声明 `first pass`（首个通过）、`rank all`（全部排名）或 `best-of`（择优）。
3. 从 `~/.cursor/rules/pstack-models.mdc` 的 `swarm workers` 行选取 worker 模型。如果规则或该行缺失，使用 `claude-opus-5-5-high-fast`。值为 `auto` 或 `inherit-parent` 时，省略 `model`，让 worker 使用父级模型。如果 Task 工具拒绝某个 slug，使用默认值并说明。如果默认值也被拒绝，就从错误信息中选同家族最接近的有效 slug。做模型竞速时，预先写明每一组的模型。每个子 agent 的推理级别按 **pstack-poteto-mode** skill 的“子 agent”一节，根据工作内容选择。
4. worker 需要写入时，给每个 worker 自己的可写输出。如果 worker 要验证或测量提交，每份说明都写明确切的 SHA。测量类说明还要写明方法（样本数、一个样本是什么、顺序）。worker 要把两者都记录在结果里。

## 阶段 B：分发

在一条消息里启动全部 N 个 worker，使用 `subagent_type: generalPurpose`、`environment: "cloud"`、`run_in_background: true` 和第 3 步选定的模型；`auto` 或 `inherit-parent` 时不设置模型。只有当 worker 需要访问用户电脑上的东西时，才使用 `environment: "local"`。

如果 worker 必须从某个已推送的非默认分支开始，传入 `cloud_base_branch`。

每份说明都要能独立成立。包括目标、范围、确切的切片或竞速组、如何验证，以及汇报什么。报告使用 `PASS`、`ISSUES` 或 `BLOCKED`，并附证据。能证明缺陷的 worker 报告 `ISSUES`，并列出它能证明的每个问题，而不只是第一个。

如果某个 worker 缺席，就以 N-1 继续，并记录下来。

## 阶段 C：汇总

读取最终结果。如果某个结果没有记录说明中写明的 SHA 和方法，就丢弃它，并把该 worker 重新启动一次。第二次仍然缺失，就记为缺口。缺口不算通过。做覆盖时，每个必需的切片都要有结果。做竞速时，应用预先声明的选择规则：首个通过、全部排名或择优。不要粘贴 worker 的原始输出。

## 阶段 D：汇报

在聊天中返回一份合并后的报告，包含结果表、每个问题一行的说明、缺口或缺席，以及使用了竞速时的规则。
