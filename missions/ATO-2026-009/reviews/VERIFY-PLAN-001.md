# Verify Plan VERIFY-PLAN-001

- Mission：`ATO-2026-009`
- 来源：`reviews/IMPLEMENTATION-PACKET-001.md`（REV-07）
- 记录：ORCH-01，2026-12-02
- 状态：approved for implementation

## Owner decisions on Packet §11.4

| # | 决定 |
|---|---|
| C-1 | 不扩 `allowed_paths`；接受 `docs/playbook.html` 协议词表滞后（R-01），登记为 known gap，后续由 DOC-SYNC/独立 Mission 补 |
| C-2 | 本 Mission **不创建远端 label**；只交付 `labels.yml` 源清单。Phase 2 或单独授权后再创建 |
| C-3 | Issue #1 正文与 `issue-draft-git-orchestration.md` 一致（本会话创建），无需增量 |
| C-4 | GitLab 只做对象映射与降级路径；Phase 1 不交付 GitLab 模板 |

## Gates（全部在 `.worktrees/ato-2026-009` 执行）

| ID | 命令 | 通过标准 |
|---|---|---|
| C1 | §10.1 PyYAML 解析 5 个 YAML | 5 行 ok，exit 0 |
| C2 | §10.2 结构断言 | `structure ok`，exit 0 |
| C3 | §10.3 grep 断言（6 组） | 无缺失/无违规，exit 0 |
| C4 | `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | 末行 `OK:`，exit 0 |
| C5 | `git diff --name-only main...HEAD` + `git status --porcelain` | 恰好 7 个文件；无临时文件 |
| C6 | REV-07 全量复核 | APPROVE，含 §9.4 六句抽检 |

## Stop conditions

- 需要改 `mission.schema.json` / `validate_mission.py` / `check_package.py` → BLOCKED。
- 需要创建 label / Project / Milestone / 远程 Issue → BLOCKED（本 Mission 不做）。
- 需要改 `docs/` / `README*` / `locale/` → BLOCKED。
- YAML 无法在允许文件内修复 → BLOCKED。
- 发现现有 `mission.yml` 被依赖且改动会破坏 → BLOCKED。

## Evidence

- 测试输出、YAML 解析、grep、diff：`missions/ATO-2026-009/evidence/EVIDENCE-001.md`（ORCH-01 汇总）。
- 实现分支：`mission/ATO-2026-009/git-orchestration`；Review 以 `git diff` 核对。
- 合并后：Issue #1 回贴 `MISSION-EVIDENCE` 评论，再关闭。
