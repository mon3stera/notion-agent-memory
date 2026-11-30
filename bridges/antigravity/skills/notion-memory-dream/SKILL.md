---
name: notion-memory-dream
description: >-
  Run the periodic Dream memory consolidation job: scan the past 7 days of
  unprocessed L3 episodic logs in Notion, cluster and distill durable insights
  into L2/L4 using search-before-write and conflict overwrite, promote or prune
  L1 Core Memory within its 40,000-character budget, sync the local L1 cache,
  mark processed L3 entries, and output a weekly Dream Report. Use when the
  user asks to run Dream consolidation, organize weekly memories, or via a
  weekly scheduled run.
---

# Notion 记忆系统 Dream 周期性整理工作流（Weekly Consolidation）

「Dream 机制」模拟人脑睡眠时的记忆巩固：定期回看近期碎片化的情景日志（L3），滤除噪音，把真正长期有价值的结论沉淀进语义记忆层（L2/L4），把最高频的全局认知升维进核心记忆（L1），同时清理过时信息，防止记忆库腐烂与膨胀。

---

## 执行步骤

### Step 1：扫描待整理的 L3 情景日志
1. 读取协议坐标表中的 `L1_PAGE_ID`、L2 的 Database/Data Source ID、L3 的 Database/Data Source ID。若任一项未初始化，提示先运行 `notion-memory-init`。
2. 查询 `L3 Data Source ID`，筛选条件：
   - `日期` 在 **过去 7 天内**（若用户明确要求「整理所有未整理的日志」或跨周漏跑，则放宽至全部 `Dream状态 = 待整理` 的条目）；
   - `Dream状态 = 待整理`。
3. 先拉取所有命中条目的属性（`名称`、`日期`、`摘要`、`类型`、`标签`、`来源Agent`）；仅对信息量高或可能包含可复用结论的条目按需读取其正文。
4. 若没有任何 `待整理` 条目，简短汇报「本周无新增待整理 L3 日志」，并跳至 Step 4 仅做一次 L1/L2 健康度快检（或直接结束）。

---

### Step 2：信号过滤与主题聚类
将扫描到的 L3 日志按项目/主题聚类，并逐条分类评估：

| 分类 | 判断标准 | 处理动作 |
| :--- | :--- | :--- |
| **晋升 L2（含 L4）** | 形成稳定结论、可复用的踩坑根因与解法、明确的技术/架构决策、长期偏好、值得收藏的参考资料或规范 | 进入 Step 3，执行写前先查 & 冲突覆盖写入 L2/L4 |
| **晋升/更新 L1** | 涉及全局性用户画像变更、高频工作环境变化、新启动/已完结的活跃项目、新的跨项目长期硬约束 | 记入 L1 候选变更集，在 Step 4 统一合并与瘦身 |
| **仅保留在 L3** | 一次性过程记录、已解决但无通用复用价值的琐事、纯阶段流水账 | 不写入 L2/L1，在 Step 5 标记为 `Dream状态 = 仅保留` |
| **需人工确认** | 出现模棱两可的重大偏好冲突或不确定是否彻底放弃的长期决策 | 在 L2 记为 `状态 = 待确认` 或暂缓覆盖，列入 Dream 报告末尾请用户拍板 |

---

### Step 3：沉淀到 L2/L4（严格执行写前先查与冲突覆盖）
对每一条待晋升的洞察，严格遵守 `notion-memory-ops` 的 Upsert 规则：
1. **写前先查**：在 `L2` 执行关键词 + 语义搜索。
2. **合并 / 覆盖 / 新建**：
   - 无匹配 → 在 `L2 Data Source ID` 新建条目（`状态 = 生效中`，`来源 = Dream提炼`，`更新时间 = 今天`），长篇细节写入 L4 正文。
   - 已有相关条目 → 原地合并摘要与 L4 正文，或覆盖冲突旧结论并在 `## 变更历史` 注明由哪条 L3 日志（含日期）触发变更。
   - 若旧条目因时间推移明显失效 → 标为 `已过时` 或 `已归档`。
3. **去重检查**：确认本次触达的主题下不存在互相冲突的多条 `生效中` 记忆。

---

### Step 4：L1 核心记忆升维、淘汰与双向同步
1. 读取 Notion `L1_PAGE_ID` 的最新内容（确保包含用户在 Notion App 里的手工修改，**绝不丢弃用户手改内容**）。
2. 结合 Step 2 的 L1 候选变更集，执行两件事：
   - **升维**：把真正全局、高频、长期稳定的核心认知合入对应章节；若某份 L2/L4 深度规范极常被引用，仅在「5. L2 关键入口索引」加一行标题索引，不把长文搬进 L1。
   - **淘汰（瘦身）**：将已完结的项目从 L1 移出（确保其在 L2 有归档条目）、合并冗长表述、删除已失效约束。
3. **容量校验**：
   - 校验 Notion `L1` 总字符数 **≤ 40,000 字符**；
   - 遵循当前 Harness 桥接说明中的本地热缓存格式与字节上限守卫。
4. 将更新后的 L1 同步写回 Notion `L1_PAGE_ID` 与本地热缓存，刷新 `Last Synced` 时间戳。

---

### Step 5：回写 L3 状态
逐条更新本次处理过的 L3 日志：
- 已提炼内容进入 L2 或 L1 的日志 → `Dream状态 = 已提炼`
- 未提炼但留存按时间备查的日志 → `Dream状态 = 仅保留`

---

### Step 6：输出 Dream 整理报告
以清晰简洁的 Markdown 向用户汇报本次整理结果：
- **扫描范围**：起止日期、共扫描 L3 条数（`已提炼` X 条 / `仅保留` Y 条）
- **L2/L4 变更清单**：新建、合并更新、冲突覆盖或归档的条目名称与核心变化
- **L1 核心记忆变更**：新增/淘汰了什么，当前字符数（如 `3,420 / 40,000 字符`）与本地热缓存状态
- **待人工确认项（如有）**：需要用户裁决的冲突或模糊点

---

## Antigravity Harness 桥接适配说明

- **定时触发方式**：推荐在 Antigravity 中通过 `/schedule` 配置每周固定任务（例如每周日 21:00 运行本 Skill），也可由用户随时手动触发。
- **本地 L1 热缓存守卫**：同步写回 `~/.gemini/config/plugins/notion-memory/rules/L1_CORE_MEMORY.md`（以实际插件目录为准）时，**必须保留顶部 `trigger: always_on` frontmatter**；若 UTF-8 字节数超过 20,000 字节，按章节拆分至 `rules/L1_CORE_EXT.md`（同样保留 `trigger: always_on`）。
