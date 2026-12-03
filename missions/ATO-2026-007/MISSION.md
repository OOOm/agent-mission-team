# Mission ATO-2026-007

## Objective

在 Integrate 阶段、合并到 main 之前加入 DOC-SYNC 闸门：产品经理（Discovery 工作线）与开发者（Parent Developer）基于代码 diff 共同产出文档影响矩阵、更新所有相关文档并留证据，Review 独立反查漏项，Owner-Agent 未记录 DOC-SYNC 不放行合并。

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
- skills/agent-mission-team/references/doc-sync.md
- skills/agent-mission-team/references/agent-prompts.md
- skills/agent-mission-team/references/git-workflow.md
- skills/agent-mission-team/references/operating-model.md
- skills/agent-mission-team/references/mission-reference.md
- skills/agent-mission-team/assets/templates/DOC_SYNC.md
- skills/agent-mission-team/assets/templates/VERIFY_PLAN.md
- skills/agent-mission-team/assets/templates/EVIDENCE.md
- skills/agent-mission-team/assets/templates/TEAM_CHARTER.md
- agents/
- docs/playbook.html
- docs/faq.md
- README.md
- README.en.md
- CONTRIBUTING.md
- CHANGELOG.md
- missions/ATO-2026-007/

### Forbidden paths and actions

- bin/
- package.json
- cordis.patch.yml
- paths.cjs
- .codebuddy-plugin/
- .github/
- locale/
- icon.svg
- scripts/check_package.py
- skills/agent-mission-team/scripts/
- skills/agent-mission-team/references/mission.schema.json
- missions/ATO-2026-001/
- missions/ATO-2026-002/
- missions/ATO-2026-003/
- missions/ATO-2026-004/
- missions/ATO-2026-005/
- missions/ATO-2026-006/

### Non-goals

- 不新增运行时、脚本或 CI 检查；闸门靠协议与 Review 复核
- 不改 manifest schema、validator、测试（ATO-2026-005 刚改过）
- 不新增 Team Manifest 角色字段；产品经理由 Discovery 工作线承担
- 不为文档同步设置固定时长或虚假效率指标
- 不改版本号、不创建远程 Issue

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- DOC-SYNC 在 SKILL.md workflow/边界、operating-model、git-workflow、agent-prompts、agents/*.md、playbook 第 15 节、README(.en)、CONTRIBUTING、CHANGELOG 中一致出现
- 新增 references/doc-sync.md 与 assets/templates/DOC_SYNC.md，矩阵覆盖 README/README.en/docs/locale/CHANGELOG/CONTRIBUTING/SECURITY/playbook/SKILL/references/templates/agents/examples/打包与版本
- 本 Mission 自己用 DOC-SYNC 记录一次（dogfood），矩阵中每行有更新链接或「不改理由」
- check_package.py 通过、npm pack 正常、playbook 锚点无死链、README 中英一致
- 与 0be8ce4（hiring 协议）兼容：新增内容不覆盖 hiring 段落，SKILL/workflow 顺序自洽

## Approval

Status: approved by human-owner（2026-12-02，会话内明确批准）。

- 批准内容：Team Manifest、locale、A1 自治、允许/禁止路径、纯协议闸门（不加脚本、不加 schema 字段）、直接 push main。
- 落库方式：沿用 ATO-2026-004 的批准，直接提交并 push 到 main；Review 在 push 前完成 diff 复核。
- 闸门 2：Implementation Packet 与 VERIFY-PLAN 记录后才开始写作。
- 本 Mission 必须用新流程给自己做一次 DOC-SYNC（dogfood），作为首个案例。

## Integration status（2026-12-02）

- 分支：`mission/ATO-2026-007/doc-sync`，提交 `3af715e`（19 files，+237/−21），已 push 到 origin 同名分支备份。
- main：**未推送、未合并**。本地 main 仍为 `0be8ce4`（含 ATO-2026-005 hiring，未 push）；origin/main 为 `ffd0e48`。
- 原因见 `decisions/DECISION-002.md`：先公开 005 会暴露未同步用户文档的 hiring 能力；人类 Owner 选择「先不推 main，只推分支备份」。
- 复核：REVIEW-001 Result=APPROVE；DOC-SYNC-001 13 行，PM/DEV/REV 均已签署。
- 后续：ATO-2026-005 的文档补齐（建议 ATO-2026-008）完成后，把本分支 rebase 到新 main，再走一次 DOC-SYNC 概要并合并。

### Update 2026-12-02 15:18（DECISION-003）

人类 Owner 指示「都推送」：`main` 已从 `ffd0e48` 快进到 `3af715e`，同时公开 `0be8ce4`（ATO-2026-005 hiring）与本 Mission 的 DOC-SYNC。CI `validate` success（run 46831567219）；Pages 重建 success，线上 `playbook.html` 已含 §15。此前「main 未推送」的记录保留为决策历史；005 的用户文档缺口转为 ATO-2026-008 跟进。
