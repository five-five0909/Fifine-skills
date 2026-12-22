# fifine-trans-criptase

使用本 skill 及其附带的 Node.js CLI，恢复 Claude Code 和 Codex CLI 会话，并搜索历史对话、本地代码和文档。不需要 MCP 服务器或注册。宿主必须允许执行本地命令；需要 Node.js 18 或更高版本。

## 使用

把本 skill 安装到宿主的 skills 目录，然后让 agent 恢复会话或搜索你的项目。agent 遵循 `SKILL.md` 并调用附带的命令。目录名不必是 `trans`。

手动使用时，把 `<skill-dir>` 和 `<project>` 替换为实际路径：

```sh
node "<skill-dir>/scripts/semantic.mjs" list --project "<project>"
node "<skill-dir>/scripts/semantic.mjs" scan --id "<session-id>" --project "<project>"
node "<skill-dir>/scripts/semantic.mjs" index --project "<project>" --no-embed
node "<skill-dir>/scripts/semantic.mjs" search "keyword" --project "<project>" --exact
node "<skill-dir>/scripts/semantic.mjs" code-index --root "<project>" --no-embed
node "<skill-dir>/scripts/semantic.mjs" code-query "keyword" --root "<project>" --mode exact
```

运行 `node "<skill-dir>/scripts/semantic.mjs"` 查看命令参考。转录是只读的；恢复编辑之前，先核对当前工作树。

## 配置与隐私

精确搜索不需要 API key。语义搜索需要已配置的远程 embedding 服务或本地模型。远程 embedding 会把被索引的对话或代码文本发送给该服务，并可能产生费用。参见[环境配置](docs/environment.md)和[本地模型](docs/local-model.md)。绝不要把密钥放进仓库、命令参数或对话。索引可能包含对话和源文件的明文摘录。

已有的旧版配置文件仍可读取。本包不会自动移除此前注册的 MCP 条目；如有需要，通过相应客户端移除过时的注册。
