# Decision DECISION-002

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2（P0 部分）
Decision: MODIFY
Decision-ID: ATO-2026-014-DECISION-002
Proposed approach: 按 REVIEW-001 的 REVISE 结论返工 P0-A 与 P1-A/B/C/D，并补一条 P1-E
Why: 见下「逐条裁决」
Alternatives: 见下「被拒方案」
Tradeoffs / risks: 见下
Affected paths: skills/agent-mission-team/scripts/{validate_mission,init_mission,test_validate_mission}.py、scripts/check_package.py
Tests: 见 reviews/VERIFY-PLAN-002.md
Target release: 不发布
Owner actions: 返工后重新复审；合并/push 仍需人类 Owner 批准
```

## 背景

Delivery 交付后由 REV-01 做集成复核，结论 `REVISE`。Owner-Agent 独立复核复核意见，**全部采纳**。

## 逐条裁决

| ID | 问题 | 裁决 | 理由 |
|---|---|---|---|
| P0-A | `detect_root` 用「向上找最近 `.git`」，在 `missions/<id>/` 放一个 `.git` 即可劫持 root，让真实 gate（空模板）解析到影子路径并通过 | **修**。改为**布局优先**：manifest 位于 `missions/<id>/mission.json` 时 root 直接取 `parent.parent.parent`，`.git` 扫描只用于非标准布局 | 不需要任何 flag、`.git` 对 git 不可见、`missions/` 又被 gitignore → 绕过零痕迹，`check_missions()` 同样被骗。这道闸门是本 Mission 的全部意义 |
| P1-A | `--root` 可指向伪造 root | **修**。显式 `--root` 必须包含 manifest | 一个守门命令不应该有一个能改变答案的 flag |
| P1-B | `mission_id` 尾随 `\n` 通过（`re.match` 的 `$` 允许尾换行） | **修**。`MISSION_ID_RE` / `DEDUP_PATH_RE` / `BRIEF_PATH_RE` / `HIRE_ID_RE` 全改 `fullmatch`；`schema_errors` 对 `^…$` pattern 用 `fullmatch` | PACKET-001 给的伪代码本身有此缺陷，Delivery 照单实现。正则会撒谎比没有正则更糟 |
| P1-C | 非 UTF-8 gate 文件 → `UnicodeDecodeError` traceback；`\u0000` 路径 → `ValueError` | **修**。`check_gate_file` catch `(OSError, UnicodeDecodeError)`；`repo_path` catch `(OSError, ValueError)` | P0-1 的核心承诺是「坏输入给错误清单，不给 traceback」。中文环境 GBK 另存的 DEDUP 很现实 |
| P1-D | agent 侧 validator 仍接受 `scope.allowed_paths: ["/"]`（schema 已拒绝） | **修**。对 `scope.allowed_paths[]` / `forbidden_paths[]` 调 `check_skill_path` | 正是 issue P0-6 点名的「验证器比 schema 更松」 |
| P1-E | 示例 fixture 与任意 `--out` 的 init 产物，直接跑 CLI 会因 gate 缺失而红（以前绿） | **修**。**闸门文件检查只在标准布局下生效**：manifest 位于 `missions/<id>/mission.json`，或显式 `--root` 且包含 manifest。非标准布局跳过文件检查并打印 `NOTE`（不静默） | 这是本批引入的用法回归。示例是 fixture 不是 Mission；把「示例也要有 DEDUP 文件」强加给它没有意义。NOTE 保证不是静默放宽 |

## 被拒方案

- **只修 P0-A 不修 P1-A**：留一个能改变答案的 flag，等于把绕过从「零成本」降到「一秒钟」。
- **把 schema 的 `$` 改成 `\A…\Z`**：ECMA-262 里 `$` 本就没有尾换行例外，改 checker 更稳，也避免 schema 偏离标准语义。
- **删掉 `--root` 彻底**：`check_example` / `check_init` 与外部校验器仍在用；改「必须包含 manifest」比重写 fixture 机制便宜。
- **给示例补一个 `missions/DEMO-M-001/` 树**：`assets/` 与 `missions/` 都要动，且会让示例假装是一个真 Mission。P1-E 的布局规则更干净。
- **P2 项本批一起做**（`const`/`enum` 对 object/array、`additionalProperties` schema 形式、未知 `type`、`check_datetime_format` 的 tz 对等）：**不做**。它们当前在 schema 里不可达，且会把 P0 返工的 diff 撑大到难以逐行复核。留后续 Mission。

## 风险

- P1-E 让非标准布局失去文件检查。这是**有意放宽**，代价是「把 Mission 放在 `missions/<id>/` 之外就绕过闸门」。缓解：`NOTE` 明示未检查；协议文档后续 Mission 明确「标准布局是唯一被机器校验的布局」。
- `check_skill_path` 引入到 `scope` 会让一批历史 manifest 变红。已实测：14 个 Mission 的 scope 值全部通过。
- 返工后必须重跑：90+ 测试、`check_package.py`、14/14 Mission、`packed ⊆ tracked`。

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T15:25+08:00
Reviewed: REVIEW-001（REV-01，Result: REVISE）
Human approval: A1 范围内，返工属修复同一批缺陷；scope 未扩大
May implementation start: yes
```
