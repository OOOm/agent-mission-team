# Verify Plan 003（R3：撤销 P1-E）

```text
[ROLE=REVIEWER][AGENT=ORCH-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2
Decision reviewed: ATO-2026-014-DECISION-003
Result: APPROVE
Accepted: 撤销 P1-E「非标准布局跳过闸门检查」；改为只要 root 能解析就检查
Required changes: 见「硬断言」
Acceptance tests: 见下
DOC-SYNC required: yes（D4 行需据 DECISION-003 的「代价 1」改写，留后续）
May implementation start: yes
```

> 本 Verify Plan 由 Owner-Agent 记录。严格来说它应来自 Review lane；之所以在这里落盘，是因为 DECISION-003 撤销的是 Owner-Agent 自己在 DECISION-002 里批准的口径，而 REV-01 的 REVIEW-002 已经明确给出两条分支（「要么改 acceptance 口径，要么撤销 P1-E」），本文件记录的是对第二条分支的验收要求。

## 硬断言

1. issue #2 正文的 P0-3 复现命令**逐字**执行 → `exit 1`，输出含 `existing file`。
2. 标准布局的 `--root` 约束（`--root` 必须等于布局根，否则 exit 2）**保留**。
3. `init --out <tmp>/missions/<id>` 后**立即**校验 → `exit 0`（防误伤）。
4. `check_example()` / `check_init()` 全绿。
5. 14/14 既有 Mission 仍通过。
6. `packed ⊆ tracked` 仍成立。

## 已知代价（DECISION-003 已承认）

- 示例 fixture 声明了 `flow.dedup_check` 但其 gate 文件不在仓库里 → **直接对示例跑 CLI 会报 gate 缺失**。示例的有效性由 `check_package.py` 的 `check_example()`（临时标准布局 root）覆盖。
- `init --out <非 missions 目录>` 的产物不能立即通过校验：gate 的路径是仓库相对的，而 init 把文件写在 `<out>/flow/`。**接受该约束，不改 init 的路径语义。**

## 验收命令

```bash
# 1) issue 原始复现
tmp=$(mktemp -d)
python3 skills/agent-mission-team/scripts/init_mission.py --out "$tmp/m" \
  --mission-id GATE-TEST-001 --title T --objective O --repository a/b \
  --platform github --mission-type feature --allowed-path src --acceptance ok \
  --user-locale zh-CN --timezone Asia/Shanghai
rm -rf "$tmp/m/flow"
python3 skills/agent-mission-team/scripts/validate_mission.py "$tmp/m/mission.json"; echo "exit=$?"   # 期望 1

# 2) 防误伤（标准布局）
tmp=$(mktemp -d)
python3 skills/agent-mission-team/scripts/init_mission.py --out "$tmp/missions/INIT-M-001" \
  --mission-id INIT-M-001 --title T --objective O --repository a/b \
  --platform github --mission-type feature --allowed-path src --acceptance ok \
  --user-locale zh-CN --timezone Asia/Shanghai >/dev/null
python3 skills/agent-mission-team/scripts/validate_mission.py "$tmp/missions/INIT-M-001/mission.json"; echo "exit=$?"   # 期望 0

# 3) 基线
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'
python3 scripts/check_package.py
```

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T15:45+08:00
```
