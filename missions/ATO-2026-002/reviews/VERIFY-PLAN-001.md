# Verify Plan VERIFY-PLAN-001

- Mission：`ATO-2026-002`
- 来源：`reviews/IMPLEMENTATION-PACKET-001.md` §6（REV-02）
- 记录：ORCH-01，2026-12-02
- 状态：approved for implementation

## Gates

| ID | 命令 | 通过标准 |
|---|---|---|
| C1 | `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v` | `Ran 9 tests` + `OK` |
| C2 | `python3 skills/agent-mission-team/scripts/validate_mission.py skills/agent-mission-team/assets/examples/minimal-mission.json` | 退出码 0，首行 `OK:` |
| C3 | 旧 Manifest（移除 `assignments`）调用 `validate()` | 返回 `[]` |
| C4 | `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | 退出码 0，末行 `OK:` |
| C5 | owner 改为 `DEV-99` 的探针 | 错误含 `assignments[0].owner` 与 `approved team agent ID` |
| C6 | 空数组 / `null` / 21 任务探针 | 分别报 `non-empty array` / `must be a list` / `at most 20 tasks` |
| C7 | `git status --short`、`git diff --name-only` | 恰好 7 个文件（6 改 + 1 新），无 `missions/`、`docs/`、`bin/`、`package.json` |

## Stop conditions

- S1 需要改允许清单外的文件（尤其 `init_mission.py`、`check_package.py`、`package.json`）→ 停，回报 ORCH-01。
- S2 `check_package.py` 报 schema/示例错误 → 停，禁止改 `check_package.py` 迁就。
- S3 测试数不是 9 或错误消息缺字段路径 → 停，按 Packet §4.3 修正。
- S4 C2/C3/C4 任一失败 → 停，禁止跳过或吞错。
- S6 仅因环境缺 node/npm/网络失败 → 记录原始错误，作为环境阻塞上报。

## Evidence

- 测试输出、命令与退出码：`missions/ATO-2026-002/evidence/EVIDENCE-001.md`（由 ORCH-01 汇总）。
- 实现 diff：worktree `mission/ATO-2026-002/skill-assignments`，Review 以 `git diff` 核对。
