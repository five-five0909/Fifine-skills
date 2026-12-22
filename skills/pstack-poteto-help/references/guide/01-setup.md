# 配置 pstack

在这一页，你会安装 skill，选择 pstack 使用的模型，并运行第一项任务。配置只需一条命令和一段简短的对话。

## 安装

安装本中文包：

```bash
npm install github:five-five0909/Fifine-skills
```

它会把 `pstack-*` 文件夹复制到项目中已有的 `.claude/skills/`、`.codex/skills/` 或 `.agents/skills/`。

如果想用英文原版，在 Cursor 聊天中运行 `/add-plugin pstack`；在 Claude Code 中运行 `/plugin marketplace add cursor/plugins`，然后运行 `/plugin install pstack@cursor-plugins`。英文原版的命令没有 `pstack-` 前缀。

在 Claude Code 中，模型规则写入 `~/.claude/rules/pstack-models.md`。[Claude Code 适配表](../../../pstack-poteto-mode/references/claude-code.md)说明了其他差异。

## 选择模型

运行：

```text
/pstack-setup
```

[`/pstack-setup`](../../../pstack-setup/SKILL.md) 检测你能访问的模型，询问推理预算，展示每个角色（代码类委派、判断、评审小组），并询问你想要什么。回答这些问题。它会写入 `~/.cursor/rules/pstack-models.mdc`，这是每个 pstack skill 都会读取的小规则。

默认值与 `large` 预算相同。代码、行文和判断使用 `xhigh` 推理级别的 Opus 5.5，评审小组和蜂群 worker 使用 `high`。没有角色会高于 `xhigh`。在评审小组之外，只有当你为某项任务点名，或同一份说明的两次 Opus 5.5 运行都没通过检查之后，才使用 Fable 5.2。`medium` 把每个角色降一级，`small` 降两级，两者都消耗更少的 token。

你只需覆盖自己在意的部分。规则中没有对应行的角色保持 skill 的默认值。要恢复默认值，删除该角色的行。重新运行 `/pstack-setup` 会保留模型与默认值不同的角色。默认值改变之后，在改变之前写入的规则仍会锁定旧默认值，直到你再次运行 `/pstack-setup`。那次运行会替换它认得的旧默认值，告诉你是哪些，并保留你的其他选择。要去掉它不认得的锁定，先删除该角色的行或整个文件。

你可能想知道使用 Auto 会怎样。把角色设为 `inherit-parent` 或 `auto`，pstack 就会省略子 agent 的 `model` 字段，于是子 agent 继承父级聊天的模型。两个值含义相同，都不是模型 slug。对评审席位角色，值是一个列表，每个条目运行一个子 agent，所以列表长度决定小组规模。配置还会设定 `swarm workers`，它是每个 `/pstack-swarm` worker 的默认模型，除非竞速为每一组指定了模型。

## 接受或拒绝验证方面的提议

配置结束时，`/pstack-setup` 会寻找在项目中证明应用行为的办法，可以是 `verify-*` skill 或现有的框架。如果两者都没有，它会提议一次，用 [`/pstack-create-verification-skill`](../../../pstack-create-verification-skill/SKILL.md) 生成一个。

同意，它就写入 `.cursor/skills/verify-<app>/`，这是一个项目本地的 skill，教 agent 像用户那样操作你的应用。交付之前，它会证明这个 skill 能用。拒绝，配置就继续。你随时可以自己运行 `/pstack-create-verification-skill`。[验证并发布](./06-verify-and-ship.md#创建项目的验证-skill)有深入讲解。

如果你刚接触 pstack，就同意。能检查自己工作的 agent 会一直做到检查通过。不能的 agent 会把每个结果都交回给你手工检查。在整份指南中，验证 skill 的回报最大。

然后配置会提议一次，用 [`/pstack-create-formal-verification-skill`](../../../pstack-create-formal-verification-skill/SKILL.md) 生成形式化验证 skill，项目已有的除外。测试检查的是有人想到要写的情形。形式化验证 skill 检查代码的一个关键性质，例如“一个任务绝不会同时运行两次”，覆盖给定范围内的每种情形。如果你的代码有并发、重试、状态机或解析器，bug 代价高昂而测试很少触及出错的情形，就同意。否则拒绝，情况变化后再运行。[验证并发布](./06-verify-and-ship.md#用形式化验证-skill-证明一个性质)有讲解。

配置完成后，开一个新聊天。模型规则对新会话生效。

## 控制成本

pstack 在子 agent 和评审小组上额外消耗 token。这是严谨的代价。想少花一些：

- 重新运行 `/pstack-setup`，选择更小的推理预算或更便宜的模型。主聊天用强模型，代码角色用更便宜、更快的模型，是不错的搭配。
- 把角色设为 `auto` 或 `inherit-parent`，让它使用聊天自己的模型。
- 缩短评审席位列表。每个条目运行一个子 agent。
- 把 `/pstack-poteto-mode` 留给需要严谨的工作。显而易见的小编辑不需要。

## 运行第一项任务

选一件真实但不大的事，像对同事描述那样描述它：

```text
/pstack-poteto-mode 给这个命令加一个 --json 标志。文本输出保持逐字节不变。两者都要验证。
```

看待办列表。最前面的条目就是匹配到的 playbook 的步骤，对这条提示词来说是“功能开发”playbook。

从这里开始，你可以输入普通的后续消息。想让 `/pstack-poteto-mode` 在整个聊天中保持开启，从 `/` 菜单选中它时按 Option+Enter（Mac）或 Alt+Enter（Windows），而不是 Enter。这会把它变成 [Custom Mode](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode)，每一轮都留在上下文中，直到你退出。Custom Mode 可用于 Agents Window 和 CLI。直接按 Enter 会把 skill 附加到一条消息上，随着聊天推进而淡出。

下一页：[通过 `/pstack-poteto-mode` 分派工作](./02-poteto-mode.md)。
