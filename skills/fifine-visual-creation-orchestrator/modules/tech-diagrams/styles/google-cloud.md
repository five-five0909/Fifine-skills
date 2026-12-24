# Google Cloud 架构风格

本风格遵循官方 Google Cloud Architecture 视觉设计系统，依据为 GCP 官方图标与解决方案架构指南（GCP Official Icons and Solution Architectures guide），以及 cloud.google.com/architecture 上发布的参考架构。用于 GCP 架构、多云图，或任何需要简洁 Google 风格美感的图。

**官方图标来源**：https://cloud.google.com/icons（SVG + PNG，2025 图标系统）

## 设计系统块（Design System Block）

使用 Google Cloud 风格时，把以下内容放在每个 prompt 的最前面：

```
Create a professional, publication-quality architecture diagram following the official Google Cloud Architecture visual design system. Apply these strict rules:

CANVAS: Pure white background (#FFFFFF). No background pattern, gradient, texture, or watermark. Generous whitespace — minimum 40px between all elements. Clean, uncluttered composition.

PRODUCT CARDS — this is the standard card used for ALL components (containers, services, data stores, external systems):
- Shape: Rounded rectangle, 6px corner radius
- Background: White (#FFFFFF)
- Border: Thin gray (#DADCE0), 1px
- NO colored header bar. NO shadow. Clean and flat.
- Layout inside the card:
  - LEFT side: Product/service icon, ~32-40px, monochrome blue (#4285F4) or official product icon
  - RIGHT of icon, two lines of text:
    - Line 1: Component name in bold dark text (#202124), 11-12pt
    - Line 2: Product/technology name in regular gray text (#5F6368), 10pt
  - Optional Line 3: Brief description in gray 9pt (only when needed for clarity)
- Card sizing: roughly 160-220px wide, 50-70px tall. Keep cards compact.
- ALL cards follow this same pattern regardless of whether they are internal containers, data stores, or external systems. The zone background color communicates ownership, not the card style.

CARD VARIATIONS FOR DIFFERENT ELEMENT TYPES:
- Internal containers: Standard product card (icon-left, name, technology). Sits inside the system boundary zone.
- Data stores: Same card layout. Use a database/storage icon. Sits inside the system boundary zone.
- External systems: Same card layout. Sits inside an external/consumer zone (pink/salmon background) or outside all zones.
- The visual distinction between internal and external comes from the ZONE they sit in, not from a different card style.

USER/PERSON CARDS:
- Shape: Rounded rectangle with a user silhouette icon (circle head + shoulders) inside
- Soft blue-gray (#E8EAED) background fill — this is the ONE card type that gets a tinted background
- Name and one-line description in dark text
- Placement: LEFT side or TOP of diagram, VERTICALLY CENTERED with the system boundary

ZONES (containment boxes for grouping and boundaries):
Zones are colored background rectangles that group related cards. They communicate ownership, domain boundaries, and infrastructure topology.

Zone color palette:
- Light blue (#E8F0FE ~30%) — primary system boundary, "Google Cloud", main domain
- Light yellow/cream (#FEF7E0 ~30%) — sub-groupings within the domain: "Product interface", "Data ingest", "All curated data"
- Light pink/salmon (#FCE8E6 ~25%) — external consumers, outside boundaries
- Light green (#E6F4EA ~25%) — alternative domain or partner grouping
- Light gray (#F8F9FA) — on-premises, generic external

Zone rules:
- Rounded rectangle, no visible border (or very faint #DADCE0 if nesting requires clarity)
- Zone label: top-left corner, in colored text matching the zone's accent color, 12-14pt medium weight
  - Blue zone → blue label text (#4285F4)
  - Yellow zone → dark text (#202124) or golden text
  - Pink zone → dark text (#202124) or muted red
- Zones nest: Organization > Project > VPC > Region > Zone > Subnet > Services
- Consistent internal padding (~16-24px)
- DASHED borders ONLY for infrastructure boundaries (regions, availability zones, VPCs) — not for logical groupings

ANNOTATIONS AND FLOW NUMBERING:
- Numbered steps: Blue (#4285F4) filled circles with white numbers (1, 2, 3...) placed along the flow path
- Step descriptions in an explanatory legend (numbered list) at the bottom or side
- This numbered-step pattern is a hallmark of official Google Cloud reference architectures
- Annotation callouts: Light yellow (#FFF9C4) rounded box with dark text for caveats or notes

COLORS — The diagram palette is primarily gray + white + blue. Color restraint is key.
Accent colors appear mainly in the product icons themselves, NOT splashed across card backgrounds or connectors.

Primary palette:
- Google Blue #4285F4: Primary accent, zone highlights, flow step numbers, connector lines
- Blue 100 #D2E3FC: Light blue fills for emphasized zones
- Blue 50 #E8F0FE: Lightest blue tint for zone backgrounds
- Gray 900 #202124: Primary text, card names (bold)
- Gray 700 #5F6368: Secondary text, product names, descriptions, arrow labels
- Gray 500 #9AA0A6: Tertiary text, disabled states
- Gray 300 #DADCE0: Card borders, divider lines
- Gray 200 #E8EAED: Person card background
- Gray 100 #F1F3F4: Light zone backgrounds
- Gray 50 #F8F9FA: Lightest zone fill
- White #FFFFFF: Card backgrounds, diagram canvas
- Yellow 50 #FEF7E0: Sub-grouping zone fills
- Pink 50 #FCE8E6: External/consumer zone fills
- Green 50 #E6F4EA: Alternative domain zone fills

Brand colors (appear in official 4-color product icons ONLY — do not use for zones or connectors):
- Google Red #EA4335
- Google Yellow #FBBC04
- Google Green #34A853

TYPOGRAPHY: Sans-serif font family. Preference order: Google Sans > Open Sans > Roboto > system sans-serif.
- Diagram title: 18-24pt Bold, #202124
- Zone labels: 12-14pt Medium, colored to match zone accent
- Card name (line 1): 11-12pt Bold, #202124
- Card technology (line 2): 10pt Regular, #5F6368
- Card description (line 3): 9pt Regular, #5F6368
- Annotations/notes: 9-11pt Regular/Italic, #5F6368
- Arrow labels: 9-10pt Regular, #5F6368
- Legend text: 9-10pt Regular, #5F6368
- Product names in Title Case; descriptions in sentence case
- Max 3 lines of text per card

CONNECTORS:
- ORTHOGONAL ONLY — every segment perfectly horizontal or vertical, 90-degree turns. NO diagonals. NO curves. NO arcs.
- Blue (#4285F4) solid lines, 1.5px stroke width
- Arrowheads: Small filled blue triangles, pointing in direction of flow
- All arrows UNIDIRECTIONAL — no two-headed arrows
- Dashed blue lines for: return paths, optional flows, async communication, infrastructure relationships
- Arrow labels: 9pt #5F6368, placed ABOVE horizontal segments, RIGHT of vertical segments
- One label per arrow, verb-led phrase (2-6 words)
- Each relationship has exactly ONE arrow — no duplicate arrows between the same two elements
- Minimize crossings — reorganize spatial layout rather than allowing lines to cross

HIERARCHY & LAYOUT:
- The PRIMARY SYSTEM is placed in the center of the diagram, inside a light blue zone
- Person elements on the LEFT side, VERTICALLY CENTERED with the system boundary
- External systems on the RIGHT side or in pink/salmon zones
- Left-to-right primary flow: Users → System → Dependencies
- Elements aligned on an invisible grid; equal spacing between cards
- No arrow should cross another arrow — rearrange layout to prevent crossings

LEGEND: Bottom-right corner. Small horizontal row. Only include categories actually present. Use the zone color swatches (blue = internal, pink = external, etc.) rather than card-style differences, since all cards share the same white style.

GENERAL:
- NO duplicate components — each appears exactly once; route multiple arrows to it
- NO decorative elements — no background patterns, watermarks, textures, ornamental elements
- The aesthetic is clean, flat, and minimal — very "Google". White cards on colored zones. Blue connectors and icons provide the only color accents.
- 16:9 aspect ratio
- All text must be crisp, legible, and correctly spelled
```

