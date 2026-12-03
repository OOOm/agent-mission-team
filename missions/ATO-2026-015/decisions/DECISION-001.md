# Decision DECISION-001

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-015
Issue: OOOm/agent-mission-team#2（P2 部分 + ATO-2026-014 的文档副作用）
Decision: ACCEPT
Decision-ID: ATO-2026-015-DECISION-001
Proposed approach: 按 PACKET-001 的 A1–A16 + B1–B23 改 17 个文档文件；运行时逻辑零改动
Why: 见下
Alternatives: 见下
Tradeoffs / risks: 见下
Affected paths: 见 mission.json 的 scope.allowed_paths
Tests: check_package.py + 104 单测（硬断言未被打破）
Target release: 不发布（[Unreleased] 段已完成记录）
Owner actions: commit + push 需人类 Owner 批准
```

## 范围与依据

A0，纯文档。起因是 ATO-2026-014 合并后，代码行为变了而文档没跟上；叠加 issue #2 的 12 条 P2。

## 改动清单（17 文件）

| 组 | 文件 | 条数 |
|---|---|---|
| A（DEV-01） | `docs/playbook.html`、`skills/agent-mission-team/SKILL.md`、`references/{operating-model,doc-sync,delivery-loop,mission-reference,git-workflow}.md` | A1–A16 |
| B（DEV-01-A） | `README.md`、`README.en.md`、`CHANGELOG.md`、`CONTRIBUTING.md`、`DELIVERY-PROFILE.md`、`docs/{faq.md,index.html,releasing.md}`、`.github/ISSUE_TEMPLATE/mission.yml`、`scripts/install_codebuddy.py` | B1–B23 |

`scripts/install_codebuddy.py` 只改 `MEMORY_BLOCK` 里一行 agent 名（4→5），已核对 diff 为 1 行。

## issue #2 的 12 条 P2：处置

| # | P2 内容 | 处置 |
|---|---|---|
| 1 | 「4 个 mission-*」与 5 个 agent 冲突 | **已修**：`docs/index.html:143`、`playbook.html:306`、`doc-sync.md:116`、`install_codebuddy.py:22` |
| 2 | playbook 的 `team_manifest` 示例字段名错，照抄必失败 | **已修**：换成 12 个真实字段，并加一句「`allowed_paths`/`forbidden_paths`/`non_goals` 属于 `scope`」 |
| 3 | 「验证器会拒绝未批准的 manifest」不准确 | **已修**：实测 `draft`+`pending` 通过并只打 NOTE，`approved`+`pending` 才报 `non-draft Mission requires approved Team Manifest`。改 `README.md:9`、`docs/index.html:89`、`docs/faq.md:17` |
| 4 | DEDUP 闸门在 5 份文档有 5 个位置 | **已修**：统一到「离开 draft」；`operating-model.md:87` 由 `blocks Authorize` 改为 `blocks leaving draft`，`git-workflow.md:90` 改为指向唯一定义，`playbook.html:634/661/666` 同步 |
| 5 | 只读 Steward 被要求「创建/填写 DELIVERY-PROFILE.md」，但其 agent 声明禁用 Write/Edit | **不修，理由**：`SKILL.md` 与 `agents/mission-steward.md` 的表述是「Steward 不该写文件」，而 `DELIVERY-PROFILE.md:5` 的「Recorded by: ORCH-01」已表明实际由 Owner-Agent 记录。要彻底消除歧义需改 `SKILL.md` 的职责句，但那是协议措辞变更，会牵动 5 处引用 —— 属**协议变更**，不在 A0 文档 sweep 范围，留后续 |
| 6 | 中文「四个角色」vs 英文「five roles」 | **已修**：`README.md:56`、`docs/faq.md:21` 补 Steward 成五个；与 `README.en.md:58` 对齐 |
| 7 | 「收尾前必须有 FLOW-REVIEW」无法记录（`flow` 只允许三个键） | **已修文本**：`playbook.html:634` 明写它是「协议义务，由 Review 反查，不由 validator 机检」。**不新增字段**（issue 评论 D4 建议 B） |
| 8 | `work_index` 指向被 gitignore 且 init 从不创建的路径 | **不修，理由**：需要改 `init_mission.py`（生成索引）或移动索引位置（issue D5=A）——是代码/协议变更，不在 A0 范围。留后续 |
| 9 | Issue 表单默认值错（递归 0、WIP 2、缺 Steward） | **已修**：`.github/ISSUE_TEMPLATE/mission.yml` 递归改 1、WIP 改 3/2/2、补 Steward |
| 10 | playbook §06 事件词表缺 `DEDUP-CHECK`/`FLOW-REVIEW`/`MISSION-EVIDENCE` | **已修**：词表与 `git-workflow.md:69` 的 18 个词逐词对齐 |
| 11 | nightly 版本示例 `0.6.0-nightly.*` 与「patch 号 +1」规则自相矛盾 | **已修**：改为 `0.6.1-nightly.*` 并注明当前 stable 是 0.6.0 |
| 12 | 站点日期仍写 2026-12-02；`doc-sync.md` 的「已知缺口」说 008 未立项 | **已修**：`docs/index.html:168`、`playbook.html:725` 改 12-03；`doc-sync.md:122` 改为 `Known gap (closed)` |

**合计：10 条已修，2 条明确不修并给出理由（#5 属协议变更、#8 属代码变更）。**

## 被拒方案

- **改 `CHANGELOG.md:10`/`:26` 的 0.6.0 历史条目**：历史记录应保留。改为在 `## [Unreleased]` 里用 `### Fixed`/`### Changed` 记录本次修复，并显式写明「以上修复取代 0.6.0 的 `### Known` 条目」。
- **为 #7 加 `flow.flow_review` 字段**：会动 schema 与 validator，超出 A0。
- **顺手把 `docs/intro.html` 也改一遍**：它是未跟踪草稿，改了也不会进 git、不进包、不被 Pages 服务。留着。

## 风险

- `check_package.py` 对文档有硬断言（README tarball 名、playbook 锚点、5 个 agent、MEMORY_BLOCK 标记）。已实跑：`exit 0`、104 单测 OK、锚点 0 断裂。
- 文档改得多，可能出现「改对了但这句在别处还有副本」。已用 grep 复核：`validator 只校验路径`/`不读内容` 仅剩 `CHANGELOG.md:28`（0.6.0 历史条目，有意保留）；`全量入包`/`整套文档随包` 全仓 0 命中；`未打 tag` 0 命中；`会拒绝未批准的 manifest` 仅剩 `docs/intro.html:989`（未跟踪草稿）。

## 已知残留

- `CHANGELOG.md:28` 与 `:10`（0.6.0 历史 Known）：保留，由 `[Unreleased]` 声明取代。
- `docs/intro.html`（未跟踪草稿）：仍有 3 处旧陈述，不入 git。

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T16:30+08:00
Human approval: A0，沿用 014 批准的团队与 locale；commit + push 待人类 Owner 批准
May implementation start: yes（已完成）
```
