# Mission ATO-2026-008

## Objective

0.5.0 已发布临时专家协议（hiring_policy/hires、HIRE 模板、UI/架构/DBA 角色），但 README、playbook、FAQ、locale 对用户完全不可见。按 DOC-SYNC 补齐用户文档：能力是什么、和 Sub-Agent 的区别、权限与时间盒边界、怎么用、什么时候别用；保留矩阵与三方签署。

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

- README.md
- README.en.md
- docs/playbook.html
- docs/faq.md
- locale/en.json
- locale/zh.json
- CHANGELOG.md
- missions/ATO-2026-008/

### Forbidden paths and actions

- skills/
- agents/
- bin/
- scripts/
- package.json
- .codebuddy-plugin/
- .github/
- docs/index.html
- docs/quickstart.md
- icons/

### Non-goals

- 不改 hiring 协议、schema、validator、SKILL 或 agents
- 不改版本号、不重新发版
- 不新增页面；playbook 只加一节，FAQ 只加一问
- 不写未验证的能力（不承诺运行时调度、自动并行、生产凭据）
- 不改 docs/index.html 与 docs/quickstart.md（本轮 residual）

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

- README/README.en 出现「临时专家」小节，说明能力、与 Sub-Agent 区别、权限边界
- playbook 新增 §16 + TOC 锚点，check_playbook 通过，无死链
- FAQ 新增一问；locale 两条 description 提及 hiring；CHANGELOG 的「尚未补齐」改为指向文档
- 所有事实能指回 references/mission-reference.md、mission.schema.json、HIRE.md、assets/roles/*
- DOC-SYNC-001 矩阵齐全并经 PM/DEV/REV 签署；check_package 与 npm pack 通过

## Approval

Status: approved by human-owner（2026-12-02，会话内批准「按完整范围补」）。

- 范围：README/README.en、playbook §16、FAQ Q12、locale、CHANGELOG；A0；直接 push main。
- 背景：0.5.0（5c3a4be）已发布 hiring，但用户文档为零（DOC-SYNC 漏项，发生在闸门之前）。
- 闸门 2：Packet + VERIFY-PLAN 记录后再写。
- 本 Mission 产出 DOC-SYNC-001，作为该流程第二次实战。

## Integration status（2026-12-02）

- 提交 `9c420fe`（7 files，+80/−5），fast-forward 合入 main 并 push；origin/main = `9c420fe`。
- CI `validate` success（run 46835962392）；Pages 重建 success；线上 playbook 已含 `id="hiring"` 与 §16，FAQ 已含 Q12。
- DOC-SYNC-001：7 changed + 2 unchanged（`docs/index.html`、`docs/quickstart.md`），PM/DEV/REV 三方签署；REVIEW-001 APPROVE。
- 未处理：主 checkout 有一份未跟踪的 `docs/intro.html`（非本 Mission 产物，未提交）；§14 `developer_subagents` 示例与 schema 的既有不一致按裁定不修。
