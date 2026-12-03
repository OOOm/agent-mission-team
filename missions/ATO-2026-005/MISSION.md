# Mission ATO-2026-005

## Objective

定义并实现 Owner-Agent 按需雇佣临时专家（UI/架构/DBA）的协议：岗位简报、预授权额度、权限边界、审计与解散；先出 PM Brief 供 Owner 审核。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: feature
- Risk: medium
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
- skills/agent-mission-team/scripts/test_validate_mission.py
- skills/agent-mission-team/references/mission-reference.md
- skills/agent-mission-team/references/operating-model.md
- skills/agent-mission-team/SKILL.md
- skills/agent-mission-team/assets/templates/HIRE.md
- skills/agent-mission-team/assets/roles/
- skills/agent-mission-team/assets/examples/minimal-mission.json
- missions/ATO-2026-005/

### Forbidden paths and actions

- bin/
- package.json
- README.md
- scripts/check_package.py
- .github/
- docs/
- locale/
- agents/

### Non-goals

- 不实现自动识别需求并无限拉人
- 不允许嵌套雇佣或递归 Sub-Agent
- 不给 DBA 生产写权限或凭据
- 不实现 token 计费或运行时调度器

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-02
- Review: REV-05
- Parent Developer: DEV-04
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- PM Brief 经 Owner 审核通过
- hiring_policy 与 hires 可选字段通过 schema 与 validator 校验
- UI/架构/DBA 三个岗位模板与 HIRE 模板落地
- 现有 9 个 assignment 测试仍通过，新增 hiring 测试全绿

## Approval

Status: approved by human owner on 2026-12-02 (user instruction: "开始流程吧；我审核一下产品经理的产出即可").

- Scope: protocol-level specialist hiring only; no runtime, no nested hiring, no production DBA access.
- Team: ORCH-01 + DISC-02 + REV-05 + DEV-04; no Developer Sub-Agents; recursion depth 0.
- Gate 1: PM Brief by DISC-02 must be reviewed by the Human Owner before Review/implementation.
- Gate 2: Implementation Packet + VERIFY-PLAN recorded before DEV-04 starts.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; worktree not needed yet |
| 2026-12-02 | DISC-02 | PRODUCT-BRIEF-001 delivered |
| 2026-12-02 | Human Owner | Approved recommendations D1–D5 |
| 2026-12-02 | ORCH-01 | Worktree `mission/ATO-2026-005/specialist-hiring` prepared |
| 2026-12-02 | REV-05 | Implementation Packet 001 delivered |
| 2026-12-02 | ORCH-01 | VERIFY-PLAN approved (P1–P5 + A2) |
| 2026-12-02 | DEV-04 | Implementing 10 files in worktree |

## Note

`missions/ATO-2026-004` belongs to a concurrent docs-productization Mission in another session; it is out of scope here. Do not reuse its ID or files.
