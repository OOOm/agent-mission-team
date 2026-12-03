# Mission ATO-2026-002

## Objective

为 Mission Manifest 增加可选 assignments 字段，记录子任务的 Skill、读写模式与理由；实现 validator 校验、示例、文档与单元测试。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: feature
- Risk: low
- Autonomy: A1

## Language and time

- User language: zh-CN
- Git artifact language: zh-CN
- Code comments: match-file
- Protocol tokens: en
- Timezone: Asia/Shanghai
- Date format: ISO-8601

## Scope

### Allowed paths

- skills/agent-mission-team/references/mission.schema.json
- skills/agent-mission-team/scripts/validate_mission.py
- skills/agent-mission-team/assets/examples/minimal-mission.json
- skills/agent-mission-team/references/mission-reference.md
- skills/agent-mission-team/SKILL.md
- skills/agent-mission-team/assets/templates/ASSIGNMENT.md
- skills/agent-mission-team/scripts/test_validate_mission.py
- missions/ATO-2026-002/

### Forbidden paths and actions

- bin/
- package.json
- README.md
- scripts/check_package.py
- .github/
- docs/

### Non-goals

- 不实现调度器、worktree 自动化或终端 UI
- 不检查 Skill 文件是否真实存在
- 不改 bin/、package.json、README.md、check_package.py

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-01
- Review: REV-02
- Parent Developer: DEV-02
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- assignments 为可选字段，不带该字段的旧 Manifest 仍然通过
- 9 条校验规则生效，8 个负向用例全部返回 ERROR 且含字段路径
- minimal-mission.json 含 2 个任务示例并通过校验
- SKILL.md、mission-reference.md、ASSIGNMENT.md 三处描述一致
- unittest 与 check_package.py 全绿，改动不超出允许的 7 个文件

## Approval

Status: approved by human owner on 2026-12-02 (user instruction: "可以 实现吧"), against the 7-file plan reviewed in `docs/agent-team-os-plan.html`.

Approved configuration:

1. team: ORCH-01 + REV-02 + DEV-02; DISC-01 not spawned (scope fixed by DECISION-001); no Developer Sub-Agents;
2. locale: zh-CN / zh-CN / match-file / en / Asia/Shanghai / ISO-8601;
3. autonomy: A1; workspace: isolated worktree `.worktrees/ato-2026-002`, branch `mission/ATO-2026-002/skill-assignments`;
4. allowed: 7 files under `skills/agent-mission-team/` + `missions/ATO-2026-002/`;
5. forbidden: `bin/`, `package.json`, `README.md`, `scripts/check_package.py`, `.github/`, `docs/`, remote writes.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; worktree `mission/ATO-2026-002/skill-assignments` prepared |
| 2026-12-02 | REV-02 | Implementation Packet 001 ready |
| 2026-12-02 | DEV-02 | 7 files implemented; C1–C7 green |
| 2026-12-02 | REV-03 | APPROVE; found unhashable `mode` crash; delta fix re-approved |
| 2026-12-02 | ORCH-01 | Fast-forward merge `cc0738c..4c171af`; post-merge C1/C2/C4 green |

## Result

- Commit: `4c171af`（main，未 push）
- Files: 6 modified + 1 new test (`skills/agent-mission-team/scripts/test_validate_mission.py`)
- Mission status: `closed`
- Evidence: `evidence/EVIDENCE-001.md`
- Residual risk: `assignments` 是声明而非授权；不检查 Skill 存在性；测试文件随 npm 包发布。
