# CLAUDE.md — Fifine-skills

这是一个面向 AI 编程工具（Claude Code、Codex）的 **skill 包仓库**，包含可复用的 SKILL.md 文件和配套脚本，通过 npm 分发。

---

## 项目结构

```text
├── skills/
│   └── {skill-name}/      ← 每个 skill 是一个自包含的目录
│       ├── SKILL.md       ← 必需：供 AI 阅读的 skill 定义
│       ├── agents/openai.yaml
│       └── references/ scripts/ assets/（按需）
├── archive/               ← 已归档的 skill，不安装、不分发
├── scripts/
│   └── postinstall.js     ← npm postinstall：把 skill 分发到 AI 工具目录
├── skills.json            ← 供扫描器使用的根索引
├── package.json           ← @fifine/skills npm 包
└── AGENTS.md              ← 跨工具使用文档
```

---

## 新增 skill

每个可发布的 skill 至少需要：
```text
skills/{skill-name}/
├── SKILL.md    ← YAML frontmatter（name、description）+ markdown 正文
└── agents/openai.yaml
```

SKILL.md 的 frontmatter 格式：
```yaml
---
name: skill-name
description: 显示在 skill 选择器中的一行描述。触发词：/skill-name、关键词1、关键词2。
---
```

仓库文档和 skill 说明统一使用简体中文。以下内容保留英文：命令与标识符、触发关键词、发给图像模型的 prompt、英文写作语料、被脚本按字面匹配的标题，以及 `references/upstream/` 下的归档原文。

仓库校验器只接受单行的 frontmatter 字段。原创 Fifine skill 通常使用 `fifine-` 命名空间；引入的第三方 skill 保留上游 `SKILL.md` 中的 `name`；pstack 系列是中文本地化版，统一使用 `pstack-` 前缀。无论哪种情况，目录名、frontmatter 的 `name`、`skills.json` 条目、可发布列表和 `agents/openai.yaml` 的 display name 都必须完全一致。

可发布白名单是 `scripts/publishable-skills.json`，`scripts/postinstall.js` 中的后备列表要与它保持同步。PPT 页面美化路由到 `fifine-enhance-slide-image`；它附带的视觉示例是可选的，不是默认风格，所要求的图像服务必须在运行时可用。

---

## 归档 skill

`archive/{skill-name}/` 存放不再分发的 skill，入口文件改名为 `SKILL.archived.md`，防止递归扫描仓库的安装器发现它。归档时要同时从 `skills.json`、`scripts/publishable-skills.json`、`scripts/postinstall.js` 的后备列表、README 和 AGENTS.md 中移除对应条目，并更新 `archive/README.md`。恢复步骤见 [`archive/README.md`](archive/README.md)。

---

## 维护 pstack 系列

- 每个 `skills/pstack-*/source.json` 记录上游路径、提交、原始文件哈希和改动说明。同步上游时，对比哈希找出变化的文件，只更新这些文件，然后更新 `source.json`。
- 说明文字用简体中文。命令、标识符、模型 slug、配置键、`PASS`/`ISSUES`/`BLOCKED` 等状态值，以及 `scripts/` 下的文件保持与上游一致。
- skill 之间互相引用时用带前缀的完整名称，例如 `pstack-how`、`/pstack-how`。上游的 `setup-pstack` 对应 `pstack-setup`。
- 上游 `statechart/scripts/test/` 有意不收录：校验器不允许 `test` 目录。
- `pstack-poteto-mode/scripts/` 的观察器首次运行会安装 `node_modules/`，不要在本仓库中运行它。

---

## postinstall.js 的行为

使用方项目运行 `npm install github:five-five0909/Fifine-skills` 时：
1. 读取使用方项目中的 `skills.json`（可选）
2. 自动检测 `.claude/`、`.codex/`、`.agents/` 目录
3. 把匹配的 skill 复制到 `{tool-dir}/skills/{name}/`

---

## 运行时与性能规则

长时间运行的命令、后台任务、远程执行、benchmark/profiling 或性能优化，路由到 `fifine-adaptive-runtime-orchestrator`。详细规则以 `skills/fifine-adaptive-runtime-orchestrator/SKILL.md` 和 `skills/fifine-adaptive-runtime-orchestrator/references/performance-diagnosis.md` 为准，不要在这里重复。简述：探测真实的运行目标，调优之前先建立基线，优化有效产出而不是原始利用率，一次只对一个主要假设做 benchmark，保持正确性和可复现性，并监控硬件安全。

---

## 安装命令（使用方）

```bash
npm install github:five-five0909/Fifine-skills
```
