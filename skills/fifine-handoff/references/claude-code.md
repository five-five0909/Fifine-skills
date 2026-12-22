# Claude Code overlay — fifine-handoff skill

在 **Claude Code** 中执行 `fifine-handoff` 时加载。

## 安装位置

- 个人（所有项目）：`~/.claude/skills/fifine-handoff/`
- 项目（仅此仓库）：`<repo>/.claude/skills/fifine-handoff/`

Claude Code 通过匹配 `description` 字段自动调用（不需要 `triggers:`），也可以直接使用 `/fifine-handoff <goal>`。`/fifine-handoff` 之后的参数以 `$ARGUMENTS` / `$1` 的形式到达，但应从用户的请求中读取目标，而不是依赖替换，这样 skill 在各个 harness 中保持一致。

## 写入位置

使用 `references/destinations.md` 中的可移植默认值（操作系统临时目录下的 `agent-handoffs/`）。Claude Code 默认没有针对交接文件写入位置的特殊策略。如果项目有 `PreToolUse` hook 阻止写入某些路径，按 destinations 文档回退。

在 Windows 上，Claude Code 可能同时运行 Bash 工具（Git Bash）和 PowerShell 工具；两者都能写入该文件。按操作系统报告的形式打印路径。

## 值得记录的上下文

与目标相关时记录：

- 工作目录 / 仓库根目录和当前分支
- 未完成的 todo（来自任务列表，如果建过）
- 本次会话遇到的 hook 拒绝，以及采用的安全替代方案
- 改动是已提交，还是仍在工作树中

## 为 Claude Code 接收方建议的 skill

优先选择接收方环境中存在的 skill（检查 `~/.claude/skills/` 和项目中的 `.claude/skills/`）。常见搭配：

| 下一个会话的目标 | 常用 skill |
|-------------------|--------------|
| 验证某项改动确实有效 | `fifine-grill-me-cn`、`fifine-paper-llm-research-grill` |
| 从较早的会话记录继续工作 | `fifine-trans-criptase` |
| 规划 / 压力测试一个多步骤功能 | `fifine-grill-me-cn` |
| 撰写或润色最终的报告或论文 | `fifine-research-paper-writing`、`fifine-english-research-write` |

fifine-* 命名空间以普通 skill 文件夹的形式分发，因此如果安装在 `.codex/skills/`、`.agents/skills/` 或 `.pi/skills/` 下，同样的名称也适用。

只列出能确认接收方拥有的 skill；否则用平实的语言描述要做的动作。

## 可选的后续事项

Claude Code 没有内置的项目进度 CLI。让交接文档的 “Optional follow-ups” 留空，除非项目定义了自己的命令。

## 首条消息

使用 `references/destinations.md` 中的规范代码块。可以加一行指明最先调用的 skill，例如：

```markdown
Continue from <absolute-path-to-handoff.md>.

Goal for this session: <one sentence>

Read the handoff file in full first. Key artifacts: <comma-separated paths>.
Suggested first skill: <skill-name> — <why>.
```
