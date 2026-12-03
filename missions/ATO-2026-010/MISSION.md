# Mission ATO-2026-010

## Objective

给 Mission Team 增加一个常驻角色 Flow Steward（流程管家，`FLOW-01`）：Intake 先做去重普查（已有 Mission、Decision、MR/PR 做过的不再做），执行中守 WIP、单一写者与关键路径，卡点给「继续 / 拆 / 砍 / 并」的具体选项，收尾做流程复盘并沉淀复用清单。目标是减少重复劳动与返工，让 Mission 更快收敛；角色本身不写代码、不批准设计、不合并。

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

- skills/agent-mission-team/SKILL.md
- skills/agent-mission-team/references/agent-prompts.md
- skills/agent-mission-team/references/operating-model.md
- skills/agent-mission-team/references/mission-reference.md
- skills/agent-mission-team/references/mission.schema.json
- skills/agent-mission-team/references/git-workflow.md
- skills/agent-mission-team/scripts/init_mission.py
- skills/agent-mission-team/scripts/validate_mission.py
- skills/agent-mission-team/scripts/test_validate_mission.py
- skills/agent-mission-team/assets/templates/
- skills/agent-mission-team/assets/examples/minimal-mission.json
- agents/
- scripts/check_package.py
- README.md
- README.en.md
- CONTRIBUTING.md
- CHANGELOG.md
- package.json
- .codebuddy-plugin/
- docs/playbook.html
- docs/faq.md
- docs/quickstart.md
- docs/index.html
- docs/releasing.md
- locale/
- missions/ATO-2026-010/

### Forbidden paths and actions

- bin/
- cordis.patch.yml
- paths.cjs
- icon.svg
- .github/
- research/
- docs/intro.html
- missions/ATO-2026-001/ 到 missions/ATO-2026-009/（历史记录不改）
- 不创建远程 Issue、MR/PR；不发布 npm；不 push 代码仓库以外的任何地方

### Non-goals

- 不加运行时调度器、不自动建 worktree、不自动合并
- 不让流程管家成为第 4 条工作线、审批人或签署人
- 不做跨仓库去重；只在本仓库的 Mission 工件、Decision 与 Git 历史内查重
- 不引入工时统计或虚假时间指标（没有精确时间源就不度量时间）
- 不给 A0/Fast Lane 增加第二道填表
- 不改 ATO-2026-001..009 的历史记录，不回填老 manifest 的 steward 字段

## Team

- Owner-Agent: ORCH-01
- Steward (resident): FLOW-01
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- SKILL.md、operating-model.md、agent-prompts.md、mission-reference.md 出现 Flow Steward 的定位、权限边界与汇报线，并与 hire / Sub-Agent 明确区分
- Team Manifest 支持 `team_manifest.steward`；manifest 支持 `flow`（dedup_check / work_index / wip）；schema 与 validator 一致，新增单测覆盖
- 守卫有效：声明了 steward 但未到 draft 之后仍没有 `flow.dedup_check` 的 Mission 校验失败
- init_mission.py 默认生成 steward/flow 与 `flow/DEDUP-CHECK-001.md`、`flow/FLOW-REVIEW-001.md`；check_package 通过
- CodeBuddy 新增 `agents/mission-steward.md`（第 5 个），README / README.en / quickstart / index 的「4 个 mission-*」改为 5
- playbook §17、README 硬约束、FAQ Q13、locale、CHANGELOG 与实现一致；playbook 锚点无死链
- 本 Mission 自证：DEDUP-CHECK-001（去重）、FLOW-REVIEW-001（流程复盘）、DOC-SYNC-001（文档矩阵）各一份
- check_package 与 npm pack 通过；forbidden 路径零改动

## Approval

Status: approved by human-owner（2026-12-03 会话内明确批准）。

- 批准内容：Team Manifest（含常驻 Flow Steward）、locale、A1 自治、允许/禁止路径、实施后直接提交 main。
- 未批准：push 到 origin、打 tag、重新发布 npm、更新本机 profile 安装；这些在实施完成后单独确认。
- 闸门：DECISION-001 与 VERIFY-PLAN-001 记录后才开始改文件。

## Integration status（2026-12-03）

- 提交：`e12e9af`（31 files，+678/−69），已提交到本地 `main`；**未 push、未打 tag、未发布 npm**。
- 校验：`check_package.py` exit 0；`test_validate_mission.py` 55 tests OK；`npm pack --dry-run` 58 files；playbook `#steward` 锚点成对；001–009 旧 manifest 9/9 通过。
- 闸门实测：声明 steward + 已批准却删掉 `flow` → exit 1；`wip.ready=0` → exit 1。
- 流程自证：`flow/DEDUP-CHECK-001.md`、`flow/FLOW-REVIEW-001.md`、`evidence/DOC-SYNC-001.md`（28 行，PM/DEV/REV 签署）。
- 后续（需人类 Owner 另行确认）：push main、`git tag v0.6.0`、GitHub Release、`npx ... update --profile desktop`；`docs/intro.html` 的「4 个 mission-*」表述与 001/007 的 status 回填不在本 Mission 内。
