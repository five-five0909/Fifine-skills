# Codex CLI

把 `fifine-trans-criptase` 放进可被发现的 skills 目录，或运行安装脚本创建链接，然后要求恢复先前的会话。需要 Node.js 18+ 以及执行本地命令的权限，不需要注册 MCP；旧版本留下的 MCP 注册需自行在客户端移除。

会话位于 `~/.codex/sessions/`，按记录的工作目录归入项目，`list`、`index`、`search --project` 会和 Claude 会话一起处理。会话 ID 可以传给 `scan --id` 和 `expand --id`。用法见 `../README.md` 和 `../SKILL.md`。
