# Agent Mission Team

**一次授权，一个 Agent，一串看得见的 Loop。**

Git-native 的可信自主交付协议：先把「交付什么、什么算完成、边界在哪、什么时候必须回来问」写成一份**交付合同**，只批一次；然后由**一个主 Agent**在同一个上下文里按 **Loop** 交付——每个 Loop 有可核对的 `Done when`、会话内进度播报、PASS/FAIL 和证据；决策与证据留在 Git。

`v0.9.2` · MIT · 零运行时 · DSH / CodeBuddy / Codex

- **默认单 Agent**：不再按岗位（Owner-Agent / Steward / Discovery / Review / Developer）拉起多个 Agent。角色变成同一上下文里的阶段检查点。
- **一次授权**：批的是交付合同——交付物与完成定义、allowed/forbidden paths、non-goals、验收命令、语言、autonomy、时间盒、停问条件。批完后常规选择自己定、记进 Decision，不打断你。
- **Loop 交付**：每个 Loop 一个目标 + 一个可核对 `Done when`。开始、检查点、结束都播报；ETA 按已完成 Loop 的实际速度给区间；超时或同一验收反复失败，就交「已完成 / 卡在哪 / 下一步选项」。
- **子 Agent 只是例外**：Delegation Gate 三问；只有 explore / implement / review 三种用途；默认 0 个、深度 1 层。
- **旧 team 形态保留为 legacy**：`execution.mode: team` 或旧 manifest 仍可校验，不再是默认。
- **可执行校验**：`validate_mission.py` 校验 manifest；`check_delivery.py` 检查 diff 是否 ⊆ 允许路径、未批准不得改项目文件、关闭前 Loop 必须 PASS 且有证据。

- **Issue-first 记忆（v0.9）**：目标项目有 GitHub/GitLab remote → Issue 正文就是交付合同、评论就是 Loop/Decision/证据、PR/MR + CI 是代码与验收结果；新会话读 Issue + 最新评论 + PR/CI 就能接着干。无 remote 用本地 `missions/`。在 `mission.json` 的 `memory` 里记 `backend` 与 `issue`。

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills

npx -y github:OOOm/agent-mission-team update --profile ato-demo
```

看到 `agent-mission-team-skills` 行即为装好；需 DSH `^0.2.3-alpha.2 || ^0.3.0-rc.2 || ^0.4.0-alpha.1`。

[快速上手](docs/quickstart.md) · [常见问题](docs/faq.md) · [完整 Playbook](https://ooom.github.io/agent-mission-team/playbook.html) · [English](README.en.md)

## 30 秒看懂一个 solo Mission

1. **Intake**：主 Agent 读 `DELIVERY-PROFILE.md`、`missions/WORK-INDEX.md`、分支与 CI — 自己写一行去重结论。
2. **Delivery Contract**：写 `mission.json` + `DELIVERY_CONTRACT.md`。里面的每一格都是可核对的东西：`Done when`、验收命令、allowed/forbidden paths、non-goals、语言、autonomy、`timebox_minutes`、`max_attempts`、**何时必须回来问**。
3. **一次批准**：用户看合同点头一次；之后 scope、语言、权限不再分开确认。
4. **Loop**：`L1 复现 → L2 修复 → L3 证据/DOC-SYNC`。每个 Loop 播报开始、检查点和结束；PASS 才进下一个；FAIL 最多重试 `max_attempts` 次就停。
5. **Close**：证据、`LOOP-LOG.md`、DOC-SYNC、WORK-INDEX 一行；说清楚完成 / 卡点 / 残余风险。

```
[Loop 2/3] 修复重试竞态 — Done when: pytest tests/test_retry.py -q 通过 — 预计 10 分钟
[Loop 2/3] 检查点：新测试已变绿 → 正在跑全量回归（已用 4 分钟）
[Loop 2/3] PASS — 证据：tests/test_retry.py::test_retry_waits — 用时 8 分钟 — 下一个：Loop 3/3 证据与 DOC-SYNC
```

进度是广播，**不需要你回复**。你只在几种例外上被打断：要改范围、要做不可逆/公开动作、时间盒到、同一验收连续失败 `max_attempts` 次。其余不确定但安全的事：按最小改动定，记一行假设，继续做。

## 可执行的边界

- `skills/agent-mission-team/scripts/validate_mission.py` —— schema 对应的结构校验：scope、approval、autonomy、`execution`（solo/team、timebox、max_attempts、loop_log、delegations）、legacy team/flow/hiring。
- `skills/agent-mission-team/scripts/check_delivery.py` —— 确定性交付检查：diff 超出 allowed_paths / 命中 forbidden_paths、合同未批准却改了项目文件、Mission 关闭时仍有非 PASS 的 Loop 或没有证据 → 非零退出。
- CI（`npm test`）与 `quality_gates.commands` 仍然是「完成」的唯一裁判。Skill 是提示词层，强制执行来自宿主沙箱、审批、CI；Markdown 只表达意图，不充当证据。

## 它不做什么 / 什么情况下别用

1. **只想让多个 Agent 并行、不要审批的人**：v0.8 默认一个主 Agent；子 Agent 只在隔离上下文时按需开。它不提供调度器，也不把并行当卖点。
2. **没有 Git 托管、Issue/PR、CI 的本地项目**：证据链少了一半，收益打折。
3. **只想要一个能回答问题的问答**：一次性的问题不需要 Mission。
4. **需要合规认证、审计报告、SLA 的组织**：这里只有协议、模板和本地校验器。

## 安装的其他方式

- 本地目录：在仓库根执行 `dsh plugin --profile ato-demo add ./`。
- 先打包再装：`npm pack`，然后 `dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.9.2.tgz`。
- CodeBuddy：`codebuddy plugin marketplace add OOOm/agent-mission-team`，再 `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`。`/agents` 里只有 1 个可选的只读 `mission-reviewer`。
- Codex：`cp -R skills/agent-mission-team <repo>/.agents/skills/`（示例；以客户端文档为准）。

## 目录

```text
agent-mission-team/
├── skills/agent-mission-team/
│   ├── SKILL.md                     # 入口：合同 → Loop → Delegation Gate → 硬边界
│   ├── references/                  # loop-delivery.md 是 v0.8 核心；其余按需读
│   ├── assets/templates/            # DELIVERY_CONTRACT / LOOP_LOG / DECISION / EVIDENCE …
│   ├── assets/examples/solo-mission.json
│   ├── evals/                       # 触发与结果的评测夹具（还没有模型结果）
│   └── scripts/                     # validate / check_delivery / init / 单测
├── agents/mission-reviewer.md       # 唯一保留的 Agent：A2/A3 的只读 fresh-context 复核
├── bin/ scripts/                    # npx 入口、包校验、CodeBuddy 安装器
├── docs/                            # quickstart / faq / playbook / releasing / index
├── missions/                        # 历史 Mission 记录（v0.7 及以前，legacy 示例）
├── research/                        # 内部：v0.8 计划、学习路线、旧评估（不入包）
└── DELIVERY-PROFILE.md / CONTRIBUTING.md / CHANGELOG.md
```

## 文档

- [快速上手](docs/quickstart.md)
- [常见问题](docs/faq.md)
- [Playbook（v0.8 协议）](https://ooom.github.io/agent-mission-team/playbook.html) · 源码 `docs/playbook.html`
- [发版与维护](docs/releasing.md)
- 变更记录：`CHANGELOG.md`

## 贡献与许可

- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [LICENSE](LICENSE)（MIT）
- 本仓库的包校验：`npm test`（`python3 scripts/check_package.py` + `unittest discover`）与 `npm pack --dry-run`。
