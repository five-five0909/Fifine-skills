# 从旧版迁移

- **MCP**：服务器已移除，改为直接调用 skill 或 `node scripts/semantic.mjs`。客户端里旧的 MCP 注册需自行移除。
- **链接名**：旧版安装脚本创建的链接叫 `trans`，现在叫 `fifine-trans-criptase`。重跑安装脚本会替换指向本目录的旧链接。
- **索引**：旧版会话索引在下次 `index` 时自动重建；语义索引重建会重新调用 embedding 服务。
- **配置**：`config/config.json` 和 `embed-config.json` 仍可读取，不必迁移。需要统一成嵌套结构时可运行 `node scripts/migrate-config.mjs --dry-run` 预览。
- **内置密钥**：旧版随仓库附带一个共享的 Mistral 密钥，现已移除。继续使用语义检索需要配置自己的密钥，见[环境配置](environment.md)；关键词检索不受影响。
- **占位模板**：旧版会写出一个地址为 `your-openai-compatible-endpoint`、密钥为空的配置。它无法说明你想要哪种模式，所以现在按不联网处理，`doctor` 会提示。要用默认的 Mistral 服务，运行 `node scripts/write-config.mjs --provider api` 并配置自己的密钥；只用关键词，运行 `node scripts/write-config.mjs --provider none`。
