# 搜索笔记

“搜索”让用户按标题或正文查找笔记、查看匹配的笔记，并区分“没有匹配”和“搜索不可用”。

## 子功能

- `search-open` 从每个受支持的浏览器入口打开搜索。
- `search-match` 返回标题和正文的匹配结果，且不改变笔记数据。
- `search-open-result` 在笔记编辑器中打开一个结果。
- `search-empty` 对没有匹配的查询显示完整的空状态。
- `search-clear` 移除查询并恢复最近笔记视图。
- `search-cli` 从终端返回同样的匹配笔记。

## 如何到达（用户视角）

- 点击浏览器工具栏中的 `Search` 按钮。
- 焦点不在可编辑字段时，在浏览器中按 `/`。
- 在终端运行 `notes search <query>`。

## 用 control-notes 驱动

前置条件：

- Notes 在 `http://127.0.0.1:4173` 上状态健康。
- 一次性数据目录中包含 `Quarterly plan`，正文为 `Draft budget`。
- `control-notes doctor` 报告的 URL 和数据目录与预期一致。

- **工具栏入口。** 点击 `Search` 按钮。运行 `control-notes browser click --role button --name "Search"`。出现名为 `Search notes` 的对话框，焦点在其搜索框中。
- **键盘入口。** 关闭对话框，让焦点回到页面，按 `/`。运行 `control-notes browser press --key "/"`。出现同一个对话框，页面没有插入斜杠。
- **标题匹配。** 输入 `quarterly`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "quarterly"`。`Search results` 列表包含 `Quarterly plan`，不包含 `Grocery list`。
- **正文匹配。** 把查询替换为 `budget`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "budget"`。结果 `Quarterly plan` 仍然可见，并带有正文匹配的摘录。
- **打开结果。** 点击 `Quarterly plan`。运行 `control-notes browser click --role link --name "Quarterly plan"`。对话框关闭，编辑器标题显示为 `Quarterly plan`。
- **空状态。** 重新打开搜索，输入 `volcano`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "volcano"`。搜索完成后出现名为 `No matching notes` 的状态提示。
- **清除查询。** 点击 `Clear search`。运行 `control-notes browser click --role button --name "Clear search"`。搜索框变空，`Recent notes` 区域取代结果列表。
- **CLI 匹配。** 从终端搜索。运行 `control-notes cli -- notes search "quarterly" --format json`。退出码为 `0`，stdout 包含一个标题为 `Quarterly plan` 的对象。
- **CLI 无匹配。** 搜索一个不存在的值。运行 `control-notes cli -- notes search "volcano" --format json`。退出码为 `0`，stdout 为 `[]`。
- **证明。** 采集有结果时的状态。运行 `control-notes browser snapshot --aria --path artifacts/search/results.aria.txt` 和 `control-notes browser screenshot --path artifacts/search/results.png`。两个产物都能看出 Notes、查询内容和 `Quarterly plan`。

## 陷阱

- 编辑器或搜索框有焦点时按 `/` 会插入文本，而不是打开搜索。
- 结果在短暂的防抖之后更新。等待结果列表或空状态出现，不要用固定时长的 sleep。
- 归档的笔记默认被排除，除非用户启用 `Include archived`。
- CLI 默认输出供人阅读的格式。需要稳定断言时使用 `--format json`。
- 打开结果会改变浏览器状态。证明另一个查询之前要重新打开搜索。
