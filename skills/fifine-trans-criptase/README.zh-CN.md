# fifine-trans-criptase

恢复 Claude Code 和 Codex CLI 会话，并搜索历史对话、本地代码和文档。通过附带的 Node.js CLI 运行，不需要 MCP 服务器；需要 Node.js 18 或更高版本，宿主要允许执行本地命令。

## 安装

把本目录放进宿主的 skills 目录即可。也可以运行安装脚本，在 `~/.claude/skills`、`~/.codex/skills`、`~/.agents/skills` 创建名为 `fifine-trans-criptase` 的链接：

```sh
bash install.sh                 # Windows 用 PowerShell 7：.\install.ps1
bash install.sh --exact-only    # 仅关键词，不联网
bash install.sh --skip-index    # 不在后台建初始索引
bash uninstall.sh               # 只移除链接；加 --purge 连配置和索引一起删
```

安装时会用一句固定的测试文本检查 embedding 服务。没有配置密钥时跳过这一步，初始索引只建关键词索引，不发送会话内容。已配置密钥时会建语义索引并发送会话内容，不需要就加 `--skip-index` 或 `--exact-only`。旧版创建的 `trans` 链接会在安装时更新、卸载时移除；指向其他内容的同名链接不会动。

## 使用

安装后直接要求 agent「恢复上次会话」或「检索这个项目的代码」。手动使用时，把 `<skill-dir>` 和 `<project>` 替换为实际路径：

```sh
node "<skill-dir>/scripts/semantic.mjs" projects
node "<skill-dir>/scripts/semantic.mjs" list --project "<project>"
node "<skill-dir>/scripts/semantic.mjs" scan --id "<session-id>" --project "<project>"
node "<skill-dir>/scripts/semantic.mjs" index --project "<project>" --no-embed
node "<skill-dir>/scripts/semantic.mjs" search "关键词" --project "<project>" --exact
node "<skill-dir>/scripts/semantic.mjs" code-index --root "<project>" --no-embed
node "<skill-dir>/scripts/semantic.mjs" code-query "关键词" --root "<project>" --mode exact
```

以上命令都不联网。去掉 `--no-embed`、`--exact` 和 `--mode exact` 就是语义或混合检索，会把文本发给 embedding 服务。

- `list`、`index`、`search` 同时覆盖该项目的 Claude 和 Codex 会话；`projects` 按真实路径列出两者。
- `index` 和 `code-index` 只处理新增或修改过的内容，中途失败可直接重跑；`--dry` 只统计，不写不删。
- 已有语义索引时，`--no-embed` 不加 `--force` 不会改动它。旧版索引在下次 `index` 时自动重建。
- `code-index` 遵守各级 `.gitignore` 和根目录的 `.transignore`，自动排除 `.env.*`、私钥、凭据等敏感文件，但不检查普通源代码里写死的密钥。

运行 `node "<skill-dir>/scripts/semantic.mjs"` 查看全部命令。转录是只读的；恢复工作前先核对当前工作区。

## 配置与隐私

关键词检索不需要任何配置。语义检索默认使用 Mistral，需要自己的密钥：把 `MISTRAL_API_KEY=你的密钥` 写进 `~/.config/fifine-skills/secrets.env`，或在终端运行 `node "<skill-dir>/scripts/write-config.mjs"` 按提示填写。

建语义索引会把会话或代码文本发送给该服务；处理私密项目时，请用本地模型或仅关键词模式。

换成其他服务时，要同时设置地址、模型和 `TRANS_EMBED_API_KEY`。详见[环境配置](docs/environment.md)、[本地模型](docs/local-model.md)和[隐私说明](PRIVACY.md)。

索引里有会话和源代码的明文摘录，不要提交或分享。自己的密钥不要放进仓库、命令参数或对话。
