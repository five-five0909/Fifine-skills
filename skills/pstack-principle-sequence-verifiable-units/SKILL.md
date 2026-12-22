---
name: pstack-principle-sequence-verifiable-units
description: "适用于多步骤工作（批量清理、迁移、一连串相似编辑），以及如何堆叠提交和 PR。把工作拆成每个都以可验证状态结束的小单元，先检查一个再做下一个，并安排好交付顺序，让这个序列本身就能向评审者证明工作正确。触发词：/pstack-principle-sequence-verifiable-units、可验证单元、sequence verifiable units。"
disable-model-invocation: true
---

# 把工作排成可验证的单元（Sequence Work into Verifiable Units）

把工作排成一个个小单元，每个都以你能检查的状态结束，当前单元没有变绿就不要前进。

在批量清理、迁移或一连串相似编辑中，每个单元都是一个闭环：已知良好的状态、一处改动、运行检查、继续。即使编辑是由工具完成的，也要对每个单元运行检查。

按能证明工作正确的顺序交付：先是失败的测试，再是修复。先做减法，再做重塑。先有基线，再有处理。每个提交都能独立落地。
