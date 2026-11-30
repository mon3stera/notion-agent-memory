# Harness Bridges（桥接适配层规范）

本目录存放各 AI Agent Harness 的薄适配壳。所有领域协议、Notion Schema 与核心工作流均以仓库根目录的 [`core/`](../core/) 为**唯一事实源（Single Source of Truth）**，由 [`scripts/build_bridges.py`](../scripts/build_bridges.py) 自动生成。

> **维护纪律**：修改记忆协议、字段 Schema 或工作流逻辑时，只改 `core/`，然后运行 `python scripts/build_bridges.py` 重新生成，并用 `--check` 校验零漂移。不要手改生成的 bridge 文件。

---

## 已内置的 Bridges

| Harness | 路径 | 形态 | 安装方式 |
| :--- | :--- | :--- | :--- |
| **Antigravity** | [`bridges/antigravity/`](./antigravity/) | 原生 Plugin（含内置 MCP、`rules/`、`skills/`、图标） | `agy plugin install ./bridges/antigravity` |

---

## Bridge Contract（如何新增一个 Harness 适配层）

任何支持 MCP + 持久化指令的 Agent Harness（如 Claude Code、Codex CLI、Cursor、Windsurf、OpenCode 等）只需实现以下 **5 项薄桥接职责**，即可无缝接入同一套 Notion 四层记忆库：

1. **MCP 注册（`core/mcp.json`）**：将 `https://mcp.notion.com/mcp`（Streamable HTTP + OAuth2）转换为目标 Harness 的 MCP 配置格式（例如 `.mcp.json`、`config.toml`、`mcp_config.json`）。
2. **协议常驻注入（`core/protocol.md`）**：把总协议映射为目标 Harness 的常驻指令文件（例如 `CLAUDE.md`、`AGENTS.md`、`.cursor/rules/*.mdc`），并附加该 Harness 的本地路径说明。
3. **L1 启动热缓存（`core/l1-template.md`）**：包装目标 Harness 所需的启动注入格式（例如 Antigravity 的 `trigger: always_on`、Cursor 的 `alwaysApply: true`、Claude Code 的 `@L1_CORE_MEMORY.md`）与单文件容量守卫。
4. **工作流按需封装（`core/workflows/{init,ops,dream}.md`）**：将 3 套工作流包装为目标 Harness 的 Skill / Slash Command / Prompt 模板，并补充该 Harness 的 MCP 授权提示与默认 `来源Agent` 值。
5. **Dream 周期调度（可选）**：说明如何在目标 Harness 或操作系统（如 `/schedule`、cron、GitHub Actions）上每周触发 `dream` 整理任务。

### 扩展步骤
1. 在 `scripts/adapters/<harness>.json` 添加声明配置；
2. 在 `scripts/build_bridges.py` 注册 `build_<harness>()` 并加入 `BUILDERS`；
3. 运行 `python scripts/build_bridges.py` 生成 `bridges/<harness>/`；
4. 运行 `python scripts/build_bridges.py --check` 确认零漂移后提交。
