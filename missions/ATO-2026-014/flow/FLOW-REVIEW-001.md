# FLOW-REVIEW FLOW-REVIEW-001

```text
[ROLE=STEWARD][AGENT=FLOW-01][TYPE=FLOW-REVIEW]
Mission: ATO-2026-014
Status at close: integrate → merge
Dedup check: missions/ATO-2026-014/flow/DEDUP-CHECK-001.md（Verdict: new）
Rework rounds: 4（R1 REVISE / R2 --root 残余 / R3 撤销 P1-E / R4 测试口径）
Duplicates caught: 4（均在实现前拦住，0 条进入代码）
Stalls: 2（R3 防误伤测试不可满足；DOC-SYNC 待裁）
Handoffs: 4（DEV-01-A→DEV-01；DEV-01→REV-01；DISC+DEV→DOC-SYNC；REV-01→ORCH-01）
CI runs (MR/PR / main): expected 0/1 / actual 0/1（push main）
Process change: DECISION-004
```

## Rework 判定

| 轮 | 触发与根因 | 归属 | 本可避免于 |
|---|---|---|---|
| R1 | P0-A `.git` 劫持 + P1-A/B/C/D/E；P0-A 与 P1-B 直接来自 PACKET-001 自己的伪代码（`detect_root` 扫 `.git`；`MISSION_ID_RE.match`） | Review 主因；P1-C 解码异常为 Delivery 次因 | Packet 自检：伪代码当攻击面审、接口列矩阵 |
| R2 | 标准布局下 `--root missions/<id>` 仍解析影子 gate | Review（Packet 未列 `--root` × 布局组合） | 同一接口矩阵 |
| R3 | DECISION-002 选「非标准布局跳过 + NOTE」修示例回归，issue #2 原复现因此变绿 | Owner 主因；Review 次因 | 签署前用 issue 原文命令反查 |
| R4 | DECISION-003 把「`init --out $tmp/m` 后立即 exit 0」写成硬性必须，实际不可满足 | Owner（未验证可满足性） | 5 分钟 `/tmp` 实跑一次 |

4 轮共 9 项缺陷：**Delivery 独立根因 1 项（P1-C 解码异常），其余 8 项来自 Packet/Decision 的书面产物**。若只能改一处，改 **Decision 反查**：零成本，能挡掉 R3/R4 两轮。

## Duplicates caught

| 本会重复的东西 | 既有工件 | 拦在哪 |
|---|---|---|
| 重新发明 schema 校验器 / 测试框架 / 打包解析 | `scripts/check_package.py`、55 个单测、`check_packed_files()` | Intake 的 DEDUP Reuse 表；0 行重复实现 |
| 重开 013 已关闭的 CI 触发策略 | `DELIVERY-PROFILE.md` 事实 1、`missions/ATO-2026-013/` | Packet 只加 step；`validate.yml` 的 `on:` 零改动 |
| 用 `.npmignore` 修打包（issue #2 / FIX-20 的错误建议） | 实测：`files` 命中项不受 `.npmignore` 影响 | DECISION-001 D11；未写一行代码 |
| 顺手把 `missions/` 从 `.gitignore` 去掉（issue #9 / FIX-21） | `non_goals`、DECISION-001（A3） | scope 非目标，留后续 |

## Dedup 事后核账

- Reuse 表 **7/7 兑现**：`check_enum` 未重写验证器；55→104 测试复用 `_MissionTestCase`；`schema_errors` 扩写而非引 `jsonschema`；`check_packed_files` 加 `tracked_files()`；假 `dsh` 夹具复用；FIX 表 → TASK-001..009；013 的 `on:` 未动。
- **省掉的**：schema 选型、测试框架、打包解析、CI 触发 4 个设计讨论；diff 收敛到 11 文件。
- **没省到的**：DEDUP 没预见 `init` 的 `flow.dedup_check` 是仓库相对、而 `--out` 任意 → R3/R4 两轮全花在这儿。**结论：`new` 判对、0 重复实现，但 Reuse 表缺一行「既有实现是否有已知不自洽」。**

## WIP 与单写者

- 两个写者（DEV-01 / DEV-01-A）都动 `scripts/check_package.py`，但区段不重叠：`check_codebuddy`、`check_cli` 归 A；`schema_errors`、`check_packed`、`check_example/init/missions` 归 DEV-01。`git diff -U0` 的 hunk 无交叉。
- **返工 0 次由写者冲突引起**：R1–R4 的返工点全在 `validate_mission.py` / `test_validate_mission.py`。
- `assignments` 事前登记起了「声明」作用，没起「约束」作用——这次没炸是因为区段天然分离。**结论：同文件多 owner 时应强制写「区段/函数名 + 合并顺序」。**

