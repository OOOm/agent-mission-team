# Review REVIEW-002（复审，R2 快照）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-014
Result: APPROVE（附合并前置条件）
Snapshot: 104 tests；validate_mission.py / test_validate_mission.py / check_package.py 已含 R2 修复
```

## 六条逐条（VERIFY-PLAN-002）

| # | 项 | 判定 | 证据 |
|---|---|---|---|
| 1 | P0-A `.git` 劫持 | PASS | A1/A2/A3 三种变体均 `exit 1`（读真实空模板），无 traceback；删掉布局优先分支后 2 个用例变红 |
| 2 | P1-A `--root` 约束 | PASS | 不含 manifest → `exit 2`；`--root missions/<id>` → `exit 2` |
| 3 | P1-B 尾随换行 | PASS | validator / schema / init 三处全拒；`MISSION_ID_RE.fullmatch → match` 变异后 2 个用例变红 |
| 4 | P1-C 解码/路径异常 | PASS | 二进制 DEDUP → `cannot be read as UTF-8`；`\u0000` evidence → 错误条目 |
| 5 | P1-D scope 路径 | PASS | 删掉 scope 两段 `check_skill_path` 后 3 个用例变红 |
| 6 | P1-E 非标准布局 | PASS（按 DECISION-002 #6） | 但引出下方 P1 口径冲突 |

## 对残余风险的裁决

- `--root` 指向 `missions/<id>`：**不是可接受残余，必须再修 → 当前快照已修**（`StandardLayoutRootTest`）。
- 非标准布局跳过：DECISION-002 已批准的刻意放宽，但 **`NOTE` + `exit 0` 不能替代 acceptance #1**。

## 新发现的 P1（口径冲突，非代码缺陷）

issue #2 正文的 P0-3 原始复现命令（`init --out $tmp/m` → 删 `flow/` → 不带 `--root` 校验）在 P1-E 下输出 `NOTE: gate checks skipped` + `OK`、`exit 0`。这与 acceptance #1「6 个 P0 的复现命令全部不再复现」冲突。

## 合并前置条件

1. 处置该 P1：要么修订 acceptance #1 的口径，要么撤销 P1-E 的跳过分支。
2. DOC-SYNC-001 落盘并处置 O1/O2/O3；O1/O2 若不扩 scope，必须在 FLOW-REVIEW 记录为已知漂移。

## 结论

**代码层面无需再返工；`APPROVE` 附上述两条前置。** 若保留 P1-E，本结论随即转为 REVISE。

```text
Recorded (REVIEWER): REV-01 — 2026-12-03
Owner-Agent: accepted — 选择撤销 P1-E（见 decisions/DECISION-003.md）；前置条件 2 见 flow/DOC-SYNC-001.md 与 decisions/DECISION-004.md
```
