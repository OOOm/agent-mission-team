# Mission ATO-2026-009

## Objective

落实 Issue #1：对象映射、状态机、label/milestone 规范、Issue/Decision/Hire 模板、PR 审计清单与 Decision Brief；不改产品代码。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: feature
- Risk: low
- Autonomy: A0

## Language and time

- User language: zh-CN
- Git artifact language: zh-CN
- Code comments: match-file
- Protocol tokens: en
- Timezone: Asia/Shanghai
- Date format: ISO-8601

## Scope

### Allowed paths

- skills/agent-mission-team/references/git-workflow.md
- .github/ISSUE_TEMPLATE/mission.yml
- .github/ISSUE_TEMPLATE/task.yml
- .github/ISSUE_TEMPLATE/decision.yml
- .github/ISSUE_TEMPLATE/hire.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .github/labels.yml
- missions/ATO-2026-009/

### Forbidden paths and actions

- skills/agent-mission-team/scripts/
- skills/agent-mission-team/references/mission.schema.json
- bin/
- package.json
- README.md
- docs/

### Non-goals

- 不实现 API 自动化、digest 或 audit 脚本（Phase 2）
- 不创建 Project/Milestone（Phase 0 只定规范）
- 不改产品代码或 schema/validator

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-03
- Review: REV-07
- Parent Developer: DEV-05
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- git-workflow.md 覆盖对象映射、状态机、DoR/DoD、label、milestone、Decision Brief、事件与审计
- mission/task/decision/hire 四个 Issue 模板落地且 YAML 合法
- labels.yml 定义 5 轴标签；PR 模板包含审计清单
- check_package.py 通过，改动不超出允许路径
- Issue #1 收到 Mission 评论并在合并后更新证据/关闭

## Approval

Status: approved by human owner on 2026-12-02 (user instruction: "开始" on Issue #1).

- Source requirement: https://github.com/OOOm/agent-mission-team/issues/1
- Discovery: Issue #1 itself defines users/value/MVP/non-goals; DISC-03 not spawned separately.
- Team: ORCH-01 + REV-07 + DEV-05; no Developer Sub-Agents; recursion depth 0.
- Gate: Implementation Packet + VERIFY-PLAN recorded before DEV-05 starts.
- Audit: final MISSION-EVIDENCE comment posted to Issue #1 before closing.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; worktree prepared |
| 2026-12-02 | REV-07 | Implementation Packet 001 delivered |
| 2026-12-02 | ORCH-01 | VERIFY-PLAN approved (C-1–C-4) |
| 2026-12-02 | DEV-05 | Implementing 7 files in worktree |

## Note

`missions/ATO-2026-007` belongs to a concurrent DOC-SYNC Mission in another session; it is out of scope here. Use only 009 artifacts.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; worktree prepared |
| 2026-12-02 | REV-07 | Implementation Packet 001 delivered |
| 2026-12-02 | ORCH-01 | VERIFY-PLAN approved (C-1–C-4) |
| 2026-12-02 | DEV-05 | 7 files implemented; C1–C5 green |
| 2026-12-02 | REV-08 | APPROVE (no P0) |
| 2026-12-02 | ORCH-01 | Merged 396efcb; pushed main; Issue #1 closed |

## Result

- Commit: `396efcb`（main，已 push）
- Files: 2 modified + 5 new（git-workflow.md、4 个 Issue Forms、PR 模板、labels.yml）
- Issue #1: MISSION-EVIDENCE 评论 + closed/completed
- Known gap: docs/playbook.html 未同步 MISSION-EVIDENCE（R-01）
