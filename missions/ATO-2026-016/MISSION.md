# Mission ATO-2026-016

## Objective

把 missions/ 从 .gitignore 去掉并提交，让 Mission/Decision/Evidence 可被外部核对；入库前脱敏全部本机绝对路径。不改运行时行为。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: refactor
- Risk: medium
- Autonomy: A3

## Language and time

- User language: zh-CN
- Git artifact language: zh-CN
- Code comments: match-file
- Protocol tokens: en
- Timezone: Asia/Shanghai
- Date format: ISO-8601

## Scope

### Allowed paths

- missions/
- .gitignore
- DELIVERY-PROFILE.md

### Forbidden paths and actions

- skills/agent-mission-team/scripts/
- bin/
- package.json
- scripts/check_package.py
- docs/
- README.md
- CHANGELOG.md
- cordis.patch.yml
- locale/
- icon.svg

### Non-goals

- 不改任何运行时行为与文档语义
- 不改 init_mission.py 去自动创建 WORK-INDEX（issue P2 #8）

## Team

- Owner-Agent: ORCH-01
- Steward: FLOW-01
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- missions/ 下不再出现本机绝对路径或本机用户名
- git ls-files missions 非空；干净 clone 可读到 WORK-INDEX.md 与全部 Mission 记录
- check_package.py 与 104 单测在 missions/ 入库后仍全绿（check_missions 现在会在 CI 真跑）
- packed tarball 仍不含 missions/

## Approval

Status: pending user confirmation.

Implementation and Agent spawning must not start until the user confirms:

1. the complete team configuration;
2. language preferences and timezone;
3. autonomy and approval boundaries;
4. allowed and forbidden scope.
