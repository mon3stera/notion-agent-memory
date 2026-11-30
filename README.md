# Notion Agent Memory (`notion-agent-memory`)

一套 **Harness 无关**、基于 **Notion 官方远程 MCP** 的跨 Agent **L1–L4 四层记忆系统**，内置 **渐进式披露**、**写前先查与冲突覆盖** 以及 **每周 Dream 记忆巩固整理** 三大机制。

采用 **`core/`（Harness 无关核心层） + `bridges/`（薄桥接适配层）** 架构：一份核心协议与工作流维护，自动生成各 Agent 客户端的原生插件/配置包，实现多端、多 Agent 记忆大统一。

---

## 整体架构：Core + Bridge + 四层记忆

```mermaid
flowchart LR
    subgraph Core["core/（Harness 无关唯一事实源）"]
        P["protocol.md<br/>四层协议 & 治理规范"]
        S["schema.md<br/>Notion L1–L4 Schema"]
        W["workflows/<br/>init · ops · dream"]
        M["mcp.json<br/>Notion 远程 MCP"]
    end

    B["scripts/build_bridges.py<br/>零依赖同步生成 (--check 防漂移)"]

    subgraph Bridges["bridges/（各客户端薄适配壳）"]
        AG["bridges/antigravity/<br/>Antigravity 原生 Plugin"]
        EXT["未来可扩展:<br/>Claude Code · Codex · Cursor ..."]
    end

    Notion[("Notion Workspace<br/>🧭 L1 核心 · 🧠 L2 语义(+L4正文) · 📅 L3 情景")]

    Core --> B --> Bridges
    AG <-->|"Notion MCP (OAuth)"| Notion
    EXT -.->|"同一份 Notion 记忆库"| Notion
```

### 四层记忆模型（L1–L4）

| 层级 | Notion 载体 | 存放内容 | 加载策略（渐进式披露） |
| :--- | :--- | :--- | :--- |
| **L1 核心记忆** | 纯文本页面 `🧭 L1 核心记忆` | 用户画像、沟通偏好、常用环境、活跃项目、长期硬约束、L2 快捷索引 | 每次会话启动通过本地 L1 热缓存自动注入（Notion 硬上限 ≤ 40,000 字符；与 Notion 双向同步） |
| **L2 语义记忆** | 数据库 `🧠 L2 通用记忆库` | 长期事实、观点、偏好、项目背景、技术决策、规范、资源 | 默认不查；按需筛选 `状态 = 生效中` 或语义搜索，**先只读属性与摘要** |
| **L3 情景日志** | 数据库 `📅 L3 情景日志` | 跨 Agent 对话摘要、临时想法、阶段进度、踩坑排错记录 | **默认绝不查询**；仅在回溯近期对话/排错/周报时按近 3–7 天日期过滤 |
| **L4 深度文档** | L2 条目的页面正文 Markdown | 长篇调研报告、参考资料、大段代码规范、详尽架构设计 | 最后按需读取，仅针对 L2 命中的 1–3 个条目加载正文 |

### 三大核心机制

1. **渐进式披露**：按 `L1 → L2 摘要 → L4 正文 / L3 短期窗口` 逐层按需加载，控制上下文噪音与 Token 消耗。
2. **写前先查与冲突覆盖**：任何写入 L2 前强制关键词 + 语义查重，按「新建 / 原地合并 / 冲突覆盖（或旧条目标 `已过时`）」三选一裁决，杜绝相互矛盾的「生效中」记忆。
3. **每周 Dream 整理**：定期扫描过去 7 天 `Dream状态 = 待整理` 的 L3 日志，聚合并提炼长期价值沉淀进 L2/L4，动态升维与瘦身 L1，回写 L3 状态并输出周度 Dream 报告。

---

## 快速安装：Antigravity Bridge

### 1. 安装插件

```bash
git clone https://github.com/mon3stera/notion-agent-memory.git
agy plugin install ./notion-agent-memory/bridges/antigravity
```

> 也可以直接把 `bridges/antigravity/` 复制到 `~/.gemini/config/plugins/notion-memory/`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\notion-memory\`）。

### 2. 完成 Notion OAuth 授权

插件已内置 `mcp_config.json`（服务名 `notion-memory-notion`，指向 `https://mcp.notion.com/mcp`，带插件前缀不与个人全局 `notion` 冲突）。

启动新会话完成授权：
- **Antigravity CLI (`agy`)**：输入 `/mcp` → 找到 `notion-memory-notion` → 完成浏览器 OAuth 登录。
- **Antigravity 桌面端 / IDE**：打开 **更多选项 (`...`) → MCP Servers** → 找到 `notion-memory-notion` 点击 **Authenticate**。

### 3. 一键初始化或换机绑定

在授权后的新会话中直接发送：
- **首次使用**：`帮我初始化 Notion 记忆库` → 自动在 Notion 创建完整四层结构并回填 Page ID 与 Data Source ID。
- **换机迁移（零隐私泄露）**：`绑定我已有的 Notion 记忆库` → 自动探测云端已有四层资产、回填坐标并拉取最新 L1 到本地热缓存。

### 4. 日常使用与每周 Dream 定时任务

- 同步会话/排错到 L3：`把刚才的排查过程同步到 L3 情景日志`
- 沉淀长期规范/调研到 L2/L4：`把这份方案记到 L2，详细内容放正文`
- 手工改完 Notion L1 后刷新本地：`从 Notion 刷新一下 L1 核心记忆`
- 开启每周自动 Dream：在 Antigravity 使用 `/schedule` 创建每周任务（如每周日 21:00），提示词填：`运行 notion-memory-dream，扫描过去 7 天待整理的 L3 日志并输出周度 Dream 报告`。

---

## 仓库结构与维护流程

```text
notion-agent-memory/
├── core/                               # 【Harness 无关核心层 — 唯一事实源】
│   ├── protocol.md                     # 四层协议、渐进式披露与写入治理规范
│   ├── l1-template.md                  # L1 纯文本模板
│   ├── schema.md                       # Notion 页面与数据库完整字段 Schema
│   ├── mcp.json                        # 标准 Notion 官方远程 MCP 定义
│   ├── assets/logo.svg                 # 品牌矢量图标
│   └── workflows/
│       ├── init.md                     # 首次建库 & 换机一键绑定工作流
│       ├── ops.md                      # 日常检索、Upsert、L1/L3 同步工作流
│       └── dream.md                    # 每周 Dream 记忆巩固工作流
├── scripts/
│   ├── adapters/antigravity.json       # Antigravity 桥接声明配置
│   └── build_bridges.py                # 零依赖 Python 3 同步脚本（支持 --check）
└── bridges/
    ├── README.md                       # 新 Harness 的 Bridge Contract 接口规范
    └── antigravity/                    # [由脚本生成] 可直接安装的 Antigravity 插件包
```

### 修改核心协议或新增 Harness

```bash
# 1. 只编辑 core/ 下的协议、Schema 或工作流
# 2. 重新同步生成所有 bridges/
python scripts/build_bridges.py

# 3. 漂移检查 + Antigravity 严格校验
python scripts/build_bridges.py --check
agy plugin validate ./bridges/antigravity --strict
```

如需接入 Claude Code、Codex CLI、Cursor 等其他 Harness，参考 [bridges/README.md](./bridges/README.md) 的 Bridge Contract 即可快速扩展。
