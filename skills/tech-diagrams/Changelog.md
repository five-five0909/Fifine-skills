# 更新日志

本项目的所有重要变更都记录在此文件中。

## [Unreleased]

### 新增

- **`scripts/generate.py`** — 通过 `google.genai` 生成图表图像，使用 **Vertex ADC**（无需 API key），也可回退到可选的 `GEMINI_API_KEY`；`generate.sh` 委托给它执行。

### 变更

- **Gemini Enterprise agent** 已迁移到私有仓库 [66degrees/tech-diagrams-agent](https://github.com/66degrees/tech-diagrams-agent)；本仓库只保留 skill 和图标。

### 移除

- **`ge-agent/`** — GE 托管、Terraform 和 CI 现位于私有的 agent 仓库中。
