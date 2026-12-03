# Review REVIEW-001（集成复核，第一轮）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-014
Result: REVISE
Baseline: 9ffb421 + 工作区 9 文件（Delivery R0 交付）
```

> 复核方式：`git diff` 全量通读 + 在 `/tmp/rev01/{repo,ci,hijack}` 三个副本里做破坏性验证。复核期间未改动工作区。

## 逐条判定

| # | 项 | 判定 | 关键证据 |
|---|---|---|---|
| P0-1 | 枚举类型崩溃 | PASS | 7 个字段传 list/dict 全部返回字段级错误，无 traceback |
| P0-2 | `mission_id` 穿越 | PARTIAL | `/`、`..`、空格、盘符、>64 已拒；**尾随 `\n` 仍被接受** |
| P0-3 | 闸门可机检 | PARTIAL | 存在性 + verdict 生效；**但 `detect_root` 可被 `missions/<id>/.git` 劫持** |
| P0-4 | `update --force` | PASS | 假 `dsh` 记录到 `add … github:OOOm/agent-mission-team` |
| P0-5 | 安装器自毁/越界 | PASS | `--target .` 拒绝且源码完好；符号链接目标拒绝；`CODEBUDDY.md` 是目录时无半装 |
| P0-6 | Schema 装饰品 | PARTIAL | 关键字 + fail-closed + `check_missions` 生效；**validator 仍接受 `scope.allowed_paths: ["/"]`** |
| P1-7 | 单测进 CI | PASS | workflow 新步骤 + `npm test` 串联；90 tests |
| P1-8 | pack 夹带未跟踪 | PASS | packed 57 / tracked 73 / diff [] |

## 找到的问题

### P0（阻塞）

**P0-A `detect_root` 可被 mission 目录内的 `.git` 劫持。** `missions/<id>/.git` 把 root 变成 mission 目录，影子 gate 在 `missions/<id>/missions/<id>/flow/…` 被解析到；**真实 gate 仍是空模板时命令返回 OK**。不需要任何 flag，`.git` 对 git 不可见、`missions/` 又被 gitignore → 绕过零痕迹；`check_missions()` 同样被骗。

### P1（应修）

- **P1-A** `--root` 可指向伪造 root。
- **P1-B** `mission_id` 尾随 `\n` 通过（`re.match` 的 `$` 允许尾换行；`init --no-steward` 可写出带换行的 id）。
- **P1-C** 非 UTF-8 gate 文件 → `UnicodeDecodeError` traceback；`\u0000` 路径 → `ValueError`。
- **P1-D** validator 未对 `scope.allowed_paths/forbidden_paths` 做路径校验（schema 已拒 → 双源不对称）。
- **P1-E**（复核者补充）示例 fixture 与任意 `--out` 产物直接跑 CLI 会红 —— 属本批引入的用法回归。

### P2（可留后续）

`const`/`enum` 对 object/array 值被忽略；`additionalProperties` 的 schema 形式静默忽略；未知 `type` 静默通过；`check_datetime_format` 与 `check_timestamp` 的 tz 不对等；测试模块在 CodeBuddy 安装形态下 import 失败；`check_missions` 遇坏 JSON 直接中止；`tracked_files()` 硬依赖 git。

## DOC-SYNC 输入

17 处读者可见失真，其中 8 处「说反话」。完整清单见 `flow/DOC-SYNC-001.md`。

## 结论

**REVISE。** 不能 APPROVE 的原因是一条 P0：`detect_root` 的 `.git` 扫描让文档命令在「真实 DEDUP 仍为空模板」时返回 OK，且 `check_missions()` 同样被骗——这正是本 Mission 要守的那道闸门。加上三条 P1 与 validator 的 scope 放宽，判 REVISE；修完 P0-A 与 P1-A/B/C/D/E 后可复审为 APPROVE。

```text
Recorded (REVIEWER): REV-01 — 2026-12-03
Owner-Agent: accepted — 见 decisions/DECISION-002.md
```