## 官方 GCP 图标系统（2025）

2025 年 Google 全面改版了所有产品图标，从 250 多个独立图标精简到约 40 个。分为两级：

### 核心产品图标（4 色，每个产品形状独特）
这些图标使用完整的 Google 品牌四色调色板，形状各具特色：

AlloyDB, Anthos, Apigee, BigQuery, Cloud Run, Cloud SQL, Cloud Storage, Compute Engine, GKE, Google Distributed Cloud, Google Security Operations, Hyperdisk, Looker, Mandiant, Operations, Security Command Center, Spanner, Vertex AI, AI Hypercomputer, Google Threat Intelligence

### 类别图标（2 色，同类别产品共用）
其他所有产品使用 2 色类别图标：

AI/ML, Business Intelligence, Compute, Containers, Data Analytics, Databases, Developer Tools, DevOps, Hybrid & Multicloud, Integration Services, Management Tools, Networking, Observability, Security and Identity, Serverless, Storage

**重要**：旧版双色调蓝色控制台图标已弃用。使用 2025 图标系统。

**下载**：https://cloud.google.com/icons（SVG 和 PNG ZIP）

## 何时使用本风格

- Google Cloud Platform (GCP) 架构
- 多云或云无关的图（中性、专业的外观）
- 尚无对应厂商专用风格时的 Azure 或 AWS 图
- 任何需要简洁、极简、Google 风格美感的图

