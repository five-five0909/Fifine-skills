# 在 Claude Code 中使用 pstack

pstack 的 skill 使用 Cursor 的名称。在 Claude Code 中，每个会话读一次本文件，然后用下面的表格映射 skill 中的每个 Cursor 名称。`<skills>` 指存放各个 `pstack-*` 文件夹的目录，例如 `.claude/skills/`。如果某个 Cursor 字段没有对应的行，就去掉它并说明。绝不传入工具 schema 会拒绝的字段或值。其他宿主（例如 Codex）没有现成的映射表，按同样的思路换成该宿主实际提供的工具，没有对应物的步骤就跳过并说明。

## 工具

| Cursor | Claude Code |
| --- | --- |
| `Task` | `Agent` |
| `AskQuestion` | `AskUserQuestion`。在 `-p` 模式下没有它，所以用纯文本询问。 |
| 打开待办列表，或把步骤复制进待办列表工具 | 会话提供 `TodoWrite` 就用它。否则把列表写在回复里，每个阶段更新。 |
| 运行另一个 pstack skill（`/pstack-<name>` 或“**pstack-<name>** skill”） | `Read` `<skills>/pstack-<name>/SKILL.md` 并照做。`Skill` 工具会拒绝大多数 pstack skill。告诉用户输入命令时，写 `/pstack-<name>`。 |
| `Grep`、`Glob` | 会话没有 `Grep` 或 `Glob` 时，用 `Bash` 配合 `rg`。 |

## 子 agent 字段

| Cursor | Claude Code |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`、`comment-sicko` | 本中文包不注册这两个 agent 类型。使用 `general-purpose`，并让它先阅读 `<skills>/pstack-poteto-mode/references/poteto-agent.md` 或 `<skills>/pstack-no-comments/references/comment-sicko.md`。 |
| `poteto-agent` 文件中的 `model:` 行 | 它是 Cursor 的 slug。启动这类子 agent 的每次 `Agent` 调用，都要按“模型”表映射后传入 `model` 和 `effort`，绝不让这个 slug 到达 API。 |
| `readonly: true` | `subagent_type: "Explore"`。它保留 `Bash`，所以说明中还要写“不要编辑文件”，事后由你检查 `git status`。 |
| `readonly: false` | `general-purpose`。它保留会话的 MCP 服务器。 |
| `environment: "cloud"` | `isolation: "worktree"`。写明 worker 要检出的分支或提交。 |
| `environment: "local"` | 省略。 |
| `cloud_base_branch: <b>` | 告诉 worker 先检出 `<b>`。 |
| `run_in_background: true` | 省略。子 agent 默认在后台运行，完成时会通知你。 |
| `resume` | 启动新的 agent，把先前的结果粘贴进它的说明。 |
| `file_attachments` | 在说明中列出路径。 |

## 模型

| Cursor | Claude Code |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`，例如 `claude-opus-5-5-xhigh` | `model: "opus"` 和 `effort: "xhigh"`。`model` 只接受 `opus`、`sonnet`、`haiku`、`fable`。去掉 `-fast`。 |
| `gemini-*` 或其他非 Claude 的 slug | 省略 `model`，让 agent 使用会话模型，并说明。 |
| `auto` 或 `inherit-parent` | 省略 `model`。 |
| `pstack-models.mdc` 规则，即 `~/.cursor/rules/pstack-models.mdc` | `~/.claude/rules/pstack-models.md`。Claude Code 会把它加载进每个新会话，所以其中的角色行已经在上下文里。如果不在，就读这个文件。如果文件或该角色的行缺失，使用 skill 的默认 slug。 |
| 形如 `<model> <effort>` 的角色值，例如 `opus high` | `model: "opus"` 和 `effort: "high"`。 |

## pstack-setup

Claude Code 会把 `~/.claude/rules/` 中的每个 `.md` 文件加载进每个新会话，所以 `pstack-setup` 把规则写在那里。按它的步骤执行，并做以下改动：

- 检测。检测到的模型就是 `Agent` 工具 schema 列出的 `model` 值，每个都带有其 `effort` 值中的一个级别。把真实模型写成 `<model> <effort>`，例如 `opus xhigh`。级别是最后一段，所以预算步骤可以按原文执行。
- 默认值。按上表映射每个默认 slug：`claude-opus-5-5-xhigh-fast` 是 `opus xhigh`，`claude-opus-5-5-high-fast` 是 `opus high`，`claude-fable-5-2-high` 是 `fable high`，`gemini-4-neon-xhigh` 是 `inherit-parent`。
- 写入。写入 `~/.claude/rules/pstack-models.md`，不带 frontmatter，然后是注释行、`# budget` 行，以及第 5 步中每个角色一行。覆盖整个文件。绝不把角色行写进 `CLAUDE.md` 或 `AGENTS.md`。

## 路径

| Cursor | Claude Code |
| --- | --- |
| `.cursor/skills/`、`~/.cursor/skills/` | `.claude/skills/`、`~/.claude/skills/` |
| `~/.cursor/plugins/`、`.cursor-plugin/plugin.json` | `~/.claude/plugins/`、`.claude-plugin/plugin.json` |
| `.cursor/rules/*.mdc`，始终应用的规则 | `CLAUDE.md`，没有 `CLAUDE.md` 时用 `AGENTS.md`。Claude Code 从不读取 `.mdc` 文件。模型规则是例外，见“模型”。 |
| `~/.cursor/projects/<slug>/agent-transcripts/` 中的会话记录 | `~/.claude/projects/<slug>/<session>.jsonl`。slug 是工作区路径把每个 `/` 和 `.` 换成 `-`，所以 `/Users/you/proj` 是 `-Users-you-proj`。该文件夹下直接存放的最新 `.jsonl` 就是当前会话。它的 `<session>/subagents/` 文件夹保存子 agent 的会话记录。只读取本工作区的文件夹。 |

## Cursor 专有功能

Claude Code 没有 Cursor Automations、Bugbot、Cursor 云端 agent 或内置的 PR 工具。某一步需要它们时，在回复中写一行 `在 Claude Code 中跳过：<步骤>。<原因>。`，然后继续下一步。不要停下、询问或重试。如果后面的步骤需要被跳过步骤的产物，例如 URL 或密钥，就留一个占位符，并在那一行里写明。

| Cursor | Claude Code |
| --- | --- |
| Cursor Automations：routine、`update_state` 的 routine 调用、`api2.cursor.sh/automations` webhook、routine 唤醒，以及 `SendToUser` 密钥请求 | 写那一行并跳过。 |
| Bugbot | GitHub PR 上的 Bugbot 评论就是普通的评审线程，用该步骤给出的代码托管平台命令分诊。如果 PR 没有 Bugbot 检查或评论，就跳过启动、等待或配置 Bugbot 的步骤。 |
| Cursor 云端 agent | `environment: "cloud"` 映射为 worktree，见“子 agent 字段”。需要云端 agent 本身的步骤（例如它的仪表盘状态或独立机器）跳过。 |
| 内置的 PR 工具 | 使用该步骤给出的代码托管平台命令，例如 `gh pr create`。这不算跳过，所以不写那一行。 |
