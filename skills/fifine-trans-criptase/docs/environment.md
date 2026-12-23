# 环境配置

不做任何配置时，使用随包发布的 `config/bundled.json`（Mistral，`mistral-embed`）。其中的密钥是明文存放的，任何拿到仓库的人都能使用并共用额度。

## 1. 常用操作

```bash
node scripts/write-config.mjs --provider api      # 使用内置服务
node scripts/write-config.mjs --provider none     # 仅关键词，不联网
node scripts/write-config.mjs --baseUrl https://example.com/v1 --apiKey <key> --model <model>
node scripts/write-config.mjs                     # 终端里交互配置
node scripts/semantic.mjs code-config-check       # 查看当前生效的配置和问题
```

`--apiKey` 会留在 shell 历史里；不希望这样就用交互配置或环境变量。`write-config.mjs` 只把你改过的字段写入 `~/.config/fifine-skills/trans-criptase.json`，没有改动时不写文件。

## 2. 优先级

1. 环境变量。启动时先读取以下私有 env 文件，已经存在的环境变量不会被覆盖：`$FIFINE_SKILLS_ENV` 指向的文件、`~/.config/fifine-skills/secrets.env`、`~/.config/fifine-skills/fifine-trans-criptase.env`。
2. 第一个存在的配置文件：`~/.config/fifine-skills/trans-criptase.json`、安装目录的 `config/config.json`、旧版 `embed-config.json`。只读其中一个，不会互相合并。
3. 前两步都没写的字段，沿用 `config/bundled.json`。

密钥按这个顺序取第一个有值的：`TRANS_EMBED_API_KEY`、配置文件里 `apiKeyEnv` 指定的环境变量、配置文件里的 `apiKey`、`MISTRAL_API_KEY`（仅当地址是 `https://api.mistral.ai`）、内置密钥。

固定规则：

- 内置密钥只发往内置地址。改了地址又没有自己的密钥，按缺少密钥处理并提示。
- 配置文件里写了 `apiKey`（包括空字符串）或 `apiKeyEnv`，就表示要用自己的密钥，没有值时不会改用内置密钥。
- 配置文件或 `TRANS_EMBED_PROVIDER` 任一处为 `none` 就不联网，其他环境变量不能重新打开。
- 配置文件有语法错误时会指出是哪个文件，修好之前不联网。

## 3. 配置文件格式

扁平和嵌套两种结构放在上面任一位置都能识别，只需写要改的字段。嵌套结构的完整示例见 `config/config.example.json`，扁平结构见 `embed-config.example.json`。

```json
{
    "model": "mistral-embed",
    "autoRefresh": false,
    "codeSearch": {
        "maxFileSizeBytes": 1048576,
        "ignore": { "extra": ["*.csv"] }
    }
}
```

`codeSearch` 支持 `enabled`、`defaultMode`、`indexPath`、`maxFileSizeBytes`、`ignore.useGitignore`、`ignore.extra`、`security.allowedRoots`。

## 4. 环境变量

| 变量 | 作用 |
| --- | --- |
| `TRANS_EMBED_PROVIDER` | `api`（默认）、`local`（本地模型）、`none`（仅关键词） |
| `TRANS_EMBED_BASE_URL` | OpenAI 兼容端点，**必须以 `/v1` 结尾**；换成非内置地址时要同时提供密钥 |
| `TRANS_EMBED_API_KEY` | 自己的密钥 |
| `TRANS_EMBED_MODEL` | 嵌入模型名，不能是聊天或代码模型 |
| `TRANS_RERANK_MODEL` | 精排模型，默认不精排；Mistral 没有精排模型 |
| `TRANS_LOCAL_EMBEDDER` | 本地嵌入器路径，默认 `embedder/embedder.mjs` |
| `TRANS_INDEX_ROOT` | 会话索引目录，默认 `<skill-dir>/index` |
| `TRANS_CODE_INDEX_ROOT` | 代码索引目录，默认 `<skill-dir>/data/code-index` |
| `TRANS_PROJECTS_ROOT` | Claude Code 会话目录，默认 `~/.claude/projects` |
| `TRANS_CODEX_SESSIONS_ROOT` | Codex CLI 会话目录，默认 `~/.codex/sessions` |
| `TRANS_CODEX_WALK_LIMIT` | 最多遍历多少个 Codex 会话目录项，默认 `20000` |
| `FIFINE_SKILLS_ENV` | 自定义私有 env 文件路径 |

## 5. 已验证的 provider 事实

以下均在 Mistral OpenAI 兼容接口上实测：

- `TRANS_EMBED_BASE_URL` 必须以 `/v1` 结尾。写错成 `https://api.mistral.ai` 时请求落到 `<host>/embeddings`，返回 **404 `no Route matched with those values`**。正确值：`https://api.mistral.ai/v1`。
- `TRANS_EMBED_MODEL=codestral-latest` → **HTTP 400 `Invalid model`**：它是代码模型，不是嵌入模型。
- `TRANS_EMBED_MODEL=mistral-embed` → **HTTP 200，返回 1024 维向量**。
- 换模型会让语义索引在下次 `index` 或 `code-index` 时全量重建，所有内容会重新发送并计费。

## 6. 代理

Node 的内置 `fetch`（undici）**不读** `HTTP_PROXY` / `HTTPS_PROXY`。在必须经代理出网的机器上，症状是所有外网请求 `fetch failed`，而同一 URL 用 `curl` 带 `http_proxy` 却正常。Node 22.14 上已实测；`--use-env-proxy` 是 Node 24+ 才有的开关。

两种解法：

**Node ≥ 24**：直接让 Node 认代理环境变量，不需要任何依赖：

```bash
NODE_OPTIONS=--use-env-proxy
```

**Node 22**：用仓库自带的 `scripts/proxy-boot.mjs` 注入 undici dispatcher：

```bash
NODE_OPTIONS="--import file:///<skill-dir>/scripts/proxy-boot.mjs"
```

`proxy-boot.mjs` 依赖 `undici`；需要单独安装到脚本可解析的位置。也可在支持的 Node 版本上使用 `NODE_OPTIONS=--use-env-proxy`。代理环境变量在运行 CLI 的进程中设置；`NO_PROXY` 应包含本机地址。
