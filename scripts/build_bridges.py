#!/usr/bin/env python3
"""Generate harness-specific bridges from the harness-agnostic core/ specs.

Zero third-party dependencies (Python 3 stdlib only).

Usage:
    python scripts/build_bridges.py          # Build all configured bridges
    python scripts/build_bridges.py --check  # Verify bridges/ matches core/ (CI drift check)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "core"
ADAPTERS_DIR = REPO_ROOT / "scripts" / "adapters"
BRIDGES_DIR = REPO_ROOT / "bridges"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def read_json(path: Path) -> dict:
    return json.loads(read_text(path))


def yaml_folded_description(desc: str) -> str:
    words = desc.split()
    lines = []
    current = " "
    for word in words:
        if len(current) + len(word) + 1 > 78 and current.strip():
            lines.append(" " + current.strip())
            current = " " + word
        else:
            current += (" " if current.strip() else "") + word
    if current.strip():
        lines.append(" " + current.strip())
    return "\n".join(f"  {line.strip()}" for line in lines)


def build_antigravity() -> Dict[Path, str]:
    adapter = read_json(ADAPTERS_DIR / "antigravity.json")
    core_mcp = read_json(CORE_DIR / "mcp.json")
    out_root = BRIDGES_DIR / "antigravity"
    install_dir = adapter["defaultInstallDir"]
    mcp_name = adapter["mcpServerName"]

    files: Dict[Path, str] = {}

    # 1. plugin.json
    files[out_root / "plugin.json"] = (
        json.dumps(adapter["plugin"], ensure_ascii=False, indent=2) + "\n"
    )

    # 2. mcp_config.json
    mcp_config = {
        "mcpServers": {
            mcp_name: {
                "url": core_mcp["url"],
            }
        }
    }
    files[out_root / "mcp_config.json"] = (
        json.dumps(mcp_config, ensure_ascii=False, indent=2) + "\n"
    )

    # 3. assets/logo.svg
    files[out_root / "assets" / "logo.svg"] = read_text(
        CORE_DIR / "assets" / "logo.svg"
    )

    # 4. rules/AGENTS.md (core/protocol.md + Antigravity bridge notes)
    protocol = read_text(CORE_DIR / "protocol.md").rstrip("\n")
    ag_protocol_bridge = f"""
---

## 5. Antigravity Harness 桥接说明

- **协议与坐标文件**：本插件目录下的 `rules/AGENTS.md`（默认安装路径 `{install_dir}/rules/AGENTS.md`）。
- **本地 L1 热缓存**：本插件目录下的 `rules/L1_CORE_MEMORY.md`（顶部**必须保留** `trigger: always_on` YAML frontmatter，否则 Antigravity 不会自动注入）。
- **单规则文件 24 KB 守卫**：Antigravity 单条规则文件上限为 24 KB；本地 `L1_CORE_MEMORY.md` 建议控制在 ≤ 20 KB，超出时自动按章节拆分至同目录 `rules/L1_CORE_EXT.md`（同样保留 `trigger: always_on` frontmatter）。
- **内置 MCP 服务名**：`{mcp_name}`（指向 `{core_mcp["url"]}`）。
"""
    files[out_root / "rules" / "AGENTS.md"] = protocol + "\n" + ag_protocol_bridge

    # 5. rules/L1_CORE_MEMORY.md (trigger: always_on + core/l1-template.md)
    l1_template = read_text(CORE_DIR / "l1-template.md").lstrip("\n")
    files[out_root / "rules" / "L1_CORE_MEMORY.md"] = (
        "---\ntrigger: always_on\n---\n\n" + l1_template
    )

    # 6. skills/*
    bridge_notes = {
        "notion-memory-init": f"""
---

## Antigravity Harness 桥接适配说明

- **内置 MCP 授权**：本插件已内置 `mcp_config.json`（服务名 `{mcp_name}`，URL `{core_mcp["url"]}`）。若未检测到 Notion MCP 工具，引导用户在 Antigravity CLI 运行 `/mcp`（或桌面端 **MCP Servers** 面板）完成 OAuth 授权后新开会话重试。
- **Schema 参考文件**：初始化建库时直接读取同目录 [references/schema.md](./references/schema.md)。
- **本地坐标与热缓存路径**：优先以当前已加载 `rules/AGENTS.md` 所在的实际插件目录为准（默认 `{install_dir}/`）：
  - 坐标文件：`rules/AGENTS.md`
  - L1 热缓存：`rules/L1_CORE_MEMORY.md`（写入或同步时**必须保留**顶部 `trigger: always_on` YAML frontmatter）
