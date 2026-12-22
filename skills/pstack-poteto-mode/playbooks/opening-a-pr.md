### 开 PR（Opening a PR）

在其他每个 playbook 的末尾调用。

在从主干拉出的 git worktree 中工作，不让无关的工作混入。rebase 成小而可落地的提交。提交之前，对 diff 运行 `cursor-team-kit` 的 `/deslop`。

标题：`type(scope): subject`，如果有某个真实符号承载了这项改动，就写出它。正文：一分钟能读完的简报，40 行以内，按顺序使用以下 `##` 标题，没有内容的去掉：`## Why`、`## What changed`、`## Scope`、`## Tradeoffs`（只写评审者否则会问起的被否决方案）、`## Blast Radius`、`## Verification`。

后续工作通过基础分支堆叠。PR 以可评审状态打开，通过本次运行的 PR 工具并设 `draft: false`。没有这种工具时，使用不带 `--draft` 的 `gh pr create`，或在 Origin 的 CLI 能解析该仓库时使用 `origin pr create --status open`。开 PR 不会启动照看。
