# Mission ATO-2026-015

## Objective

修掉文档中与代码不符的陈述：ATO-2026-014 造成的 15 处失真，加 issue #2 的 12 条 P2 文档/协议矛盾；不改任何运行时行为。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: refactor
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
- CHANGELOG.md
- CONTRIBUTING.md
- DELIVERY-PROFILE.md
- docs/
- agents/
- skills/agent-mission-team/SKILL.md
- skills/agent-mission-team/references/
- .github/
- scripts/install_codebuddy.py
- missions/ATO-2026-015/

### Forbidden paths and actions

- skills/agent-mission-team/scripts/
- bin/
- package.json
- scripts/check_package.py
- cordis.patch.yml
- locale/
- icon.svg

### Non-goals

- 不改任何运行时行为：validator、check_package、CLI、安装器的逻辑零改动
- 不处理 issue #2 的 P1-9/P1-10..13（可见性、nightly、Release、供应链）
- 不改 version、不发版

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

- ATO-2026-014 的 15 处失真全部修正，或明确记录为「有意保留 + 理由」
- issue #2 的 12 条 P2 逐条标注 已修 / 不修+理由
- npm test 全绿（check_package 的 docs 锚点、README tarball 名、5 个 agent 断言不被打破）
- 全仓 grep 不再出现与本 issue 相关的反事实陈述

## Approval

Status: pending user confirmation.

Implementation and Agent spawning must not start until the user confirms:

1. the complete team configuration;
2. language preferences and timezone;
3. autonomy and approval boundaries;
4. allowed and forbidden scope.
