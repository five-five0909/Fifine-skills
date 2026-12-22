---
name: pstack-principle-build-the-lever
description: "适用于任何非琐碎的工作，不只是批量工作：编辑、迁移、分析、检查。做一个能完成或证明这件事的工具（codemod、脚本、生成器，或供子 agent 遵循的 skill），不要手工做。这个工具就是评审者可以重跑的产物。触发词：/pstack-principle-build-the-lever、先造工具、build the lever。"
disable-model-invocation: true
---

# 先造杠杆（Build the Lever）

只要工作不是琐碎的，就造一个能完成它的工具（codemod、脚本、生成器或可重跑的检查），而不是手工做。判断标准是“是否琐碎”，不是“是否重复”。只有一两处显而易见的编辑才可以不造工具。

- 第一个单元手工做，然后造工具，并在这个单元上重跑来证明工具正确。让工具可以安全地重跑。
- 确定性的工具胜过分发给多个 agent。确实需要分发时，把做法、验证契约和边界写成一个 skill，让被委派的 agent 只能读、不能改。
- 应用这条原则一定会产出文件。如果 diff 里没有脚本、codemod、生成器或委派用的 skill，就说明你没有应用它。如果这项工作的寿命超过本次会话，就把工具提交进仓库。
- 造能完成或证明这件事的最小脚本，绝不造框架。
