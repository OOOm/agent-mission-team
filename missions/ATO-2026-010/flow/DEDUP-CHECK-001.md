# DEDUP-CHECK DEDUP-CHECK-001

```text
[ROLE=STEWARD][AGENT=FLOW-01][TYPE=DEDUP-CHECK]
Mission: ATO-2026-010
Requirement (one line): 增加常驻流程管理角色，防止重复工作、缩短 Mission 周期
Verdict: new
Checked at: 2026-12-03
```

## 已查过的地方

| 来源 | 命令 / 范围 | 结果 |
|---|---|---|
| 历史 Mission | `ls missions/`（001–009） | 9 个 Mission 全部 `closed`，无在建 Mission；001–009 均未定义流程/去重角色 |
| 仓库全文 | `grep -rni "steward|流程管家|去重|duplicate work|重复工作"`（排除 `missions/`、`node_modules`） | 仅 `research/agent-team-os-plan.html:181` 的「清单去重」，指 `assignments` 内 Skill `path` 去重，与本角色的「工作去重」同名不同义 |
| Git 历史 | `git log --oneline -30` | 最近 30 个提交是 0.4.0–0.5.1 的 DOC-SYNC、hiring、Git 编排规范，无 flow/steward 相关工作 |
| 既有决策 | `missions/ATO-2026-007/decisions/DECISION-001.md` | 该 Mission 的备选 3「新增产品经理 agent」被否，理由含「`check_package.py` 的 agent 名是关闭集合（4 个）」；本 Mission 需要显式改这个集合，已记入 DECISION-001 的 Alternatives |
| 协议约束 | `grep -n "WIP" README.md docs/*.html skills/agent-mission-team/references/*.md` | WIP 上限（Ready ≤3、Delivery ≤2）只作为建议写在文档里，无角色负责守；这正是本角色要接手的空白 |
| 模板与字段 | `ls skills/agent-mission-team/assets/templates/`、`grep -n "steward|flow" references/mission.schema.json` | 无 steward 字段、无 flow 块、无去重/复盘模板 |

## 复用清单（本 Mission 直接引用，不重写）

| 制品 | 位置 | 用途 |
|---|---|---|
| 角色提示词格式 | `references/agent-prompts.md` | Steward 提示词沿用同一骨架（定位 → 允许 → 禁止 → 输出） |
| manifest 可选字段模式 | `references/mission-reference.md` §Assignments / §Hiring | `steward`/`flow` 沿用「可选、缺省保持旧 manifest 有效」的模式 |
| 模板写法 | `assets/templates/DOC_SYNC.md` | 矩阵/签署格式沿用 |
| 校验器结构 | `scripts/validate_mission.py`（`check_hiring*`） | 新校验函数沿用「容错 + 汇总错误」的写法 |
| 文档矩阵 | `missions/ATO-2026-007/evidence/DOC-SYNC-001.md` | 本 Mission 直接按同一 8 列矩阵填报，不新造格式 |

## 重叠风险与处理

| 风险 | 关系 | 处理 |
|---|---|---|
| 已经有 Doc-SYNC 保证「文档不漏」，会被误当成「文档流程已经有人管」 | 不同问题：DOC-SYNC 管**文档是否跟着 diff 改**；Steward 管**要不要做这件事、是否已有制品** | 在 README / playbook 明确两句话的分工，Steward 不填 DOC-SYNC 行、不当签署人 |
| 007 拒绝过「新增 agent 文件」 | 情形不同：007 拒绝的是「产品经理 = 第 5 个 agent」，理由是它本可由 Discovery 承担；Steward 没有既有工作线能承担去重与 WIP 守卫 | DECISION-001 记录「推翻该备选」的理由，并同步更新 `check_package.py` 的关闭集合为 5 |
| 「去重」可能被做成第二道审批，反而变慢 | 反向风险 | 硬性写入：A0/Fast Lane 去重结论只占一行；结论为 `merge`/`drop` 时由 Owner 决策，Steward 只给选项 |
| 与 `research/` 里的 Agent Team OS 计划重名概念 | 不同层：那是外部框架借鉴评估，不落协议 | 不复用其术语，避免读者混淆 |

## 结论

`Verdict: new`。没有可直接复用或合并的在建工作；需要一次新 Mission。复用清单中的制品只读引用，不复制内容。

```text
Recorded (STEWARD): FLOW-01 — 2026-12-03
Owner-Agent: ORCH-01 — accepted, Mission may enter Shape
```
