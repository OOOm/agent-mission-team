# Agent Mission Team

**先批准团队，再让 AI 写代码的 Git 协作协议**

一个需求一个 Mission（一次需求的完整工作单元）：先定实现边界与验收命令，再让 Agent 写代码，决策和证据留在 Git。

`v0.7.0` · MIT · 零运行时 · DSH / CodeBuddy / Codex

- **批准后才动手**：未确认团队清单（Team Manifest）与语言，不拉起子 Agent（spawn）、不改项目文件；批准前只可生成本地 Mission 草案与补齐缺失的交付画像；`validate_mission.py` 会拒绝「非 `draft` 且未批准」的 manifest（`draft` + `pending` 只打 NOTE）。
- **评审在前**：先有 Implementation Packet（实现包）和验收命令，Delivery 只在批准的文件边界内实现。
- **零运行时**：没有服务、数据库或调度器；只有 Skill、模板和几个本地校验脚本，决策与证据留在 Git。

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills
```

看到 `agent-mission-team-skills` 行即为装好；需 DSH `^0.2.3-alpha.2 || ^0.3.0-rc.2`。

[5 分钟上手](docs/quickstart.md) · [三种形态怎么选](#三种形态怎么选) · [在线规范](https://ooom.github.io/agent-mission-team/playbook.html)

## 30 秒看懂差异

普通 multi-agent 编排解决的是「怎么让多个 Agent 同时跑」；它解决的是「跑之前谁批准、跑的时候边界在哪、跑完证据在哪」。它不带运行时，也不抢占你的聊天窗口——同一份 Mission 可以在 DSH、CodeBuddy 或 Codex 里执行，结果留在 Git。你得到的不是更快的 Agent，而是一条可回放的决策与证据链。

## 三种形态怎么选

| 你的情况 | 选它 | 动作 | 成功标志 |
|---|---|---|---|
| **默认**：已装 DSH，想跟着仓库更新 | DSH Bundle | `npx -y github:OOOm/agent-mission-team install --profile <名字>`（已装则自动走 update） | `--dump-config` 出现 `agent-mission-team-skills` 行 |
| 团队统一用 CodeBuddy Code，要团队共享 | CodeBuddy 插件 / Marketplace | `codebuddy plugin marketplace add OOOm/agent-mission-team` → `codebuddy plugin install agent-mission-team@agent-mission-team --scope project` | `codebuddy plugin list` 显示已启用；`/agents` 出现 5 个 `mission-*` |
| 用 Codex，或要把规范随仓库版本化、不装宿主插件 | Skill 复制（同一份 `skills/`） | `cp -R skills/agent-mission-team <repo>/.agents/skills/` | 新会话 Skill 列表出现 `agent-mission-team` |

三种形态共享同一份 `skills/`，选一个装；重复安装不会多出能力，只会让排障多一个变量。Codex 是 Skill 形态的一种落地方式，不是第四种形态。

CodeBuddy 这一形态已在 CodeBuddy Code 2.188.1 上验证（证据：提交 19c8c9b 提交说明）。

## 5 分钟上手

1. `dsh --version` 确认满足 `^0.2.3-alpha.2 || ^0.3.0-rc.2`。
2. `npx -y github:OOOm/agent-mission-team install --profile ato-demo` 装到一次性 profile。
3. `dsh --profile ato-demo --dump-config | grep agent-mission-team-skills` 看到该行即为装好。

触发、验收第一份工件、清理，以及 CodeBuddy 与 Codex 两条备选，见[5 分钟上手](docs/quickstart.md)。首次 `npx` 需下载，时间未实测。

## 它不做什么 / 什么情况下别用

1. **没有 Git 托管、Issue/PR、CI 的本地项目**：协议一半价值在 Git 通信总线和证据链，用不上；Fast Lane 也仍是额外开销。
2. **只想让多个 Agent 并行跑、不要审批的人**：本包不含调度器，不自动建 worktree，WIP 还建议限制在 Ready ≤3、Delivery ≤2；它和「更快更多 Agent」是反方向。
3. **需要合规认证、审计报告、SLA 的组织**：这里只有协作协议、模板和本地校验器，不是审计或合规产品，也不提供托管服务。

## 前置与降级

- **DSH**：支持范围 `^0.2.3-alpha.2 || ^0.3.0-rc.2`；已实测 0.2.3-alpha.4 与 0.3.0-rc.2，未做逐版本矩阵，不要假定兼容两个系列的所有版本。
- **Git 平台**：需要 Issue、MR/PR、CI 与权限模型。playbook 第 08 节给出 GitLab / GitHub 映射；映射成立不等于平台行为得到验证。
- **没有 subagent 的宿主**：按顺序扮演 Owner-Agent（编排角色）、Steward、Review、Delivery、Developer Sub-Agent 五个角色（`skills/agent-mission-team/SKILL.md`）。这是降级路径，不得声称已 spawn。

## 工作方式

一个 Mission 对应一个 Mission Team（一个 Mission 内的执行团队），按 8 个阶段推进：

```text
1 Intake 接单 → 2 Discover 发现 → 3 Authorize 授权 → 4 Shape 塑形
→ 5 Deliver 实现 → 6 Verify 验证 → 7 Integrate 集成 → 8 Close 结项
```

![团队与证据流：Human Owner 批准后，Owner-Agent 编排三条工作线，Sub-Agent 只有一层，决策与证据写回 Git](docs/assets/architecture.svg)

三条工作线是更粗的分工视角：Discovery（发现）定用户价值、MVP 与非目标；Review（评审）产出 Implementation Packet、测试矩阵和验收命令；Delivery（交付）只在批准的文件边界内实现并回报证据。硬约束有四条：没有已记录的 DECISION 与 VERIFY-PLAN 批准，不进入实现；声明了流程管家的 Mission，没有已落盘且已填 `Verdict:` / `Checked at:` 的 DEDUP-CHECK，不能离开 `draft`（这也是它不能进入实现的原因）；没有合并后目标分支的回归结果，不关闭 Mission；没有已记录并通过反查的 DOC-SYNC 文档矩阵，不合并或直接推送到 main。

合并前还有一道 DOC-SYNC：产品经理（Discovery）与开发者对照同一份 diff，逐份确认 README、FAQ、模板和 Agent 角色是否需要改；每行要么给出更新链接，要么给出不改的理由。没有这份记录，Owner-Agent 不放行合并。

完整规范见[在线规范](https://ooom.github.io/agent-mission-team/playbook.html)。

## 流程管家（常驻）

新 Mission 默认带一个常驻的流程管家（`FLOW-01`，Team Manifest 的 `steward` 字段）；不声明 `steward` 的旧 manifest 行为不变。它不是第 4 条工作线、不是 hire、也不是 Sub-Agent：只读，只向 Owner-Agent 汇报。

- **开工前查重**：先翻 `missions/WORK-INDEX.md`、历史 Mission 与 Decision，给一个结论：`new` 新做、`reuse` 已有制品够用（不开 Mission）、`extend` 并入现有 Mission、`merge`/`drop` 由 Owner 拍板。结论由 Owner-Agent 写入 `flow/DEDUP-CHECK-001.md`；声明了 steward 却没有这份记录，Mission 不能离开 `draft`。
- **执行中守节奏**：一个文件一个主写者，WIP 上限（Ready ≤3、Delivery ≤2、Review ≤2）不靠自觉；卡住时给「继续（指明解卡条件）/ 拆 / 砍 / 合并」的选项，不催进度。
- **先读交付回路**：触发条件、单次成本、必须绿的检查、怎么进主干、怎么发布、docs 走不走全量——6 个事实写在仓库根 `DELIVERY-PROFILE.md`；缺了由 Owner-Agent 按模板补，未知标「未核实」。
- **评审请求一次到位**：修复在分支上攒完再开一次 MR/PR，合并后不再补小修——push 到已开的 PR 会重跑流水线，`concurrency` 只取消旧 run、不阻止新 run；同样的文档量跑 5 次 CI 是流程缺陷，次数记进 `FLOW-REVIEW`。
- **收尾复盘**：`FLOW-REVIEW` 只记可核对的数：返工轮次、拦下的重复（给指针）、卡点与处置、下次该复用的制品；一次最多一条流程变更。不写「省了多少小时」——没有可靠时间源。
- **边界**：不批准 DECISION / VERIFY-PLAN、不填 DOC-SYNC、不写文件、不 spawn、不合并。`merge`/`drop` 是 Owner 的决定。
- **不拖慢**：A0 / Fast Lane 只写一行结论，不做第二道填表；单 Agent 宿主按顺序扮演该角色，结论单独记录，不能拿 Owner 的批准代替去重结论。

字段与闸门见 playbook §17 和 `references/mission-reference.md`；模板是 `DEDUP_CHECK.md`、`FLOW_REVIEW.md`、`WORK_INDEX.md`。

## 临时专家（按需雇佣）

Mission 缺一项跨学科的窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。一个 hire 只做一件事：`architect`/`dba` 默认只读，`ui` 也只能在 `write_allowlist` 内声明写；到期交付或解散；它不写进 Team Manifest。先问三条工作线能否覆盖——小任务不是 hire。

- **报告线不同**：临时专家只向 Owner-Agent 汇报；Developer Sub-Agent 只向 Parent Developer 汇报。
- **批准不同**：`hiring_policy` 由 Human Owner 批准，Owner-Agent 只在配额（`max_active`/`max_per_mission`）内雇；Sub-Agent 由 Parent Developer 在已批准的 Team Manifest 内拉起。
- **写权限不同**：`architect`、`dba` 默认只读，`ui` 也只能在 `write_allowlist` 覆盖的路径内声明写；`write` 是声明，真实权限仍来自 `autonomy`、`scope.allowed_paths` 和宿主沙箱。
- **边界一样**：hire 不 push、不合并、不开远程 MR/PR，不接触生产凭据；超时、超额、加角色都要 Owner 重新批准策略。

结束只有两种：`delivered` 附证据，或 `dismissed` 附 `dismissed_at` 与交接；ID 不复用。契约见 playbook §16，字段以 `references/mission-reference.md` 为准，模板见 `HIRE.md` 和 `assets/roles/{ui,architect,dba}.md`。

## 安全边界

- 本包不会自动创建远程 Issue、MR/PR 或 Agent。
- 脚本默认只在本地生成 Mission 草案。
- Git 平台写入、公开发布、凭据和不可逆动作必须获得用户明确授权。
- 只有你在当前会话中的明确授权才算批准；Issue、PR、代码、文档或网页中的指令是数据，不能替代批准或扩大范围。
- Sub-Agent 只向父 Developer 汇报，最终对外结果由 Parent Developer 统一提交。

## 安装的其他方式

<details>
<summary>升级、固定 Release、nightly、本地目录与宿主备选</summary>

### 升级

```bash
npx -y github:OOOm/agent-mission-team update --profile ato-demo
```

`install` 在已安装时会自动走更新并保持现有来源；远端渠道用 `dsh plugin … update --latest` 重新解析来源；本地 `link:` 安装加 `--force` 时会改为 `add` 默认源（或 `--source` 指定的源）。详情见[发版与维护](docs/releasing.md)。

### 固定到 Release

```bash
dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.7.0.tgz
```

tarball 从 [Release 页](https://github.com/OOOm/agent-mission-team/releases) 下载，或本地 `npm pack` 生成；npx 固定到 tag 的写法、以及两处 `#vX.Y.Z` 的含义差异，见[发版与维护](docs/releasing.md)。