## CI 判定

- 4 轮返工都在本地转绿，避免了 4 次大概率红的 run —— 攒完再推的姿势是对的。
- 但 `quality_gates.ci_required=true`，push 前 0 次 CI 等于未证明；merge 前必须 **恰好 1 次** push main。
- `.gitignore` 让 `missions/` 不进 CI checkout，`check_missions()` 在 CI 里 glob 为空静默跳过 → **CI 绿证明不了 14/14 回归**，该回归只有本地有。

## Reusable output

| Artifact | Location | 下次应复用而不是 |
|---|---|---|
| 闸门实现：`check_enum` / `repo_path` / `check_gate_file` / `check_dedup_record` / `detect_root` + 布局优先 | `skills/agent-mission-team/scripts/validate_mission.py` | 再写第二套路径/闸门校验，或重新讨论 `--root` 语义 |
| 全关键字 `schema_errors` + `assert_supported_schema` fail-closed + `check_missions()` | `scripts/check_package.py` | 引 `jsonschema` 或再写 schema 检查 |
| `tracked_files()` + `packed ⊆ tracked` + 7 文件 docs 白名单 | `scripts/check_package.py`、`package.json` | 再讨论 `.npmignore` 或「pack == archive」度量 |
| 104 测试及三类回归写法（`RootResolutionTest` / `StandardLayoutRootTest` / `IssueP03ReproTest`） | `skills/agent-mission-team/scripts/test_validate_mission.py` | 重写 root/闸门回归 |
| issue #2 P0-3 三命令复现 | `evidence/EVIDENCE-001.md` R3/R4 段 | 重新设计「怎么证明闸门生效」 |
| DOC-SYNC 21 行失真矩阵 | `flow/DOC-SYNC-001.md` | 后续 A0 文档 Mission 重新扫 diff |
| 布局约束裁决 | `decisions/DECISION-003.md` | 再提 `init --out` 任意目录 |

## Carry-over

- O3：其余 15 处文档失真（D3–D9、D13–D21）→ 后续 A0 文档 Mission。
- issue #2 的 P1 发布/供应链（nightly、v0.5.1 Release、npm 占名、`engines.node`）→ A3，另开 Mission。
- issue #2 的 P1-9（`missions/` 未入库）→ 可见性决策 A3。
- P2 五项 schema 边缘（`const`/`enum` 对 object/array、`additionalProperties` schema 形式、未知 `type`、时区对等、`check_missions` 遇坏 JSON 中止）。
- D21：`check_package.py` 现依赖 git，从 tarball 解包运行会红，文档未注明。

## Stop-doing

- 不把未实跑的 Packet 伪代码当规范。
- 不在 DECISION 里写未验证可满足的「必须」。
- 不把 `missions/` 里的索引当远端可核对证据。

## Process change

```text
DECISION-004:
Change: 任何写进 DECISION 的「硬性要求 / 验收命令」，签署前必须由 Owner-Agent 在 /tmp 实跑一次；
        跑不通或不可满足时，改写成「约束 + 替代验收」，不得原样下发。
Effective from: ATO-2026-014 之后的第一个 Mission 的 DECISION-001。
```

## 给 Owner-Agent 的三条改进

1. **Decision 签署前做 5 分钟可满足性探针**：把每条「必须」粘进 `/tmp` 实跑，把命令 + 退出码贴进 DECISION。DECISION-003 的「`init --out $tmp/m` 后立即 exit 0」只要跑一次就会看到 exit 1，R3/R4 两轮可省。
2. **Packet 增两列「伪代码出处 / 是否已实跑」，并对 `--root` 列 3×3 矩阵**：`detect_root` 的 `.git` 扫描与 `re.match` 的 `$` 尾换行都是 5 行内可发现的；矩阵 = {标准布局, 非标准+`--root`, 非标准+无 `--root`} × {不给, 布局根, `missions/<id>`}，R1/R2 可省。矩阵结果直接变成 `StandardLayoutRootTest` 的用例。
3. **merge 前一次收口「记录缺口 + 唯一一次 CI」**：补齐 `REVIEW-001/002`、`VERIFY-PLAN-003`，把 `MISSION.md` 的 status/acceptance 与 `DELIVERY-PROFILE` 一起更新，然后**恰好 1 次** push main；把 run 链接与 `Ran 104 tests` 写进 EVIDENCE，再落索引行。

```text
Recorded (STEWARD): FLOW-01 — 2026-12-03
Owner-Agent: accepted — 记录缺口已补齐（REVIEW-001/002、VERIFY-PLAN-003、MISSION.md），DECISION-004 采纳流程变更
```