## 是什么让它看起来“像 Google”

1. **图标在左的白色产品卡片**——没有彩色标题栏。图标在左，名称 + 技术在右。细灰边框。每张卡片看起来都一样。
2. **彩色区域传达边界**——浅蓝表示内部，黄色表示子分组，粉色表示外部/消费方，绿色表示其他领域。说明某个元素归属何处的是区域背景，而不是卡片样式。
3. **白色画布**——始终使用白色背景
4. **官方图标**——每个 GCP 产品都使用其官方单色蓝图标；非 GCP 服务从图标库取图标
5. **蓝色作为主导强调色**——#4285F4 把一切串联起来：连接线、图标、步骤编号、区域标签
6. **充足的留白**——元素有呼吸空间，绝不拥挤
7. **蓝色正交连接线**——只用 90 度转弯的蓝色直线
8. **编号流程步骤**——带白色数字的蓝色圆圈，配解释性图例
9. **基础设施用虚线边框**——区域（region）和可用区（zone）用虚线，观感更轻
10. **无衬线字体**——Google Sans / Open Sans / Roboto
11. **克制用色**——调色板为灰 + 白 + 蓝 + 淡淡的区域底色。干净、扁平。
12. **层级包含**——嵌套区域通过视觉嵌套传达拓扑
13. **无装饰**——没有图案、水印、纹理、渐变、阴影或装饰元素

## 颜色速查

| 颜色 | Hex | 用途 |
|-------|-----|---------|
| Google Blue | #4285F4 | 主强调色、图标、连接线、步骤编号 |
| Blue 100 | #D2E3FC | 浅蓝区域填充 |
| Blue 50 | #E8F0FE | 系统边界区域背景 |
| Yellow 50 | #FEF7E0 | 子分组区域填充 |
| Pink 50 | #FCE8E6 | 外部/消费方区域填充 |
| Green 50 | #E6F4EA | 其他领域区域填充 |
| Gray 900 | #202124 | 主要文字、卡片名称 |
| Gray 700 | #5F6368 | 次要文字、产品名称、描述 |
| Gray 500 | #9AA0A6 | 三级文字、禁用状态 |
| Gray 300 | #DADCE0 | 卡片边框、分隔线 |
| Gray 200 | #E8EAED | 人物卡片背景 |
| Gray 50 | #F8F9FA | 默认区域填充 |
| White | #FFFFFF | 画布、卡片背景 |
| Google Red | #EA4335 | 仅用于产品图标 |
| Google Yellow | #FBBC04 | 仅用于产品图标 |
| Google Green | #34A853 | 仅用于产品图标 |
| Yellow | #FFF9C4 | 标注/保留性说明框 |

