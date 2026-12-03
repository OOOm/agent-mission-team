# Verify Plan 002（返工轮 R1）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2（P0 部分）
Decision reviewed: ATO-2026-014-DECISION-002
Result: APPROVE
Accepted: P0-A（root 布局优先）、P1-A（--root 必须含 manifest）、P1-B（fullmatch 去尾换行）、P1-C（解码/路径异常）、P1-D（scope 路径校验）、P1-E（gate 检查限定标准布局 + NOTE）
Required changes: 见「六条回归必须存在」
Acceptance tests: 见「复审命令」
DOC-SYNC required: yes（与 VERIFY-PLAN-001 同一批失真清单，见 flow/DOC-SYNC-001.md）
May implementation start: yes
```

## 六条回归必须存在

| # | 回归 | 断言 |
|---|---|---|
| 1 | `missions/<id>/.git` 劫持 | 真实 gate 为空模板时 `validate_mission.py missions/<id>/mission.json` **exit 1**，且 `check_missions()` 也失败 |
| 2 | `--root` 不含 manifest | 拒绝（exit 2），并给出「必须包含 manifest」的明确信息 |
| 3 | `mission_id` 尾随 `\n` | validator、`schema_errors`、`init` 三处**全部拒绝** |
| 4 | 二进制 DEDUP / `\u0000` 路径 | 返回错误清单，**无 traceback** |
| 5 | `scope.allowed_paths: ["/"]`、`forbidden_paths: ["/etc/passwd"]` | validator **单跑**即红 |
| 6 | 非标准布局（示例 fixture、`init --out /tmp/x/m`） | 跳过 gate 文件检查并打印 `NOTE`，不静默 |

## 复审命令

```bash
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'   # 期望 ≥96
python3 scripts/check_package.py                                                   # 期望 OK
for f in missions/*/mission.json; do python3 skills/agent-mission-team/scripts/validate_mission.py "$f"; done   # 14/14
npm pack --dry-run --json                                                          # packed ⊆ git ls-files

# P0-A 劫持回归（必须在 /tmp 跑，不得在工作区）
t=$(mktemp -d); R="$t/repo"; mid=SYN-001
mkdir -p "$R/.git" "$R/missions/$mid/flow"
# 写 mission.json（status=approved）、真实 gate 留空模板
(cd "$R" && python3 <repo>/skills/agent-mission-team/scripts/validate_mission.py missions/$mid/mission.json)  # 期望 exit 1
mkdir -p "$R/missions/$mid/.git" "$R/missions/$mid/missions/$mid/flow"
printf 'Verdict: new\nChecked at: 2026-12-03\n' > "$R/missions/$mid/missions/$mid/flow/DEDUP-CHECK-001.md"
(cd "$R" && python3 <repo>/skills/agent-mission-team/scripts/validate_mission.py missions/$mid/mission.json)  # 仍须 exit 1
```

## 复审通过条件

1. 六条回归全部存在且真的会红（用变异测试证明：把修复回退后对应测试必须失败）。
2. 14/14 既有 Mission 仍通过。
3. `validate(mission)` 无 root 时语义不变。
4. 无新增越界文件改动、`package.json` 版本仍 0.6.0。

```text
Recorded (REVIEWER): REV-01 — 2026-12-03T15:26+08:00
Owner-Agent: accepted — 见 decisions/DECISION-002.md
```
