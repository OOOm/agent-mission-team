# DEDUP-CHECK DEDUP-CHECK-001

```text
[ROLE=STEWARD][AGENT=FLOW-01][TYPE=DEDUP-CHECK]
Mission: ATO-2026-016
Requirement (one line): 把 missions/ 纳入版本控制，让 Mission/Decision/Evidence 可被外部核对；入库前脱敏本机路径
Verdict: extend
Checked at: 2026-12-03T16:24:00+08:00
```

Verdict 依据：issue #2 的 **P1-9** 已经提出「项目自己的 Mission 证据没进 Git」，其评论里 **D1 = A（入库公开）** 是建议方案。本 Mission 是执行该决定，不是新需求 —— 故为 `extend` 而非 `new`。

## Searched

| Source | Command / scope | Result |
|---|---|---|
| Past Missions | `cat missions/WORK-INDEX.md`；`grep -rn 'gitignore\|missions/ 入库' missions/` | issue #2 P1-9 / FIX-21 提议过；014、015 的 non_goals 都显式把它列为 A3、留后续。无既有 Mission 执行 |
| Repository text | `cat .gitignore` | 第 6 行 `missions/`，导致 `git ls-files missions` = 0 |
| Repository text | 对 `missions/` grep「本机绝对路径前缀」并计数 | 14 处、8 个文件（004、005、008 的 evidence/reviews）。无凭据、无邮箱、无 IP |
| Repository text | 对已跟踪文件 grep「本机绝对路径前缀 / 本机用户名」 | 仅 `DELIVERY-PROFILE.md:16` 一处（本机家目录下的 profile 路径），已随本 Mission 改为 home 相对写法 |
| Git history and decisions | `git log --oneline -5`；`ls missions/*/decisions/` | 014/015 都已闭环，记录只在本机 —— 正是 P1-9 要解决的「外部不可核对」 |
| Templates and schema | `grep -n 'check_missions' scripts/check_package.py` | 014 新增的 `check_missions()` 因 `missions/` 被 ignore 在 CI 里 glob 为空、静默跳过；入库后它会真正生效，这是附带收益 |

## Reuse instead of re-derive

| Artifact | Location | Use |
|---|---|---|
| issue #2 P1-9 + FIX-21 + 评论 D1 | `gh issue view 2` | 直接当方案来源，不重新论证「要不要入库」 |
| `check_missions()` | `scripts/check_package.py` | 入库后自动成为 CI 级回归，不需要新写检查 |
| 014 的 `packed ⊆ tracked` 断言 | `scripts/check_package.py` | 入库后 `tracked` 变大，仍须保证 `missions/` **不**进 tarball |

## Overlap risks

| Risk | Relation | Handling |
|---|---|---|
| 与 issue #2 P1-9 重叠 | same | 本 Mission 就是它的执行；完成后在 issue 里回报 |
| `missions/` 被 `files` 白名单带进 npm 包 | different meaning | `package.json` 的 `files` 不含 `missions/`，已实测 packed 57 文件不变；用 `packed ⊆ tracked` 断言守护 |
| 公开不可逆 | different meaning | A3：本机绝对路径已全部脱敏；推送前需人类 Owner 显式确认 |

## Result

```text
Recorded (STEWARD): FLOW-01 — 2026-12-03T16:24:00+08:00
Owner-Agent: accepted
```
