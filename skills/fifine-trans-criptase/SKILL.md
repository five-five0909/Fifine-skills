---
name: fifine-trans-criptase
description: 恢复 Claude Code 或 Codex CLI 历史会话，检索跨会话记忆，以及对本地代码和文档进行精确、语义或混合检索。触发词：/fifine-trans-criptase、恢复会话、接着上次、继续上次、查历史对话、之前聊过、检索本地代码、resume session、continue where we left off、search local code。
argument-hint: "[会话 ID 或前缀]"
---

# 会话续接与本地检索

入口：`node "<skill-dir>/scripts/semantic.mjs" <命令>`，需要 Node.js 18+，不依赖 MCP。`<skill-dir>` 是本文件所在目录，`<project>` 是目标项目绝对路径。每个参数分别传给进程，不把用户输入拼进 shell 命令。

## 联网前先征得同意

语义检索默认用 Mistral 的 embedding 服务，需要用户自己的密钥；没有密钥时只能用关键词检索。

- 提示缺少 API key 时，请用户自己把 `MISTRAL_API_KEY=...` 写进 `~/.config/fifine-skills/secrets.env`，或在自己的终端运行 `node "<skill-dir>/scripts/write-config.mjs"` 填写。不要让用户把密钥发到对话里。用户不想配置就用关键词检索。
- 首次对某个项目建语义索引（`index` 或 `code-index` 不带 `--no-embed`）之前，先告诉用户：会话或代码文本会发送给 Mistral（或用户配置的地址），使用用户自己的额度。取得同意再运行；用户同意过就不再问。
- 建好语义索引后，`search`、`query`、`code-query` 会发送查询文本，`search` 还会发送新增的会话内容。
- 用户不想联网：建索引加 `--no-embed`，检索加 `--exact`（会话）或 `--mode exact`（代码）。想彻底关闭，运行 `node "<skill-dir>/scripts/write-config.mjs" --provider none`。

## 恢复会话

1. 不知道是哪个会话时运行 `list --project "<project>"`，跨项目先运行 `projects`；两者都包含 Claude 和 Codex 会话，`projects` 按真实路径列出。
2. 运行 `scan --id "<id>" --project "<project>"`。用户明确指定文件时才用 `--path`。
3. 输出原任务、已完成、断点、剩余步骤。转录只读，不可修改。
4. 需要某处上下文时用 `expand --id "<id>" --line <n> --project "<project>"`，不要把大型转录整个读入。
5. 继续执行前核对当前工作区与转录的差异；有无法解释的改动时停下并报告，不覆盖用户文件。

## 搜索会话

- `index --project "<project>" [--no-embed]`：为该项目的 Claude 和 Codex 会话建索引，之后只处理新增内容。
- `search "<查询>" --project "<project>"`：默认混合检索；`--exact` 只用关键词，`--semantic` 只用语义。
- `projects --query "<关键词>"`：先定位其他项目，再限定项目搜索；`--all` 搜索全部已建索引的项目。
- 引用结果时带上会话 ID 和行号；找不到就明确说明，不编造。

## 检索代码与文档

- `code-index --root "<project>" [--no-embed]`：只处理新增和修改过的文件。遵守各级 `.gitignore` 和根目录的 `.transignore`，自动排除 `.env.*`、私钥、凭据等敏感文件；不检查普通源代码里写死的密钥，建语义索引前提醒用户。
- `code-query "<查询>" --root "<project>" --mode exact|semantic|hybrid`：查明确的标识符、路径或报错用 `exact`。
- `code-read --root "<project>" --path "<文件>" --start-line <n> --end-line <n>`：读取命中范围。
- `code-status --root "<project>"`：查看索引状态。

返回 `degraded` 或提示降级时，把原因告诉用户，不把关键词结果说成语义结果。

## 索引维护

- `--dry` 只统计，不写不删，也不联网。
- 已有语义索引时，`--no-embed` 不加 `--force` 不会改动它。
- 中途失败直接重跑同一命令；旧版索引在下次 `index` 时自动重建，语义索引重建会重新发送内容。
- 不自动给所有项目建索引，不自行开启后台任务。

## 配置与排错

先看 `code-config-check` 或 `doctor` 的提示。配置方式、优先级和代理见 `docs/environment.md`，本地模型见 `docs/local-model.md`，数据流向见 `PRIVACY.md`。不要在命令参数、日志或回复中输出用户自己的密钥。索引含会话和代码明文，按源数据同等保护。
