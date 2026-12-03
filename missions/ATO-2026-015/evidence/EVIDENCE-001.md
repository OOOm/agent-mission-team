# Evidence EVIDENCE-001 — ATO-2026-015

## 交付

17 文件，+78/−58（`git diff --stat`）。运行时逻辑零改动：`scripts/install_codebuddy.py` 仅 `MEMORY_BLOCK` 一行 agent 名（diff 为 1 insertion / 1 deletion），其余全为文档与 `.github/ISSUE_TEMPLATE/mission.yml` 的默认值。

## 硬断言

| 命令 | 结果 |
|---|---|
| `python3 scripts/check_package.py` | exit 0；`OK: … are valid`；约 3.5–4.0s |
| `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | `Ran 104 tests … OK` |
| `npm test` | exit 0 |
| playbook 锚点 | `broken anchors: none` |
| `agents/` | 5 个 `mission-*.md`（未变） |
| `package.json` version | 仍 0.6.0（未改） |

## 反事实断言 grep 复核

| Pattern | 结果 |
|---|---|
| `validator 只校验路径` / `不读内容` | 仅剩 `CHANGELOG.md:28`（0.6.0 历史 Known，有意保留；`[Unreleased]` 已声明取代） |
| `全量入包` / `整套文档随包` | 全仓 0 命中 |
| `4 个 mission-*` / `四个角色 Agent` | tracked 文件 0 命中；仅 `docs/intro.html`（未跟踪草稿） |
| `未打 tag` | 0 命中 |
| `会拒绝未批准的 manifest`（旧措辞） | 仅 `docs/intro.html:989`（未跟踪草稿） |
| `discovery_lane` / `merge_authority` / `cost_or_token_budget` 等假字段 | 0 命中（playbook 示例已换真实字段） |

## 值得记的三件事

1. **A 组 agent 发现了 Packet 的漏项**：`DELIVERY-PROFILE.md:25` 仍写「单 job 约 2 秒」，与同文件 `:13` 的 4–5 秒矛盾，而 Packet 只点了 `:13`。补为 B23。
2. **A16 判定为「需要改」**：`git-workflow.md:90` 把 DEDUP 闸门摆在合并条件里，与统一后的「离开 draft」不是同一处；已改为指向 `operating-model.md` 的唯一定义。
3. **两个执行者都主动报告了超出 Packet 的改动**（B21 多改 placeholder 与加 Steward 行、B15 换成 `npm test` 写法、B7 显式写三条命令），理由均可接受且不改变事实；未回退。

## 未做

- issue #2 的 P2 #5（Steward 只读却要写 DELIVERY-PROFILE）：属协议措辞变更，留后续。
- issue #2 的 P2 #8（`work_index` 路径）：需改 `init` 或移动索引，留后续。
- `docs/intro.html`：未跟踪草稿，不入 git、不入包，未改。

## 合并与 CI

```text
Commit:  e76d5f5  docs: 让文档追平 0.6.0 之后的代码
Push:    38482da..e76d5f5  main -> main
CI run:  47064313093  validate  success（11s，1 次 run）
         https://github.com/OOOm/agent-mission-team/actions/runs/47064313093
```

## 交付后补的一条（B24，由 A 组 agent 发现）

`README.md:69` / `README.en.md:71` / `README.en.md:81` 原本是 DEDUP 闸门的第四、第五种说法（「不进入实现」）。issue #2 的 P2 #4 抱怨的正是「5 份文档 5 个位置」，故一并统一到「离开 draft」。
定案：**A16 不回滚**。全仓 `blocks Authorize` / `out of implementation` / `no implementation before a recorded DEDUP` 现已 0 命中（0.6.0 的历史条目除外，已由 `[Unreleased]` 声明取代）。

## 已知残留（P3，未修，已记录）

- **中英详略不对称**：`README.md:69` 写「已落盘且已填 `Verdict:` / `Checked at:` 的 DEDUP-CHECK」，`README.en.md:71` 只写 `recorded DEDUP-CHECK`。二者是同一断言（`recorded` 可涵盖存在与已填），**不是反事实**，属详略差异。按 `doc-sync.md` 的「中英口径一致」从严看可补一行；本 Mission 不为一句详略再花一次 CI。
- `CHANGELOG.md` 的 0.6.0 历史条目（`:10`、`:26`、`:28`）：保留，由 `[Unreleased]` 声明取代。
- `docs/intro.html`（未跟踪草稿）：仍有 3 处旧陈述，不入 git、不入包。
