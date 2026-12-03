# Decision DECISION-004

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2
Decision: ACCEPT
Decision-ID: ATO-2026-014-DECISION-004
Proposed approach: 落实 DOC-SYNC O1/O2（扩 2 文件、改 5 行）、处置 O3（留后续）、采纳 FLOW-REVIEW 的流程变更
Why: 见下
Alternatives: 见下
Tradeoffs / risks: 见下
Affected paths: skills/agent-mission-team/references/mission-reference.md、DELIVERY-PROFILE.md
Tests: check_package.py + 104 单测 + 14/14 Mission
Target release: 不发布（version 保持 0.6.0）
Owner actions: 人类 Owner 已批准 scope 扩张与 commit+push
```

## O1/O2 已获人类 Owner 批准

- **O1**：`references/mission-reference.md:129`、`:273` 两行事实修正。理由：该文件随 npm 包发布、是 Agent 直接照抄的字段契约。
- **O2**：`DELIVERY-PROFILE.md:5`、`:13`、`:17` 三行。理由：`CONTRIBUTING.md:7` 要求「改 CI required checks 时同一改动更新 profile」，本批加了 CI 步骤却未更新，属**违反仓库自己的贡献规则**，不是措辞问题。
- 两文件已加入 `scope.allowed_paths`，任务登记为 `TASK-009`（owner: DISC-01）。
- 实际改动 **5 insertions / 5 deletions**，与批准的 5 行一致；`check_package.py` 无相关断言被触发。
- `DELIVERY-PROFILE.md` 的「本地约 3 秒」按 DISC-01 实测（`check_package.py` 3.55s + `unittest` 1.00s）改为「约 4–5 秒」——遵守该文件「每个事实都有证据」的规则，不采用 Owner-Agent 的拍脑袋数值。

## O3：其余 15 处失真 — 留后续

`docs/`、`README*`、`CHANGELOG.md`、`CONTRIBUTING.md`、`references/*.md` 中剩余 15 处（D5–D9、D13–D16、D18–D21）。理由：全部在 allowed_paths 之外；扩到 15 处等于把 bugfix 变成文档 sweep，逐行复核会失效。

**后果必须记录**：随包发布的 `CHANGELOG.md` 与 `docs/` 会与代码矛盾一个版本。缓解：合并后在 issue #2 留一条评论，列出剩余 15 项，作为后续 A0 文档 Mission 的输入。

## 采纳 FLOW-REVIEW 的流程变更

```text
Change: 任何写进 DECISION 的「硬性要求 / 验收命令」，签署前必须由 Owner-Agent 在 /tmp 实跑一次；
        跑不通或不可满足时，改写成「约束 + 替代验收」，不得原样下发。
Effective from: ATO-2026-014 之后的第一个 Mission 的 DECISION-001。
```

依据：本次 4 轮返工中，8/9 项缺陷来自 Packet 与 Decision 的书面产物，只有 1 项（P1-C 解码异常）是 Delivery 的独立根因。其中 R3/R4 两轮完全可由「签署前跑一次」避免——DECISION-003 的「`init --out $tmp/m` 后立即校验 exit 0」只要实跑一次就会看到 exit 1。

## 被拒方案

- **修订 acceptance #1 去迁就 P1-E**：用户重跑 issue #2 的复现命令时不会读我们的 acceptance。改自己的验收去迁就一个放宽，等于自证没修好。
- **把 O3 的 15 处一起改**：见上。

## 已知漂移（合并后仍需跟踪）

| # | 位置 | 状态 |
|---|---|---|
| D5 | `docs/playbook.html:663`「validator 只校验路径形态，不读内容」 | 已假，留后续 |
| D6/D7 | `CHANGELOG.md:10`、`:26` | 已假，留后续 |
| D8 | `docs/releasing.md:22` | 已假，留后续 |
| D9 | `CONTRIBUTING.md:47` | 已假，留后续 |
| D13/D14 | `README.md:118`、`README.en.md:120`、`docs/releasing.md:94` | 不完整，留后续 |
| D15/D16/D17 | `CONTRIBUTING.md:15`、`SKILL.md:99`、`docs/faq.md:58` | 不完整，留后续 |
| D18/D19/D20/D21 | `references/delivery-loop.md:70`、各本地检查命令清单、`mission-reference.md:178`、git 依赖未注明 | 留后续 |

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T15:48+08:00
Human approval: 已批准「扩 2 个文件、本批改 5 行」与「commit + push 到 main」
May merge: yes（DOC-SYNC-001 已记录，O1/O2 已落地，O3 已登记为后续）
```
