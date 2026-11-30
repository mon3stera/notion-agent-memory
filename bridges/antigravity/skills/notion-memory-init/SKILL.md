---
name: notion-memory-init
description: >-
  Initialize or rebind the Notion four-layer cross-agent memory system (Hub
  page, L1 Core Memory page, L2 General Memory database with L4 body docs, and
  L3 Episodic Log database), then write their Notion IDs and Data Source IDs
  back into the plugin configuration and sync the local L1 cache. Use when
  setting up the Notion memory system for the first time, migrating to a new
  machine, when AGENTS.md shows UNINITIALIZED IDs, or when the user asks to
  initialize/rebuild/rebind their Notion memory space.
---

# Notion 四层记忆库初始化与换机绑定工作流

使用本工作流通过 Notion 官方远程 MCP 完成两种场景之一：
- **首次建库**：在用户的 Notion Workspace 中一键创建完整的 L1 / L2 / L3 结构；
- **换机迁移 / 绑定已有库**：搜索并绑定已存在的 Notion 四层记忆资产，自动拉取云端 L1 核心记忆到本地热缓存。

## 前置检查

1. 检查当前会话是否已加载 Notion MCP 工具（例如 `notion-search`、`notion-fetch`、`notion-create-pages`、`notion-create-database`、`notion-query-data-sources` 等）。
2. **若未加载 Notion MCP 工具**：停止执行，按下方「Harness 桥接适配说明」中的步骤引导用户完成 Notion OAuth 授权登录，待新会话加载工具后重试。

## 执行步骤

### Step 1：探测已有资产，分流「绑定」或「新建」
1. 用 Notion 搜索工具检索 Workspace 中是否已存在 `AI 记忆中枢`、`L1 核心记忆`、`L2 通用记忆库`、`L3 情景日志`。
2. **若已找到完整或部分现有资产**：
   - 展示找到的页面/数据库名称与链接，确认用户是要**直接绑定已有记忆库（换机迁移推荐）**还是**新建一套**，绝不静默覆盖用户已有数据。
   - 若选择**直接绑定**：对 L2 与 L3 数据库调用 `notion-fetch` 获取其真实 Page/Database ID 以及 **Data Source ID（`collection://...`）**，然后直接跳到 **Step 3**。
3. **若为首次新建**：
   - 若用户指定了父页面（链接或标题），先定位该父页面 ID；否则询问是否直接创建在 Workspace 私有顶层或指定父页面下，然后进入 **Step 2**。

### Step 2：按 Schema 创建四层资产（仅新建流程）
严格参照 `schema.md` 规范依次创建：
1. **Hub 总控页**：`🧠 AI 记忆中枢`（写入四层说明简介）。
2. **L1 核心记忆页**：在 Hub 页下创建子页面 `🧭 L1 核心记忆`，填入初始纯文本模板。
3. **L2 通用记忆库**：在 Hub 页下创建数据库 `🧠 L2 通用记忆库`，配置完整字段（`名称`、`摘要`、`类别`、`状态`、`重要度`、`标签`、`来源`、`更新时间`），并记录其 Database ID 与 Data Source ID（`collection://...`）。
4. **L3 情景日志**：在 Hub 页下创建数据库 `📅 L3 情景日志`，配置完整字段（`名称`、`日期`、`摘要`、`类型`、`标签`、`来源Agent`、`Dream状态`），并记录其 Database ID 与 Data Source ID（`collection://...`）。

> 若 Notion MCP 工具在创建数据库时的参数格式有细微差异，先查看当前工具的输入 schema，确保 Select 选项完整无遗漏；若部分 Select 选项无法在建表时预置，可在首条记录或更新数据源时补齐。

### Step 3：回填本地坐标与同步 L1 热缓存
1. 按当前 Harness 的协议坐标文件路径，将坐标表中的 `UNINITIALIZED` 替换为真实 Notion ID 与 Data Source ID（Hub / L1 / L2 / L3）。
2. 从 Notion 拉取 `🧭 L1 核心记忆` 的最新全文，写入当前 Harness 的本地 L1 热缓存文件，更新 `Last Synced` 为当前日期时间与真实 Page ID，并遵守当前 Harness 的本地文件格式与容量守卫。

### Step 4：端到端验证
1. 用 Notion 读取/查询工具分别验证：
   - 成功读取 `L1` 页面内容；
   - 成功查询 `L2` 数据源结构；
   - 成功查询 `L3` 数据源结构。
2. 向用户展示绑定/创建好的 4 个 Notion 对象链接与 ID，并提醒用户在后续新会话中本地 L1 核心记忆将自动生效。

---

## Antigravity Harness 桥接适配说明

- **内置 MCP 授权**：本插件已内置 `mcp_config.json`（服务名 `notion-memory-notion`，URL `https://mcp.notion.com/mcp`）。若未检测到 Notion MCP 工具，引导用户在 Antigravity CLI 运行 `/mcp`（或桌面端 **MCP Servers** 面板）完成 OAuth 授权后新开会话重试。
- **Schema 参考文件**：初始化建库时直接读取同目录 [references/schema.md](./references/schema.md)。
- **本地坐标与热缓存路径**：优先以当前已加载 `rules/AGENTS.md` 所在的实际插件目录为准（默认 `~/.gemini/config/plugins/notion-memory/`）：
  - 坐标文件：`rules/AGENTS.md`
  - L1 热缓存：`rules/L1_CORE_MEMORY.md`（写入或同步时**必须保留**顶部 `trigger: always_on` YAML frontmatter）
- **24 KB 本地截断守卫**：若从 Notion 拉取的 L1 正文超过 20,000 UTF-8 字节，按章节拆分至同目录 `rules/L1_CORE_EXT.md`（同样保留 `trigger: always_on` frontmatter）。