## 共享视觉原语（Shared Visual Primitives）

跨多种图类型使用的可复用构件。在此统一定义一次；各类型的参考按名称引用，不要重新
规定。（见 `references/best-practices.md` §7。）

### 状态徽章 + 标准化状态颜色（Status badge）

附在卡片上的小型胶囊/徽章，用于传达其状态。**整个 skill 只用一套颜色**——绝不为单张
图另行发明绿/琥珀/红的含义；如果某类型需要领域映射，在该图的图例中说明，并保持
调色板不变。

- 绿色 `#34A853` — 按计划 / 已完成 / 全新构建（BUILD）/ 已匹配
- 琥珀色 `#F29900` — 有风险 / 进行中 / 需要关注
- 红色 `#EA4335` — 受阻 / 错误 / 不合规
- 灰色 `#9AA0A6` — 外部 / 已有 / 不在范围内 / 不适用
- 蓝色 `#4285F4` — 信息性 / 当前

有两组常用标签使用这套调色板：**生命周期**（`NEW` / `BUILD` / `EXISTING` /
`EXTERNAL`）和 **RAG**（`On track` / `At risk` / `Blocked`）。徽章样式：小型圆角胶囊，
彩色边框 + 同色相浅色填充，8–9pt 标签。始终配一行图例——颜色绝不能是唯一的信号。

### 统计 / KPI 标注卡片（Stat / KPI callout card）

突出陈述一个数字的磁贴。用于高管/总览场景，以及任何汇总成果的图。

- 一个**大号数字**（24–44pt，Google Blue 或状态色）+ 简短标签（≤4 个词）+ 可选的
  变化箭头（▲▼）和/或收益图标。
- 优先使用**对比数对**（"40 hrs → 4 hrs"）或**变化量**（"−90%"），而不是孤立的
  数字——数字需要基线。
- **必须注明来源**（best-practices §4）：每个统计数字都要有出处，或明显标注
  `illustrative` / `target` / `projected`。
- 每个视图控制在 **3–4 个**；满屏数字读起来就是噪声。

### 里程碑与当前位置标记（Milestone & current-position markers）

- **里程碑标记（Milestone marker）** — 边界/时间线节点上的小菱形或 `Material: Flag`；
  已达成为绿色，即将到来为蓝色。始终命名，并（在相关时）标注日期。
- **当前位置标记（Current-position / "you are here" marker）** — 一条垂直的 `#4285F4`
  强调线 + 图钉标签，指示时间线/进程上的当前点。

### 折叠子系统卡片（Collapsed-subsystem card）

用一张卡片代表 N 个隐藏的内部元素，以遵守密度上限（best-practices §2）。标签写子系统
名称 + 数量提示（例如 "Agent Layer [6 specialist agents]"）。可由另一张同级图展开。
使用标准产品卡片语法——不是新的卡片样式。

### 范围 / 态势标注（Scope / posture callout）

对现有**标注框（annotation callout）**（黄色 `#FFF9C4` 圆角框，深色文字）的一种带标签
用法，用一行陈述句说明图的范围、态势（当前定位）或保留性说明（例如
"Recommendations-only today; extensible to action"、"Pilot scope — Great Lakes East"）。
放在底部居中或某个角落。每个视图一个，最多两个。
