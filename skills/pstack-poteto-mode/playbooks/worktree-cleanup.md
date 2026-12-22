### worktree 与模拟器清理（Worktree and simulator cleanup）

1. 快照并审计。记录 `df -h /`，然后运行 `scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]`（pstack-principle-build-the-lever）。不带 `-b` 时，它对照 `origin/HEAD` 检查 `MERGED`，所以当 PR 以其他分支为目标时传入 `-b origin/<branch>`。它从 `git worktree list` 读取路径，绝不手工输入，因为手工输入 `myrepo-worktrees/x` 会漏掉位于 `.cursor/worktrees/myrepo/x` 的那个（pstack-principle-encode-lessons-in-structure）。它按大小、时间、合并状态、未提交的工作、PR 状态和最近触及它的聊天给每个 worktree 分类，然后建议一个分组。扫描会话记录很慢，所以放到后台运行。
2. 分组是建议，不是许可。置顶和活跃的聊天才是真实依据（pstack-principle-prove-it-works）。从用户或侧边栏取得这个集合，并逐一核对每个候选。这个工具曾经把用户置顶的 worktree 标成 `safe`，所以以置顶集合为准。
3. 删除之前核实使用情况。对每个 `verify-recent-chat` 行，或任何你有疑问的项，分发子 agent 去阅读会话记录，并汇报该聊天是否置顶或仍在进行，以及它触及了哪些 worktree（pstack-principle-guard-the-context-window，会话记录体量很大）。置顶的聊天会通过后台子 agent 在兄弟 worktree 中生成 arena 和复现用的代码树，即使它们的名字从未出现在侧边栏，也正在使用。每个子 agent 的推理级别按“子 agent”一节，根据工作内容选择。
4. 遇到不可逆的损失就暂停。`wip:N` 表示 N 处已跟踪但未提交的编辑。先展示 diff 并取得决定，因为移除干净的 worktree 可以从分支恢复，而未提交的工作会丢失。`scratch:N` 是未跟踪的一次性内容，可以安全丢弃，但要写出文件名。按“自主性”一节，干净、已合并且未在使用的直接推进，`wip` 和正在使用的暂停。
5. 清除已确认的集合。逐个路径运行 `git worktree remove --force <path>`。如果目录因被忽略的构建产物而残留，就对它 `rm -rf`，然后 `git worktree prune`。分支 ref 会保留，所以不会丢失提交。用 `df -h /` 确认并重新列出。
6. 模拟器和其他可回收空间。模拟器通常是第二大的回收来源。运行 `xcrun simctl --set testing delete all`（XCTestDevices 克隆）、`xcrun simctl delete unavailable`，以及 `xcrun simctl runtime list` 后对旧运行时执行 `runtime delete <id>`。需要更多空间时：Xcode 的 `DerivedData` 和 `iOS DeviceSupport`，`~/Library/Application Support/Cursor`（`state.vscdb.backup`，以及 `snapshots/roots/<root>`，其中以你作为工作区打开的文件夹命名的 `<root>` 会膨胀），包缓存（pnpm、uv、brew、yarn）。只清除用户没有说要保留的缓存。

这是唯一一个会删除用户状态、又没有代码评审来兜底的 playbook，所以上面的关卡就是评审。

**回复：** 清理前后的 `df -h /` 及回收的空间，清除了哪些 worktree，以及每个被保留者的一行原因（被哪个聊天使用，或有未提交的工作）。
