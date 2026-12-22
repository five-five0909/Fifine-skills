### 编写或修改 skill（Authoring or modifying a skill）

**skill 的语气由你负责。**

1. 使用 **create-skill** skill（Cursor 内置，用于编写 SKILL.md 文件）。
2. 校验 skill：frontmatter 有 `name` 和 `description`，引用的文件存在，跨 skill 的链接能解析。
3. 结构性的改动要写测试用例。主观性的跳过。
4. 运行**开 PR（Opening a PR）**。

拿不准就删。只保留会改变决策的文字。告诉它去做什么，跳过原因。只有当规则不加解释会让人困惑时才解释。语气与范围相称。按 **pstack-principle-encode-lessons-in-structure** 原则 skill，指向结构性的来源（类型、README、配置）。用路径委派给其他 skill，不要复述。你反复遇到却没有被记录下来的工作流 → 提议新建一个 skill。

**回复：** skill 的摘要、关键设计决策、校验说明。
