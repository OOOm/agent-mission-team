# Decision DECISION-003

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2
Decision: MODIFY
Decision-ID: ATO-2026-014-DECISION-003
Proposed approach: 撤销 P1-E 的「非标准布局跳过闸门检查」，改为「只要能解析出 root 就一律检查」
Why: issue #2 的原始复现命令在 P1-E 下重新变绿
Alternatives: 修订 acceptance #1 的口径（被拒）
Tradeoffs / risks: 仓库自带示例 fixture 不再能被 CLI 单独校验
Affected paths: skills/agent-mission-team/scripts/{validate_mission,test_validate_mission}.py、scripts/check_package.py
Tests: 见 reviews/VERIFY-PLAN-003.md
Target release: 不发布
Owner actions: 补 O1/O2 的 scope 决策后合并
```

## 问题

REVIEW-002 指出（Owner-Agent 已复现确认）：issue #2 正文给出的 P0-3 复现命令是

```bash
tmp=$(mktemp -d)
init_mission.py --out "$tmp/m" ...        # 注意：不是 missions/<id>/ 布局
rm -rf "$tmp/m/flow"
validate_mission.py "$tmp/m/mission.json"  # 现在打印 NOTE + OK, exit 0
```

P1-E 把「非标准布局」定为跳过闸门检查，于是**issue 的原始复现命令重新变绿**。任何人按 issue #2 重跑一遍，都会得出「P0-3 没修好」。

## 裁决

**撤销 P1-E 的跳过分支。** 闸门检查的判据改为：

| 情况 | root | 闸门检查 |
|---|---|---|
| 标准布局 `missions/<id>/mission.json` | `parent.parent.parent`；`--root` 必须等于它，否则 exit 2 | 开 |
| 非标准布局 + 显式 `--root` | 该 root，且必须包含 manifest | 开 |
| 非标准布局 + 向上找到 `.git` | 该祖先 | 开 |
| 非标准布局 + 找不到 `.git` | `Path.cwd()` | 开 |

即：**只要 `root` 能解析出来，就检查。** 不再有「布局不对所以不查」的分支，也就没有静默（或 NOTE 式）放宽。

## 被拒的替代方案

- **改 acceptance #1 的口径**（把验收改成「须在标准布局下验证」）：Review 提过这条路。**拒绝**。验收措辞可以改，但 issue 正文里的复现命令是外部事实，改自己的验收去迁就它等于自证没修好。用户重跑 issue 复现时不会读我们的 acceptance。
- **保留 P1-E 但在声明了 `flow.dedup_check` 时强制检查**：等价于本裁决，但多一个条件分支和一类「声明了但不查」的语义漏洞。

## 代价（必须承认）

1. 仓库自带示例 `skills/agent-mission-team/assets/examples/minimal-mission.json` 声明了 `flow.dedup_check` 指向 `missions/DEMO-M-001/flow/DEDUP-CHECK-001.md`，该文件不在仓库里。因此**直接对示例跑 CLI 会报 gate 缺失**（`exit 1`）。
   - 缓解：`scripts/check_package.py` 的 `check_example()` 继续在临时 root 里复制到标准布局并配好 gate 文件来验证示例；示例作为 fixture 的有效性由 `npm test` 覆盖。
   - 记录：DOC-SYNC-001 的 D4 行（`references/mission-reference.md:3`、`references/doc-sync.md:65`「examples must still pass the validator」）需据此改写，留后续文档 Mission。
2. **`init --out <dir>` 的产物在非标准布局下不能立即通过校验**（R3 实测，Owner-Agent 已确认）。
   - 根因：`init` 把 gate 写到 `<out>/flow/DEDUP-CHECK-001.md`，而 manifest 声明的 `flow.dedup_check` 是**仓库相对**路径 `missions/<id>/flow/DEDUP-CHECK-001.md`。解析恒为 `<root>/missions/<id>/flow/…`；只有当 `<out> == <root>/missions/<id>`（即 out 本身已是标准布局）时二者才重合。
   - 这是 `init` 的**固有不自洽**，不是本 Mission 引入的（改动前没有任何文件检查，所以从未暴露）。
   - **裁决：接受该约束，不改 `init` 的路径语义。** 理由：manifest 的闸门路径是仓库相对的（PACKET-001 与 VERIFY-PLAN-001 误伤 #6 已明确），让 `init` 为非标准 `--out` 生成自洽路径等于引入第二种路径语义，属协议变更。
   - 后果：`init --out <任意非 missions 目录>` 后立即校验会报 `must point at an existing file`。正确用法是 `--out <repo>/missions/<id>`。
   - 防误伤测试因此改为**标准布局**版本：`init --out $tmp/missions/<id>` → 立即校验 → `exit 0`。

## 硬性要求

- 标准布局的 `--root` 约束（DECISION-002 P1-A + R2 的 `StandardLayoutRootTest`）**必须保留**。
- 必须有一条测试，逐字复刻 issue #2 的 P0-3 复现命令，断言 `exit 1` 且输出含 `existing file`。
- 必须有一条测试，`init --out <tmp>` 后**立即**校验仍是 `exit 0`（防误伤）。
- `check_example()` / `check_init()` 必须仍然全绿。

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T15:35+08:00
Reviewed: REVIEW-002（REV-01，Result: APPROVE，附 P1 口径冲突）
Human approval: A1 范围内，撤销的是本 Mission 自己刚加的放宽，不扩大 scope
May implementation start: yes
```
