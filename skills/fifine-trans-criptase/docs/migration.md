# 迁移到 skill CLI

MCP 服务器已移除。调用已安装的 skill，或运行 `node scripts/semantic.mjs` 使用其本地命令。已有的 `config/config.json` 和旧版 `embed-config.json` 仍可读取，索引不会被删除。安装过程不会修改客户端侧旧的 MCP 注册；如果过时的注册仍指向已移除的服务器，请从客户端中移除。私有配置见 `environment.md`，用法见 `../README.md`。