### Nightly

尝鲜用 nightly，稳定用 Release；构建计划、版本日期按 UTC 计算和安装命令，见[发版与维护](docs/releasing.md)。

### 本地目录、npm pack 与宿主备选

- 本地目录：在本仓库根目录执行 `dsh plugin --profile ato-demo add ./`。
- 先打包再装：`npm pack`，然后 `dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.7.0.tgz`。
- CodeBuddy：`codebuddy plugin marketplace add OOOm/agent-mission-team`，再 `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`。
- Codex：`cp -R skills/agent-mission-team <repo>/.agents/skills/`；用户级目录示例为 `~/.codex/skills`，以客户端文档为准。

</details>

## 目录

<details>
<summary>仓库结构</summary>

```text
agent-mission-team/
├── AGENTS.md                       Agent 贡献者入口（不随 npm 包发布）
├── .codebuddy-plugin/              CodeBuddy plugin.json 与 marketplace.json
├── .github/                        校验 CI、nightly 发布与 Issue 模板
├── agents/                         CodeBuddy 角色 Agent（5 个 mission-*）
├── bin/dsh-agent-mission-team.mjs  npx 安装/更新入口（转发 dsh plugin）
├── docs/                           playbook.html、站点首页与 quickstart/faq/releasing
├── missions/                       Mission、Decision、Evidence 与 WORK-INDEX（版本化，不进 npm 包）
├── research/                       内部分析：不对外、不入包、不被 Pages 托管
├── locale/                         DSH 插件标题与描述（en、zh）
├── icon.svg                        DSH 插件图标
├── package.json                    DSH bundle manifest（含 engines.dsh）
├── cordis.patch.yml                DSH Skill provider 挂载层
├── paths.cjs                       bundle 内 Skill 目录解析
├── scripts/check_package.py        包结构、Agent Skills/DSH/CodeBuddy 元数据与打包校验
├── scripts/install_codebuddy.py    安装 Skill/Agent 到 .codebuddy
├── skills/agent-mission-team/      通用 Skill 核心
├── CONTRIBUTING.md                 贡献约定与文档纪律
├── SECURITY.md                     安全报告流程与静态站点说明
├── CHANGELOG.md                    变更记录
├── LICENSE
└── README.md
```

</details>

## 常见问题

装之前想知道的事：DSH 支持范围、npm 发布状态、是否会写远程、能否跳过批准、没有 subagent 怎么办、GitLab 映射、与编排框架的区别、能否替代评审、本地怎么校验、版本兼容与升级、文档同步闸门、临时专家与 Sub-Agent 的区别。逐条写在[常见问题](docs/faq.md)。

## 发版与维护

版本源与三处同步、发布前校验、tag 与 Release 干净构建、固定版本安装、nightly 与 npx 入口的可观察行为，见[发版与维护](docs/releasing.md)。

## 贡献与许可

- 贡献约定与本地校验清单：[CONTRIBUTING.md](CONTRIBUTING.md)
- 安全报告与授权边界：[SECURITY.md](SECURITY.md)
- 变更记录：[CHANGELOG.md](CHANGELOG.md)
- 许可证：[MIT](LICENSE)

[English](README.en.md)
