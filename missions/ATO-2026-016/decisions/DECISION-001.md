# Decision DECISION-001

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-016
Issue: OOOm/agent-mission-team#2（P1-9）
Decision: ACCEPT
Decision-ID: ATO-2026-016-DECISION-001
Proposed approach: 脱敏本机路径后把 missions/ 纳入版本控制
Why: 见下
Alternatives: 见下
Tradeoffs / risks: 公开不可逆
Affected paths: missions/、.gitignore、DELIVERY-PROFILE.md、CHANGELOG.md
Tests: check_package.py（含 check_missions 16 个）、104 单测、16/16 Mission
Target release: 不发布
Owner actions: **推送前需人类 Owner 显式确认**（公开不可逆）
```

## 为什么做

issue #2 的 P1-9：`git ls-files missions` 为 0，而 README 开篇写的是「决策和证据留在 Git」。结果是：

- 014 的 4 份 Decision、015 的 12 条 P2 处置表**外部无法核对**，只能靠聊天记忆；
- `check_missions()`（014 新增）在 CI 里 glob 为空、静默跳过 —— **CI 绿证明不了 16/16 回归**，这条已写进 014 的 FLOW-REVIEW。

入库后两件事同时解决：记录可核对，且 `check_missions()` 成为真正的 CI 级回归。

## 脱敏

| 范围 | 发现 | 处理 |
|---|---|---|
| `missions/` | 14 处本机仓库绝对路径，分布在 8 个文件（004/005/008 的 evidence 与 reviews） | 替换为 `<repo>`；残存的本机家目录前缀兜底替换为 `~` |
| 已跟踪文件 | 仅 `DELIVERY-PROFILE.md:16` 一处本机家目录绝对路径（`~/.dsh/profiles/desktop/package.json` 的绝对形式） | 改为 home 相对写法 |
| 凭据 / 邮箱 / IP | 扫描 `ghp_`/`sk-`/`AKIA`/私钥头/邮箱/IP —— **0 命中** | 无需处理 |
| 垃圾文件 | `.DS_Store`/`*.pyc`/`__pycache__`/`*.tgz` 在 `missions/` 下 **0 个** | 无需处理 |

脱敏后复查：对 `missions/` 与全部已跟踪文件 grep「本机绝对路径前缀 / 本机用户名」，均为 0 命中。

## 验证（入库前）

| 项 | 结果 |
|---|---|
| `git add -n missions` | 164 个文件，最大 57KB，总计约 1.1MB |
| `check_package.py` | exit 0（`check_missions()` 现在真跑 16 个 manifest） |
| 单测 | 104 OK |
| `missions/*/mission.json` | 16/16 PASS |
| `npm pack --dry-run` | 仍 57 文件，**`missions/` 不在包内**、docs 仍 7 个 |
| `packed ⊆ tracked` | 成立（tracked 由 73 → 237） |

## 被拒方案

- **只提交 `missions/WORK-INDEX.md` 与 `mission.json`（最小集）**：`docs/` 与 `evidence/` 才是「证据」，只提交清单等于保留了「外部不可核对」的问题。
- **移入私有仓库**：issue 评论的 D1 已选 A（入库公开），且协议本身主张「记录在 Git」。
- **改写历史里已经推出去的绝对路径**：`DELIVERY-PROFILE.md:16` 的绝对路径已在 `38482da`/`e76d5f5` 两次提交中出现；本次**只修正工作树**，不重写历史（重写历史是 A3+ 且影响他人 clone）。若要彻底清除，需单独立项并强推，代价大于收益。

## 风险

1. **公开不可逆**：一旦推送，164 个文件的全部历史进入公开仓库。脱敏已完成，但这是唯一一次「推了收不回」的操作。
2. 贡献者本地若已有 `missions/`，`git status` 会开始显示它们为可跟踪 —— 这是预期行为，且 `.gitignore` 的其余规则（`__pycache__`、`*.tgz`）仍生效。
3. CI 会开始校验仓库自带的 16 个 Mission；将来若有人在本地提交一个坏 manifest，CI 会红。这是要的效果。

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T16:28+08:00
Human approval: 人类 Owner 已批准「先起脱敏 + 入库 Mission」（2026-12-03）；推送仍需最后确认
May implement: yes（已完成，本地已提交）
May push: PENDING
```
