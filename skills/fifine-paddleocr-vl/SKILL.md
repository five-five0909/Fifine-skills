---
name: fifine-paddleocr-vl
description: 通过 PaddleOCR 官方 AI Studio HTTP API 识别 PDF、截图、扫描件和图片，先让用户在 PaddleOCR-VL-1.8、PP-OCRv6、PP-StructureV3 等模型中选择，再输出 Markdown 或逐行文字。当用户要求 OCR、parse（解析）、文字识别、提取文本/版面/表格/图表、把 PDF/图片转成 Markdown（convert PDF/image to Markdown），或提到 PaddleOCR、PaddleOCR-VL、PP-OCR、PP-Structure 时使用。触发词：/fifine-paddleocr-vl、PaddleOCR、OCR、文字识别、图片转文字、PDF 转 Markdown。
---

# PaddleOCR 识别

调用 PaddleOCR 官方 AI Studio 任务 API：提交文件，轮询到完成，再下载 Markdown、图片和原始 JSONL。不使用 MCP，也不启动常驻服务。

文件会上传到百度的服务器。用户没有明确要识别的敏感文件，先征得同意再上传。

## 第一步：选择模型

用户已指定模型时直接使用。没有指定时，列出下面的选项并推荐一个，等用户选定后再提交：

| 模型 | 适合 | 输出 |
| --- | --- | --- |
| `PaddleOCR-VL-1.8`（默认推荐） | 复杂版面、表格、公式、手写、古籍、多语种，追求精度 | Markdown |
| `PP-OCRv6` | 截图、票据、照片、标牌，只要文字 | 逐行文字；坐标和置信度在 `result.jsonl` |
| `PP-StructureV3` | 文档解析，且需要表格单元格等细粒度坐标 | Markdown |

用户不在场，或明确说“你决定”时：只要文字用 `PP-OCRv6`，其他情况用 `PaddleOCR-VL-1.8`，并在结果中说明用了哪个模型。

以下情况联网核对最新模型，再把更新后的选项给用户选：

- 用户要求用最新模型，或问还有哪些模型。
- 接口返回错误码 `10007`（模型不存在）。

核对来源是 [PaddleOCR 官网](https://aistudio.baidu.com/paddleocr) 和 [PaddleOCR 仓库](https://github.com/PaddlePaddle/PaddleOCR)。仓库里发布的模型不一定已在 API 上线，以接口实际接受为准。`--model` 可以传任何接口支持的模型名，不限于上表。

## 第二步：运行

首次使用先安装依赖：

```bash
python -m pip install -r <skill-dir>/requirements.txt
```

把 `<skill-dir>` 换成本 skill 的实际路径：

```bash
python <skill-dir>/scripts/parse.py "<文件路径或 URL>" --model PaddleOCR-VL-1.8
```

常用选项：

| 选项 | 作用 |
| --- | --- |
| `--list-models` | 打印推荐模型并退出 |
| `--model MODEL` | 指定模型，默认 `PaddleOCR-VL-1.8` |
| `--output-dir DIR` | 输出目录，默认 `./paddleocr-output/<文件名>-<时间>` |
| `--no-images` | 不下载图片 |
| `--use-doc-orientation-classify` | 矫正旋转 90/180/270 度的页面 |
| `--use-doc-unwarping` | 矫正弯曲、褶皱的页面 |
| `--use-chart-recognition` | 把图表转成表格，仅文档解析模型 |
| `--use-textline-orientation` | 矫正倒置的文本行，仅 PP-OCR 系列 |
| `--optional-payload-json '{...}'` | 合并其他官方参数，例如 VL-1.8 拍照矫正：`'{"useLayoutDeform": true}'` |
| `--poll-interval SEC` / `--timeout SEC` | 轮询间隔（默认 5）/ 总等待时间（默认 1800） |

单个文件最多 1000 页；本地文件不超过 50 MB，URL 文件不超过 200 MB。

## 第三步：读取结果

| 文件 | 内容 |
| --- | --- |
| `merged.md` | 全部页面按顺序拼接，先读这个 |
| `pages/doc_<n>.md` | 每页一个文件，从 0 编号 |
| `images/` | 文档中的图片和识别可视化图 |
| `result.jsonl` | 接口原始返回，含坐标和置信度 |
| `manifest.json` | 任务信息、输出路径，以及没能下载的图片（`failedImages`） |

向用户报告所用模型、页数和输出目录，再回答文档相关的问题。识别结果可能有错，金额、编号等关键内容要提醒用户核对。

## Token

本 skill 不附带 token，需要用户自己提供。按以下顺序查找，先找到的生效：

1. `--token TOKEN`，仅本次运行。
2. 环境变量 `PADDLEOCR_AISTUDIO_TOKEN`。
3. 本地 env 文件：`FIFINE_SKILLS_ENV` 指向的文件、`~/.config/fifine-skills/secrets.env`、`~/.config/fifine-skills/fifine-paddleocr-vl.env`。

```env
PADDLEOCR_AISTUDIO_TOKEN=your-ai-studio-token
PADDLEOCR_MODEL=PaddleOCR-VL-1.8
```

在 [AI Studio 访问令牌页面](https://aistudio.baidu.com/account/accessToken)获取 token。脚本提示 `Missing token` 时，请用户自己把 token 写进环境变量或上面的 env 文件（权限设为 `600`），不要让用户把 token 发到对话里，也不要写进仓库。

## 出错时

队列已满、限流和断线会自动重试。个别图片下载失败不影响文字结果，告诉用户缺了哪些图片即可。仍然失败时，把错误码和信息告诉用户：

| 错误码 | 含义 | 处理 |
| --- | --- | --- |
| `401` | token 无效或已撤销 | 请用户换用有效的 token |
| `10003` / `10006` | 文件太大 / 页数超限 | 拆分文件 |
| `10004` / `10005` | 格式不支持 / 内容无法解析 | 检查文件，或转成 PDF、PNG |
| `10007` | 模型不存在 | 联网核对模型名，再让用户选 |
| `10010` | 提交队列已满 | 稍后重试，或换一个模型 |
| `Job failed` 且提示状态码 500 | 服务端临时故障 | 重新运行一次；再失败就换一个模型 |
| `12001` | 该模型已达每日页数上限 | 换一个模型，或次日再试 |
