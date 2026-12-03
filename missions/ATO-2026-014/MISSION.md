# Mission ATO-2026-014

## Objective

修复 issue #2 的 6 个 P0 必修缺陷（枚举类型崩溃、mission_id 路径穿越、闸门文件不存在也通过、update --force 空操作、CodeBuddy 安装器自毁、schema 与验证器漂移），并让 55 个单测进 CI、npm pack 不再夹带未跟踪文件。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: bugfix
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

- skills/agent-mission-team/scripts/
- skills/agent-mission-team/references/mission.schema.json
- bin/dsh-agent-mission-team.mjs
- scripts/install_codebuddy.py
- scripts/check_package.py
- .github/workflows/validate.yml
- .npmignore
- package.json
- missions/ATO-2026-014/
- skills/agent-mission-team/references/mission-reference.md（DOC-SYNC O1，DECISION-004）
- DELIVERY-PROFILE.md（DOC-SYNC O2，DECISION-004）

### Forbidden paths and actions

- docs/
- research/
- .codebuddy-plugin/
- locale/
- icon.svg
- cordis.patch.yml

### Non-goals

- 不改 missions/ 的 gitignore 策略（可见性=Owner 决策，A3）
- 不做 nightly / Release / npm 占名（A3，后续 Mission）
- 不做 P2 文档 sweep 内容改写（A0，后续 Mission）

## Team

- Owner-Agent: ORCH-01
- Steward: FLOW-01
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: DEV-01-SUB-1 (DEV-01-A), DEV-01-SUB-2 (DEV-01-B)
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 1

## Acceptance

- 6 个 P0 的复现命令全部不再复现（含 issue #2 正文的原始命令：`init --out $tmp/m` → 删 `flow/` → exit 1）
- `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` 在 CI 中执行且全绿（104 个）
- `npm pack --dry-run` 的文件集是 `git ls-files` 的子集，且必需文件齐全
- 既有 14 个 `missions/*/mission.json` 在新验证器下仍全部通过

> 原始草案的第 3 条「`npm pack` 文件集 == `git archive HEAD`」已被 DECISION-001 D12 取代：`files` 是有意白名单，`tracked − packed` 恒为 16，等号永远不可能成立。

## Approval

Status: **approved by human-owner（2026-12-03）**.

- 团队配置与 locale：preflight 时由人类 Owner 批准。
- scope：由「Phase 2 脚本」变更为「issue #2 的 M0+M1」，由人类 Owner 指定。
- DOC-SYNC O1/O2 的 2 文件 scope 扩张、以及 commit + push 到 `main`：由人类 Owner 批准（见 `decisions/DECISION-004.md`）。

## Records

- Decisions: `DECISION-001`（D2/D3 等 7 项裁决）、`DECISION-002`（R1 返工）、`DECISION-003`（撤销 P1-E）、`DECISION-004`（O1/O2/O3 + 流程变更）
- Reviews: `PACKET-001`、`REVIEW-001`（REVISE）、`REVIEW-002`（APPROVE）、`VERIFY-PLAN-001/002/003`
- Flow: `DEDUP-CHECK-001`（Verdict: new）、`DOC-SYNC-001`（21 行矩阵）、`FLOW-REVIEW-001`
- Evidence: `evidence/EVIDENCE-001.md`（交付轮 R0 + 返工轮 R1–R4）
