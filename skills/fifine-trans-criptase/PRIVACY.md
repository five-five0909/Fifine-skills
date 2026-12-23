# 隐私说明

本页说明 `fifine-trans-criptase` 读取哪些数据、存在哪里、发给谁。

**默认会联网。** 本 skill 内置了 Mistral 的 embedding 地址和密钥，不做任何配置时，建语义索引会把会话或代码文本发送到 `https://api.mistral.ai/v1`。内置密钥明文存放在 `config/bundled.json`，任何拿到仓库的人都能使用并共用额度，对应的 Mistral 账户由仓库发布者管理。

## 读取什么

- `~/.claude/projects/` 下的 Claude Code 会话转录，只读。
- `~/.codex/sessions/` 下的 Codex CLI 会话转录，只读。
- 你指定的项目目录中的代码和文档，只读。`code-index` 会跳过 `.gitignore`、`.transignore` 忽略的文件，以及 `.env.*`、私钥、凭据等敏感文件，但**不检查普通源代码里写死的密钥**。
- 配置文件和私有 env 文件，位置见 `docs/environment.md`。

## 存储什么

- 会话索引（默认在 skill 目录的 `index/`）和代码索引（默认在 `data/code-index/`）：明文切块，语义索引另有向量数据。
- 你的配置：`~/.config/fifine-skills/trans-criptase.json`，可能包含你自己的 API key，明文保存，权限为 600。

索引只存在本机。会话索引不会自动过期，直到你删除；代码索引在下次更新时会移除已删除或被忽略的文件。

## 什么会离开你的机器

| 模式 | 发送的内容 |
| --- | --- |
| 内置配置（默认） | 见下方列表，发给 Mistral |
| 自己配置的远程服务 | 同样的内容，发给你填写的地址 |
| 本地模型 | 无 |
| 仅关键词（`provider: "none"`） | 无 |

使用远程服务时，以下操作会发送数据：

- `index`、`code-index` 不带 `--no-embed`：待索引的会话或代码文本。
- 在已有语义索引的项目上运行 `search`：查询文本，以及上次索引后新增的会话内容。
- 在已有语义索引的项目上运行 `query`、`code-query` 的语义或混合模式：查询文本。配置了精排模型时，会话检索还会发送候选片段。
- 作为插件启用会话结束 hook 时：已有语义索引的项目新增的会话内容。
- 安装脚本、配置向导、`doctor`、`code-config-check`：一句固定的测试文本。

对方如何保存和使用这些内容，以该服务的条款为准。工具本身没有遥测和统计。安装本地模型的依赖和模型文件时需要下载，由你手动完成。

## 如何不联网

- 单次：建索引加 `--no-embed`，会话检索加 `--exact`，代码检索加 `--mode exact`。
- 长期：安装时加 `--exact-only`，或运行 `node scripts/write-config.mjs --provider none`。之后任何环境变量都不会重新打开联网，也不会用到内置密钥。
- 需要语义检索又不想外发：按 `docs/local-model.md` 使用本地模型。

## 查看与删除

- 查看：`node scripts/semantic.mjs status` 和 `code-status`；切块明文在各索引目录的 `meta.jsonl`。
- 删除索引：删除 `index/` 或 `data/code-index/` 下对应项目的目录。
- 全部删除：运行 `uninstall.sh --purge`（Windows 为 `uninstall.ps1 -Purge`），会先列出路径并要求确认。自定义过位置的索引需要自己删除。
- 已经发送给远程服务的内容无法通过本工具撤回。

## 联系

问题反馈：https://github.com/five-five0909/Fifine-skills/issues
