# 创建笔记

“创建笔记”让用户从浏览器或 CLI 保存一条带标题的笔记，取消未完成的草稿，并从第二个面向用户的视图确认已保存的笔记。

## 子功能

- `create-open` 从每个浏览器入口打开空白编辑器。
- `create-save` 持久化标题和正文。
- `create-cancel` 丢弃未完成的浏览器草稿。
- `create-cli` 从终端创建同样结构的笔记。

## 如何到达（用户视角）

- 点击浏览器工具栏中的 `New note` 按钮。
- 焦点不在可编辑字段时，在浏览器中按 `n`。
- 在终端运行 `notes create --title <title> --body <body>`。

## 用 control-notes 驱动

前置条件：

- Notes 在 `http://127.0.0.1:4173` 上状态健康。
- 没有标题为 `Release checklist` 的笔记。
- `control-notes doctor` 报告的 URL 和一次性数据目录与预期一致。

- **打开编辑器。** 点击 `New note`。运行 `control-notes browser click --role button --name "New note"`。出现名为 `Note editor` 的表单，焦点在 `Title` 文本框中。
- **输入内容。** 输入标题和正文。运行 `control-notes browser fill --role textbox --name "Title" --value "Release checklist"` 和 `control-notes browser fill --role textbox --name "Body" --value "Tag and publish"`。`Save note` 按钮变为可用。
- **保存笔记。** 点击 `Save note`。运行 `control-notes browser click --role button --name "Save note"`。出现名为 `Note saved` 的状态提示，标题显示为 `Release checklist`。
- **确认持久化。** 返回笔记列表并重新打开该笔记。运行 `control-notes browser click --role link --name "All notes"` 和 `control-notes browser click --role link --name "Release checklist"`。编辑器显示两项已保存的值。
- **取消草稿。** 打开新笔记，输入 `Discard me`，然后点击 `Cancel`。运行 `control-notes browser click --role button --name "New note"`、`control-notes browser fill --role textbox --name "Title" --value "Discard me"` 和 `control-notes browser click --role button --name "Cancel"`。回到笔记列表，且没有 `Discard me` 链接。
- **CLI 入口。** 创建第二条笔记。运行 `control-notes cli -- notes create --title "CLI note" --body "Created from terminal" --format json`。退出码为 `0`，stdout 包含新笔记的 ID 和标题。
- **证明。** 从 `All notes` 重新打开两条已保存的笔记。运行 `control-notes browser snapshot --aria --path artifacts/create-note/list.aria.txt` 和 `control-notes browser screenshot --path artifacts/create-note/list.png`。产物中显示 `Release checklist` 和 `CLI note`。

## 陷阱

- 文本框有焦点时按 `n` 会输入字符，而不是打开新编辑器。
- 标题在保存时会去除首尾空白。断言渲染后的标题，而不是草稿的输入值。
- 只有保存状态不足以作为证明。要从列表重新打开笔记。
- 清理测试数据时移除 `Release checklist` 和 `CLI note`，但保留它们的证明产物。
