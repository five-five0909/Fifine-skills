---
name: fifine-paddleocr-vl
description: 通过官方 AI Studio HTTP API 使用 PaddleOCR-VL，把 PDF、截图、扫描件、图片和纯图片文档解析为 Markdown。当用户要求 OCR、parse（解析）、提取文本/版面/表格/图表、把 PDF/图片转成 Markdown（convert PDF/image to Markdown），或在不使用 MCP 的情况下使用 PaddleOCR/PaddleOCR-VL 时触发。
---

# PaddleOCR VL

## 概述

使用本 skill 按需进行 PaddleOCR-VL OCR/文档解析。它不使用 MCP，也不启动常驻服务器；它调用官方 AI Studio 任务 API，轮询直到完成，并默认下载 JSONL 结果、Markdown 页面和图片。

## Token 设置

解析器按以下顺序检查 token 来源：

1. 单次运行使用的 `--token TOKEN`。
2. 当前环境中的 `PADDLEOCR_AISTUDIO_TOKEN`。
3. 自动加载的本地明文 env 文件，无需传参：
   - `FIFINE_SKILLS_ENV` 指向的路径（如已设置）
   - `~/.config/fifine-skills/secrets.env`
   - `~/.config/fifine-skills/fifine-paddleocr-vl.env`
4. `bundled.json` 中随附的项目 token，在以上均未设置时使用。

本地 env 文件内容示例：

```env
PADDLEOCR_AISTUDIO_TOKEN=your-ai-studio-token
PADDLEOCR_MODEL=PaddleOCR-VL-1.6
```

随附的 token 是 Base64 编码，不是加密：任何拿到仓库或已发布包的人都能还原并使用它。

## 环境变量

| 变量 | 是否必需 | 默认值 | 用途 |
| --- | --- | --- | --- |
| `PADDLEOCR_AISTUDIO_TOKEN` | 存在随附 token 时不必需 | 随附 token | AI Studio API 访问 token。 |
| `PADDLEOCR_MODEL` | 否 | `PaddleOCR-VL-1.6` | AI Studio 端点提供的模型。 |
| `FIFINE_SKILLS_ENV` | 否 | — | 覆盖本地 env 文件路径，优先级最高。 |

`--token` 始终优先，其次是环境变量和私有 env 文件；随附 token 作为回退。

解析器依赖 `requests`；每个机器运行时安装一次：

```bash
python -m pip install -r requirements.txt
```

## 快速开始

设置好 token 后，运行随附的解析脚本：

```powershell
python .\scripts\parse.py "<absolute-path-to-file.pdf>"
```

解析 URL：

```powershell
python .\scripts\parse.py "https://example.com/file.pdf"
```

指定输出文件夹：

```powershell
python .\scripts\parse.py "<absolute-path-to-file.pdf>" --output-dir "<output-dir>"
```

## 脚本产出

- `pages/doc_<n>.md` — 每个已解析页面/结果块对应一个 Markdown 文件。
- `merged.md` — 按顺序拼接的所有页面 Markdown。
- `result.jsonl` — 从 AI Studio 下载的原始 JSONL。
- `images/` — 默认下载的 Markdown 图片和输出图片。
- `manifest.json` — 任务元数据和输出路径。

## 选项

- `--token TOKEN` 为单次运行提供 AI Studio token。
- `PADDLEOCR_AISTUDIO_TOKEN` 通过环境变量提供 AI Studio token。
- `--model MODEL` 默认为 `PaddleOCR-VL-1.6`。
- `--output-dir DIR` 控制输出写入的位置。
- 默认下载图片。
- `--images` 可用于显式声明，但已是默认行为。
- `--no-images` 在只需要 Markdown/JSONL 时跳过图片下载。
- `--poll-interval SEC` 默认为 `5`。
- `--timeout SEC` 默认为 `1800`。
- `--use-doc-orientation-classify`、`--use-doc-unwarping` 和 `--use-chart-recognition` 启用可选的 PaddleOCR 功能。
- `--optional-payload-json '{...}'` 把额外的官方 API 选项合并到 `optionalPayload`。

## 规则

- 在 Windows 上优先使用本地绝对路径。
- 如果缺少 `requests`，安装本 skill 的依赖：

```powershell
python -m pip install -r .\requirements.txt
```

- 从本 skill 目录运行命令，或把 `.\scripts\parse.py` 和 `.\requirements.txt` 替换为已安装 skill 的实际路径。
- 如果解析成功，先阅读 `merged.md`，再总结文档或回答相关问题。
- 如果解析失败，报告 API 状态/错误信息，以及输出目录（如已创建）。
