# Verify Plan VERIFY-PLAN-001

- Mission：`ATO-2026-005`
- 来源：`reviews/IMPLEMENTATION-PACKET-001.md`（REV-05）
- 记录：ORCH-01，2026-12-02
- 状态：approved for implementation

## Owner decisions on Packet §13

| # | 决定 |
|---|---|
| P1 | 不改 `assets/examples/minimal-mission.json`；hiring 的 schema 契约由测试 #33 保护 |
| P2 | 保留 `hires[].acceptance` 为必填 |
| P3 | 角色词表封闭为 `{ui, architect, dba}` |
| P4 | hire ID 大写 token，且不得与 team agent ID 冲突 |
| P5 | 专家不计入 `team_manifest.max_concurrent_agents`；由 `hiring_policy.max_active` 单独约束 |
| A2（补充） | `hiring_policy.read_only_roles` 缺省时，validator 按内置默认 `{architect, dba}` 执行 H20；文档同步写明 |
| A3（REV-06 复审后补充） | 修 3 处 schema↔validator 漂移：`enabled` 必须为布尔；hire id 长度 3–32；`write_allowlist` 最多 20 条；`max_active/max_per_mission` 上限 20。保持 42 个测试方法，只在现有用例内加子例 |

## Gates（全部在 worktree `.worktrees/ato-2026-005` 执行）

| ID | 命令 | 通过标准 |
|---|---|---|
| C1 | `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v` | `Ran 42 tests` + `OK`（9 旧 + 33 新） |
| C2 | `python3 skills/agent-mission-team/scripts/validate_mission.py <repo>/missions/ATO-2026-005/mission.json` | OK（无 hiring 字段的旧 Manifest 兼容） |
| C3 | `python3 skills/agent-mission-team/scripts/validate_mission.py skills/agent-mission-team/assets/examples/minimal-mission.json` | OK |
| C4 | `python3 -m json.tool skills/agent-mission-team/references/mission.schema.json > /dev/null` | exit 0 |
| C5 | `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | exit 0，末行 OK |
| C6 | `git status --porcelain` + `git diff --stat` | 恰 10 个路径（6 改 + 4 新）；无 `missions/`、`docs/`、`bin/`、`package.json` |
| C7 | CLI 负例：有 `hires` 无 `hiring_policy` | exit 1，含 `hiring_policy` |
| C8 | 文档一致性 grep（Packet §9.8） | 全部符合 |

## Stop conditions

- 需要改允许清单外的文件（尤其 `package.json`、`check_package.py`、示例 Manifest）→ BLOCKED。
- 需要改既有 9 个测试方法 → BLOCKED。
- `npm pack` 未收录新模板/角色目录 → BLOCKED，附 `npm pack --dry-run --json`。
- 需改 `team_manifest.subagents_report_to` 才能通过 → 直接拒绝并 BLOCKED。
- A2 无法在不新增测试方法的情况下覆盖 → 在现有测试 #23 内加子例，不新增方法。

## Evidence

- 测试输出、命令退出码、diff 统计：`missions/ATO-2026-005/evidence/EVIDENCE-001.md`（ORCH-01 汇总）。
- 实现分支：`mission/ATO-2026-005/specialist-hiring`，由 Review 以 `git diff` 核对。
