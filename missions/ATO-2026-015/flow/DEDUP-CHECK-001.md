# DEDUP-CHECK DEDUP-CHECK-001

```text
[ROLE=STEWARD][AGENT=FLOW-01][TYPE=DEDUP-CHECK]
Mission: ATO-2026-015
Requirement (one line): 让文档追平 0.6.0 之后的代码：修 ATO-2026-014 造成的 15 处失真 + issue #2 的 12 条 P2
Verdict: new
Checked at: 2026-12-03T15:41:00+08:00
```

## Searched

| Source | Command / scope | Result |
|---|---|---|
| Past Missions | `cat missions/WORK-INDEX.md`；逐个读 `missions/ATO-2026-0*/mission.json` 的 `status` 与 `scope` | 014 已 closed（本次的成因）；008 补过 hiring 文档、009 补过 git-workflow 与模板，但都不覆盖 issue #2 的 P2 12 条；001/007 状态仍过期 |
| Repository text | `grep -rn "validator 只校验\|不读内容\|4 个 mission-\|未打 tag\|files.*含 .docs/." README* CHANGELOG.md CONTRIBUTING.md docs/ skills/agent-mission-team/SKILL.md skills/agent-mission-team/references/ 2>/dev/null \| wc -l` | 命中非零（逐条见 Mission 的 DOC-SYNC 与 ATO-2026-014/flow/DOC-SYNC-001.md 的 D3–D21） |
| Repository text | `git show --stat 38482da` | 014 改了 11 文件 +1476/−110；文档侧只修了 `mission-reference.md` 2 行与 `DELIVERY-PROFILE.md` 3 行 |
| Git history and decisions | `git log --oneline -5`；`ls missions/*/decisions/` | 014 的 DECISION-004 明确把其余 15 处失真登记为「留后续 A0 文档 Mission」，本次即该 Mission |
| Templates and schema | `cat assets/templates/DOC_SYNC.md`；`grep -n "anchor\|tarball" scripts/check_package.py` | `check_package.py` 对 `README.md` 的 tarball 名、`docs/playbook.html` 的锚点、5 个 `agents/*.md` 有硬断言，改文档必须不打破 |

## Reuse instead of re-derive

| Artifact | Location | Use |
|---|---|---|
| 21 行失真矩阵 | `missions/ATO-2026-014/flow/DOC-SYNC-001.md` | 直接当待办清单的起点，不重新扫 diff |
| issue #2 的 P2 12 条 | `gh issue view 2` | 逐条标注 已修 / 不修+理由 |
| 014 的 DOC-SYNC 签署流程 | `missions/ATO-2026-014/flow/DOC-SYNC-001.md` | 复用 PM+DEV 判读 + REV 反查的三方结构 |

## Overlap risks

| Risk | Relation | Handling |
|---|---|---|
| 与 014 的 scope 重叠 | different meaning | 014 已 closed；本次只改文档，不改任何运行时逻辑 |
| 与 008 的 hiring 文档重叠 | overlaps | 008 已完成，不重写；本次只补 014 引入的漂移 |
| 文档锚点改动打破 `check_package.py` | different meaning | 每条改动前先确认不破坏 README tarball 名 / playbook 锚点 / 5 agent 断言 |

## Result

```text
Recorded (STEWARD): FLOW-01 — 2026-12-03T15:41:00+08:00
Owner-Agent: accepted — A0，无需扩 scope
```
