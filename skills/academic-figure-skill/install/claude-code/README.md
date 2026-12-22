# Academic Figure Skill — Claude Code 安装

Claude Code skill 位于 `academic-figure-skill/`。通过符号链接安装：

```bash
ln -s $(pwd)/academic-figure-skill ~/.claude/skills/academic-figure-skill
```

或者复制：
```bash
cp -r academic-figure-skill ~/.claude/skills/academic-figure-skill
```

安装后，Claude Code 会在以下表述出现时自动触发："make a volcano plot"、"画个热图"、
"review this figure for Nature" 等。

生成任何代码之前，该 skill 会先检查 `academic-figure-skill/assets/figures/<type>/` 中是否有生产脚本。
把你自己的脚本添加到那里，即可扩展支持的图型。

生成时间：2026-07-05 13:39 UTC