- **24 KB 本地截断守卫**：若从 Notion 拉取的 L1 正文超过 20,000 UTF-8 字节，按章节拆分至同目录 `rules/L1_CORE_EXT.md`（同样保留 `trigger: always_on` frontmatter）。
""",
        "notion-memory-ops": f"""
---

## Antigravity Harness 桥接适配说明

- **本地坐标与热缓存路径**：以当前已加载 `rules/AGENTS.md` 所在的实际插件目录为准（默认 `{install_dir}/`）。
- **默认来源 Agent**：写入 L3 情景日志时，若非搬运其他客户端对话，`来源Agent` 默认填写 `Antigravity`。
- **L1 本地注入守卫（Antigravity 24 KB 单规则文件上限）**：
  - 写入本地 `rules/L1_CORE_MEMORY.md` 时**必须始终保留顶部 YAML frontmatter `trigger: always_on`**。
  - 写入前检查 UTF-8 字节数：≤ 20,000 字节单文件保存（若 `rules/L1_CORE_EXT.md` 不再需要则移除）；若 > 20,000 字节且 Notion 总字符仍 ≤ 40,000，则将 1–3 节保留在 `rules/L1_CORE_MEMORY.md`（≤ 20 KB），4–5 节拆分写入同目录 `rules/L1_CORE_EXT.md`（≤ 20 KB，同样带 `trigger: always_on`）。
""",
        "notion-memory-dream": f"""
---

## Antigravity Harness 桥接适配说明

- **定时触发方式**：推荐在 Antigravity 中通过 `/schedule` 配置每周固定任务（例如每周日 21:00 运行本 Skill），也可由用户随时手动触发。
- **本地 L1 热缓存守卫**：同步写回 `{install_dir}/rules/L1_CORE_MEMORY.md`（以实际插件目录为准）时，**必须保留顶部 `trigger: always_on` frontmatter**；若 UTF-8 字节数超过 20,000 字节，按章节拆分至 `rules/L1_CORE_EXT.md`（同样保留 `trigger: always_on`）。
""",
    }

    for skill_name, skill_meta in adapter["skills"].items():
        workflow_body = read_text(CORE_DIR / "workflows" / skill_meta["workflow"]).rstrip("\n")
        frontmatter = (
            f"---\n"
            f"name: {skill_name}\n"
            f"description: >-\n"
            f"{yaml_folded_description(skill_meta['description'])}\n"
            f"---\n\n"
        )
        skill_content = frontmatter + workflow_body + "\n" + bridge_notes[skill_name]
        files[out_root / "skills" / skill_name / "SKILL.md"] = skill_content

    # Mirror core/schema.md into notion-memory-init/references/schema.md
    files[out_root / "skills" / "notion-memory-init" / "references" / "schema.md"] = (
        read_text(CORE_DIR / "schema.md")
    )

    return files


BUILDERS = {
    "antigravity": build_antigravity,
}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build or check harness bridges from core/ specs."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated bridges are up to date without writing files.",
    )
    args = parser.parse_args()

    all_files: Dict[Path, str] = {}
    for name, builder in BUILDERS.items():
        all_files.update(builder())

    if args.check:
        stale = []
        for path, expected in sorted(all_files.items()):
            if not path.exists():
                stale.append(f"MISSING: {path.relative_to(REPO_ROOT)}")
            else:
                actual = read_text(path)
                if actual != expected:
                    stale.append(f"OUTDATED: {path.relative_to(REPO_ROOT)}")
        if stale:
            print("Bridge drift detected! Run `python scripts/build_bridges.py` to sync:")
            for item in stale:
                print(f"  - {item}")
            return 1
        print(f"OK: All {len(all_files)} generated bridge files are in sync with core/.")
        return 0

    for path, content in sorted(all_files.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {path.relative_to(REPO_ROOT)}")

    print(f"\nGenerated {len(all_files)} bridge files from core/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
