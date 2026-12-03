# IMPLEMENTATION-PACKET-001 — Git 平台团队编排与审计强化 Phase 0/1

- Mission: `ATO-2026-009`｜Lane: Review（REV-07）｜基线: `main@9c420fe`｜语言: zh-CN
- 输入: Issue #1、`missions/ATO-2026-009/mission.json`（A0，已批准）、Human Owner 已确认方向（目标 / Phase 0-1 边界 / 审计主记录 / 状态权威 / 审批阈值）
- 本包性质: 只写协议、模板、规范。不含实现代码、API 自动化、脚本、CI 改动。
- 交付物: 7 个文件（6 个新增 + 1 个扩写）+ 本 Mission 目录。允许路径见 §0.2。
- 已核实的环境事实: `scripts/check_package.py` **完全不读 `.github/`**（全文件无 `ISSUE_TEMPLATE` / `.github` 引用）；`package.json` 的 `files` 字段**不含 `.github/`**，故新增模板不影响 `npm pack`。因此本 Mission **不需要**改 `check_package.py`，也不触发 `BLOCKED`。

## 0. 决策与边界

### 0.1 本包已锁定的协议决策

| ID | 决策 | 理由 | 被否掉的替代方案 |
|---|---|---|---|
| D-01 | **状态只有一个写者**：只有 Owner-Agent 改 Project `Status`；其他角色只能产出「推动状态变化的工件/评论」 | 多人写同一状态 = 状态漂移，审计时无法定位责任 | 各 lane 自改自己那一段状态 |
| D-02 | **`Blocked` 不是状态**，用 `[TYPE=BLOCKED]` 评论 + stale 视图表达 | 状态机多一个值会分裂「In Progress 停滞」与「Blocked」两种真相 | 在 Status 里加 `Blocked` 第 8 个值 |
| D-03 | **Issue 模板不写 `labels:`**（保持 `labels: []`） | 远端 label 尚不存在（Phase 0 禁止创建）。表单引用不存在的 label 会静默失效，造成「有的仓库打上了、有的没打上」的假一致 | 在模板里预置 `type/feature` 等默认 label |
| D-04 | **`.github` 模板用中文，协议 token 与 YAML 字段 id 保持英文**；`git-workflow.md` 全篇英文 | 对象是中文团队读者；token 是机器检索面，翻译即断链 | 全英文模板（读者负担）/ token 中文化（grep 断链） |
| D-05 | **`MISSION-EVIDENCE` 注册为事件类型**（写入 `git-workflow.md` Types 行） | 「关闭 Issue 前的证据摘要」与普通 `EVIDENCE` 的责任人、时机、位置都不同，合并成一个类型会让审计无法区分「交付证据」与「Mission 收口证据」 | 复用 `[TYPE=EVIDENCE][SCOPE=MISSION-CLOSE]` |
| D-06 | **Milestone = 交付批次，不是 Mission** | 一个批次可含多个 Mission，一个 Mission 也可跨批次；按 Mission 建 Milestone 会让 Milestone 退化成「别名」 | 一 Mission 一 Milestone |
| D-07 | **`labels.yml` 是源清单，不是自动导入文件**；Phase 0 只交付清单 | GitHub 无原生 `labels.yml` 语义；Phase 2 才写同步脚本 | 引入第三方 label-sync Action（新依赖） |
| D-08 | **`docs/playbook.html` 的协议词表将比 `git-workflow.md` 滞后一行**：`docs/` 不在本 Mission `allowed_paths` 内 | 见 §11.2 R-01。不静默漂移：记 known gap，交 DOC-SYNC 与后续 Mission 处理 | 扩 scope 改 playbook（需 A2 重新批准） |

D-05 与 D-08 是一对代价：要么 token 断链，要么文档滞后一行。本包选择「token 正确 + 滞后登记」，因为审计检索正确性优先于文档一致性。

### 0.2 允许改动的文件（`git diff --name-only main...HEAD` 必须恰好是这 7 个 = 1 个扩写 + 6 个新增）

| # | 文件 | 动作 | 说明 |
|---|---|---|---|
| 1 | `skills/agent-mission-team/references/git-workflow.md` | 扩写（57 行 → 约 400 行） | 唯一改动的协议文件，保持英文 |
| 2 | `.github/ISSUE_TEMPLATE/mission.yml` | 补全（4 个 textarea → 12 个字段） | 保留既有 4 个字段意图 |
| 3 | `.github/ISSUE_TEMPLATE/task.yml` | 新增 | |
| 4 | `.github/ISSUE_TEMPLATE/decision.yml` | 新增 | |
| 5 | `.github/ISSUE_TEMPLATE/hire.yml` | 新增 | |
| 6 | `.github/PULL_REQUEST_TEMPLATE.md` | 新增 | |
| 7 | `.github/labels.yml` | 新增 | 源清单，不是自动导入 |

+ `missions/ATO-2026-009/`（被 `.gitignore` 忽略，不入库）。

### 0.3 非目标（本包明确不覆盖）

1. 不创建远程 label / Project / Milestone / Issue（无 token 动作，Phase 2 单独审批）。
2. 不写 `audit` 脚本、`digest` 脚本、label 同步脚本、事件存储。
3. 不改 `mission.schema.json`、`validate_mission.py`、`check_package.py`、`package.json`、`docs/`、`README*`、`locale/`。
4. 不引入签名 tag、hash 链（Phase 3）。
5. 不设「自动 merge / 自动关闭」；A3 动作永远保留人类审批。

## 1. 对象映射

### 1.1 六个对象，各管一件事

| 概念 | 载体 | 权威性 | 绝不能承载 |
|---|---|---|---|
| Mission | Epic Issue + sub-issues | 范围与验收的权威 | 状态（状态在 Project） |
| 状态 | Project `Status` 字段 | 进度的唯一权威 | 分类（分类在 label） |
| 交付批次 | Milestone | 交付边界的权威 | 单个 Mission 的身份 |
| 分类 | Label（5 轴） | 检索与分组的权威 | 状态、进度 |
| 决策记录 | Issue 评论（`[TYPE=DECISION]`）+ 可选 Discussion | 「为什么这么选」的权威 | 代码证据 |
| 交付证据 | Pull Request | 「做了什么、验证了什么」的权威 | 决策理由 |

**核心规则**：一个对象只回答一个问题。任何对象承载第二种职责时，审计就要开始猜——这正是当前「动作不可追溯」的根因。

**审计主记录 = Issue 评论 + PR。** `missions/` 是本地工作区（`.gitignore` 已忽略），不强制入库；因此凡是决定审计结论的内容——commit SHA、CI 链接、Review 结论、Decision 批复原文——必须**摘抄进评论**。留在本地文件里的东西，审计者看不见。

### 1.2 GitHub / GitLab 对照

| 能力 | GitHub | GitLab | 备注 |
|---|---|---|---|
| Mission 层级 | Epic Issue + **sub-issues** | Epic（Premium+）或父 Issue + 子 Issue | 见 §1.3 降级路径 |
| 任务 | Sub-issue（用 `task.yml`） | 子 Issue（用 `task.yml`） | |
| 状态 | Project（v2）单选项 `Status` | Issue 标签 `~status::*` 或 Board 列表 | GitLab 侧只有 label 可用时，**状态 label 是唯一例外**，需在 `git-workflow.md` 标注 |
| 交付批次 | Milestone | Milestone | 语义相同 |
| 分类 | Labels（`type/x` 等） | Scoped labels（`type::x`） | GitHub 用 `/`，GitLab 用 `::` |
| 决策记录 | Issue 评论 + Discussions（可选） | Issue 评论 + Threads | 主记录永远是 Issue 评论 |
| 交付证据 | Pull Request | Merge Request | |
| 审计视图 | Projects 视图 + Issue 检索 | Boards + Issue 检索 | |
| CI | GitHub Actions | GitLab CI/CD | |
| 权限 | Rulesets / CODEOWNERS | Protected Branches / CODEOWNERS | |

### 1.3 降级路径（必须写进 `git-workflow.md`）

- **GitHub sub-issues 不可用**（fork、旧版、跨仓库）：用 Issue 正文的 task list（`- [ ] #123`）建立父子关系；两者都能被 API 读取，但 task list 不会出现在 sub-issue 面板。
- **GitLab 无 Epic**（Free）：父 Issue + 子 Issue + 同一 Milestone；`Mission` 用 `type::mission` 前缀或 `[MISSION=<id>]` 评论头标识。
- **没有 Project**（GitHub Free 单仓库仍可用 Projects，但组织策略可能禁用）：状态退回 Issue 上的 `status/x` label——此时必须在 Mission Issue 里显式声明「本仓库用 label 承载状态」，否则审计规则失效。

## 2. 状态机

### 2.1 七个状态

`Triage → Discovery → Ready → In Progress → Review → Verify → Done`

| 状态 | 进入条件 | 唯一推进者 | 必须留下的工件/评论 | 停滞信号（建议值） |
|---|---|---|---|---|
| `Triage` | Issue 被创建或模板提交 | Owner-Agent | `[TYPE=ACK]`：判定是 Mission / Task / 重复 / 不做，并指名下一个状态 | >3 天无评论 |
| `Discovery` | 判定为 Mission，DISC 接手 | Owner-Agent（依据 DISC 产出） | `[TYPE=PRODUCT-BRIEF]`：用户、价值、MVP、非目标、不做的替代方案 | >7 天无评论 |
| `Ready` | Manifest 已批准 + `DECISION` 已 ACCEPT + `VERIFY-PLAN` 已 APPROVE 且 `May implementation start: yes` | Owner-Agent（依据 REV 的 VERIFY-PLAN） | `[TYPE=PACKET-READY]`：Packet 链接 + Decision ID + 验收命令 | >7 天无 ASSIGN |
| `In Progress` | 已 `[TYPE=ASSIGN]` 到具体 Agent，分支已建 | Owner-Agent（依据 DEV 的首个 `[TYPE=IMPLEMENTATION]`） | `[TYPE=IMPLEMENTATION]`：分支名 + 首个 commit + 计划改动文件 | >5 天无评论 |
| `Review` | PR 已开，`[TYPE=RESULT]` 已贴 | Owner-Agent（依据 PR 打开事件） | `[TYPE=RESULT]` + PR 链接 + 自检命令与退出码 | >3 天无 REVIEW |
| `Verify` | Review 给 `APPROVE` | Owner-Agent（依据 REVIEW 结论） | `[TYPE=REVIEW]`（APPROVE/REVISE/REJECT）+ CI 链接 | >2 天无 merge |
| `Done` | 已合并 + 合并后回归通过 + `MISSION-EVIDENCE` 已回贴 | Owner-Agent（依据证据完整性） | `[TYPE=MISSION-EVIDENCE]`（§7.4） | — |

**回退边**：`Review → In Progress`（REVISE）；`Verify → In Progress`（合并后回归失败）；`Done → ` 不允许——Done 之后发现问题，开新 Issue 并引用原 Mission，不改历史状态。

**`Blocked` 的处理**（D-02）：保持当前状态不动，回贴 `[TYPE=BLOCKED]`，写清「被什么挡住、谁能解、什么时候再看」。若阻塞原因是等人决策，同时打 `decision/needed` 并开 Decision Brief。stale 视图把「In Progress 超过 5 天且最后一条是 BLOCKED」单列。

### 2.2 Definition of Ready（进入 `Ready` 的门）

1. Manifest 已批准：A0/A1 自动、A2 需 Review、A3 需 Human Owner 逐次批准。
2. 至少一条 `DECISION` 记录为 `ACCEPT`，且写明被否掉的替代方案。
3. `VERIFY-PLAN` 的 `Result: APPROVE` 且 `May implementation start: yes`。
4. Packet 里每条验收都能被执行：命令、期望输出、可执行环境。
5. `allowed_paths` / `forbidden_paths` 已填，且不存在「待定」条目。
6. 目标 Milestone 已指定；Reviewer（REV id）已指定。
7. 没有未决的 `decision/needed`。

### 2.3 Definition of Done（`Done` 的门）

1. PR 已合并，合并后主分支回归通过（不是只看 PR 检查）。
2. 最终补丁上有 Review 的 `APPROVE`，且批准人 ≠ 作者。
3. `EVIDENCE` 含：commit SHA、命令 + 退出码、CI 链接、残余风险。
4. `MISSION-EVIDENCE` 已回贴到 Mission Issue（§7.4），含证据摘要与 commit/PR/CI 链接。
5. 未完成的后续工作已转成新 Issue（不是「以后再说」）。
6. Project `Status=Done`，`Target milestone` 已填，Issue 已关闭。
7. 分支已删或标注保留原因；无孤儿 commit。

### 2.4 与八阶段生命周期（`operating-model.md`）的关系

两者**不是同义词**，不要互相改写：

| 生命周期阶段 | 对应状态 | 说明 |
|---|---|---|
| 1 Intake | `Triage` | |
| 2 Discover | `Discovery` | |
| 3 Authorize | `Ready`（前半） | 批准发生在进入 Ready 之前 |
| 4 Shape | `Ready`（后半） | Packet + VERIFY-PLAN 完成才进 Ready |
| 5 Deliver | `In Progress` | |
| 6 Verify | `Review` + `Verify`（前半） | |
| 7 Integrate | `Verify`（后半） | merge、DOC-SYNC、合并后回归 |
| 8 Close | `Done` | |

生命周期是**流程叙事**，状态机是**看板字段**。8 ≠ 7，禁止在校验或文档里把两者数量对齐。

## 3. Label 体系

### 3.1 五轴

| 轴 | 标签 | 颜色 | 描述 | 何时打 / 何时摘 |
|---|---|---|---|---|
| `type/` | `type/feature` | `5C2D91` | 新能力或协议扩展 | Issue 创建时定，生命周期内不变 |
| | `type/bugfix` | `5C2D91` | 修复错误行为 | 同上 |
| | `type/security` | `5C2D91` | 安全相关改动 | 同上；必然同时是 `risk/high` 或更高 |
| | `type/refactor` | `5C2D91` | 不改变行为的重构 | 同上 |
| | `type/research` | `5C2D91` | 调研、产出是结论不是代码 | 同上 |
| | `type/release` | `5C2D91` | 版本发布、打包、对外可见动作 | 同上；必然 A3 |
| `lane/` | `lane/discovery` | `1D76DB` | 需求、价值、非目标 | 当前工作线；换线时替换 |
| | `lane/review` | `1D76DB` | Packet、威胁模型、验收 | 同上 |
| | `lane/delivery` | `1D76DB` | 实现、测试、证据 | 同上 |
| | `lane/specialist` | `1D76DB` | 临时专家（hire）在岗期间的交付 | 只在 hire 在岗期间存在 |
| `risk/` | `risk/low` | `2E7D32` | 可逆、局部、有测试覆盖 | 创建时定；升级要记录理由 |
| | `risk/medium` | `E4A11B` | 跨模块或需迁移 | 同上 |
| | `risk/high` | `D64545` | 安全、数据、对外行为 | 同上；Human Owner 必须介入 |
| | `risk/critical` | `8B0000` | 不可逆：发布、删数据、改权限、改历史 | 同上；A3，逐次批准 |
| `hire/` | `hire/ui` | `795548` | 临时 UI 专家在岗 | hire 关闭（delivered/dismissed）即摘 |
| | `hire/architect` | `795548` | 临时架构专家在岗 | 同上 |
| | `hire/dba` | `795548` | 临时数据库专家在岗 | 同上 |
| `decision/` | `decision/needed` | `FBCA04` | 等待人类决策，未闭环 | Decision Brief 回贴 `[TYPE=DECISION]` 后摘 |
| | `decision/approved` | `0E8A16` | 已批准，可继续 | 决策落地后摘，或随 Issue 关闭 |
| | `decision/rejected` | `B60205` | 已否决，不再推进 | 保留到 Issue 关闭（否决理由要可查） |

### 3.2 规则（写进 `git-workflow.md` 的 `## Labels`）

1. **状态不进 label**（GitHub 侧）。任何 `status/…`、`s/…`、`Status: …` 形式的 label 都是违规；迁移时删除。理由：状态已被 Project 承载，双写必然漂移（D-01/D-02）。唯一例外是 GitLab 无 Project 能力时的 `status::*` 降级，且必须在 Mission Issue 里显式声明（§1.3）。
2. **每轴每个 Issue 至多一个值**。`type/` 必须恰好一个；`lane/` 恰好一个；`risk/` 恰好一个；`hire/` 只在专家在岗期间最多一个；`decision/` 同一时刻最多一个未闭环值。
3. **label 是分类，不是权限**。有 `risk/high` 不等于已批准。
4. **新增值 = 协议变更**，需要 Mission + Decision，不能随手建。
5. 标签名**全小写、斜杠分轴、不超过 50 字符**；颜色只作轴/热度提示，不承载语义。
6. 仓库若已有历史 label，**先 `gh label list` 对照**，同名不同义的一律改名而不是复用。

### 3.3 `labels.yml`（完整内容，D-07 的源清单）

```yaml
# labels.yml — Agent Mission Team 标签源清单（5 轴）
#
# 这不是自动导入文件：GitHub 没有 labels.yml 原生语义。
# 本文件是单一事实来源，Phase 2 由脚本或 `gh label create` 逐条创建。
# 字段：name（必填，<=50）、color（6 位 hex，不带 #）、description（<=100）
#
# 规则：状态不进 label；每轴每个 Issue 至多一个值；新增值 = 协议变更。

- name: type/feature
  color: "5C2D91"
  description: 新能力或协议扩展
- name: type/bugfix
  color: "5C2D91"
  description: 修复错误行为
- name: type/security
  color: "5C2D91"
  description: 安全相关改动，risk 至少 high
- name: type/refactor
  color: "5C2D91"
  description: 不改变行为的重构
- name: type/research
  color: "5C2D91"
  description: 调研，产出是结论不是代码
- name: type/release
  color: "5C2D91"
  description: 版本发布或对外可见动作，A3

- name: lane/discovery
  color: "1D76DB"
  description: 需求、价值、非目标
- name: lane/review
  color: "1D76DB"
  description: Packet、威胁模型、验收
- name: lane/delivery
  color: "1D76DB"
  description: 实现、测试、证据
- name: lane/specialist
  color: "1D76DB"
  description: 临时专家在岗期间的交付

- name: risk/low
  color: "2E7D32"
  description: 可逆、局部、有测试覆盖
- name: risk/medium
  color: "E4A11B"
  description: 跨模块或需要迁移
- name: risk/high
  color: "D64545"
  description: 安全、数据或对外行为，需人工介入
- name: risk/critical
  color: "8B0000"
  description: 不可逆动作，A3 逐次批准

- name: hire/ui
  color: "795548"
  description: 临时 UI 专家在岗
- name: hire/architect
  color: "795548"
  description: 临时架构专家在岗
- name: hire/dba
  color: "795548"
  description: 临时数据库专家在岗

- name: decision/needed
  color: "FBCA04"
  description: 等待人类决策，未闭环
- name: decision/approved
  color: "0E8A16"
  description: 已批准，可继续
- name: decision/rejected
  color: "B60205"
  description: 已否决，不再推进
```

## 4. Milestone 规范

### 4.1 定义

- **Milestone = 交付批次**：一组「一起交付才有意义」的 Issue 集合（D-06）。
- 一个 Milestone 可以含多个 Mission；一个 Mission 只在跨批次时拆成多个 Milestone（极少见，需要记录理由）。
- Project 的 `Target milestone` 字段与 Issue 的 Milestone **同源**：Project 字段只是把 Issue 的 Milestone 显示出来，不另行维护。

### 4.2 命名

```text
<批次号> <一句话>
M0 协议与模板
M1 客户端接入
v0.6.0
```

- 批次号 `M<数字>` 递增，不复用；版本号批次直接用版本号。
- 禁止：`Mission ATO-2026-009`、`Q1`、`Sprint 3`（时间盒不是交付边界）、`TODO`。

### 4.3 创建与关闭

- **创建**：由 Human Owner 或 Owner-Agent 在**批次开始前**创建，写清「退出条件」（exit criteria）——不是「包含哪些 Issue」。
- **关闭条件**（三条全满足）：该 Milestone 下无 open Issue；每个 closed Issue 都有 `MISSION-EVIDENCE` 或明确「不做」的理由；退出条件逐条核对通过。
- **永不删除** Milestone：删掉就丢失「当时承诺交付什么」的证据。作废用改名 `M<号> [作废] <原因>` + 关闭。
- `due date` 只在有真实外部截止时设置；没有就留空，不要用虚构日期驱动节奏。

### 4.4 与 Issue 的关系

- Mission Issue 必须挂 `Target milestone`（Project 字段与 Issue Milestone 同时填）。
- Task Issue 继承父 Mission 的 Milestone；不同则必须在 Task 里写明理由。
- Milestone 变更 = 范围决策，需要 `[TYPE=DECISION]` 记录，不允许静默拖期。

## 5. Project 字段与视图

### 5.1 字段

| 字段 | 类型 | 取值 | 谁维护 | 用途 |
|---|---|---|---|---|
| `Status` | 内置单选项 | `Triage` / `Discovery` / `Ready` / `In Progress` / `Review` / `Verify` / `Done` | **仅 Owner-Agent** | 唯一进度权威（D-01） |
| `Lane` | 单选项 | `discovery` / `review` / `delivery` / `specialist` | Owner-Agent | 当前工作线，与 `lane/` 标签同源 |
| `Mission` | 单行文本 | Mission ID（`ATO-YYYY-NNN`） | Owner-Agent | 把子任务聚到 Mission；允许为空（尚在 Triage） |
| `Owner` | 单行文本 | Agent ID（`ORCH-01` / `DEV-05` / `REV-07`） | Owner-Agent | 当前责任人，不是「创建人」 |
| `Risk` | 单选项 | `low` / `medium` / `high` / `critical` | Owner-Agent | 与 `risk/` 标签同源，用于筛选需人工介入的项 |
| `Human-touch` | 数字 | `0`–`3` | Owner-Agent | 该 Issue 已消耗的人类决策次数；`>=3` 触发复核 |
| `Target milestone` | 内置 | Milestone 名 | Owner-Agent | 交付批次（§4） |

`Human-touch` 的计法：人类回答一次 Decision Brief = 1；人类批准一次 A3 = 1；人类确认 Mission 方向 = 1。超过 3 说明任务切得太碎或决策没下沉，要停下来合并问题。

### 5.2 视图（建议 6 个，Phase 0 只写建议，不创建）

| 视图名 | 类型 | 过滤/分组 | 回答的问题 |
|---|---|---|---|
| `Board` | Board | 按 `Status` 分列 | 现在卡在哪 |
| `Missions` | Table | 按 `Mission` 分组，隐藏空值 | 每个 Mission 还剩什么 |
| `Needs human` | Table | `Status != Done` 且（`Risk` in high/critical 或 `Human-touch >= 1`） | 需要人类做什么 |
| `Audit` | Table | `Status = Done` 且无 `MISSION-EVIDENCE` 评论 | 哪些「完成」其实没证据 |
| `Stale` | Table | `In Progress` 且 5 天无更新；`Review` 且 3 天无 REVIEW | 谁停了 |
| `Batch` | Roadmap | 按 `Target milestone` | 这批什么时候能交 |

`Audit` 视图是 Phase 2 `audit` 脚本的雏形：先把人肉规则跑顺，再自动化。

### 5.3 建立顺序（人工，Phase 0 不做）

labels → Project 字段 → 视图 → Milestone → 第一个 Mission Issue。顺序反了会出现「模板填了但视图是空的」。

## 6. Decision Brief

### 6.1 触发条件（满足任一即必须写）

1. 方案有 ≥2 个都说得通的选项，选错代价高。
2. 动作不可逆（发布、删数据、改权限、改历史、对外可见）。
3. 范围变更：新增 `allowed_paths`、新增角色、超出 timebox。
4. 风险升级到 `high` / `critical`。
5. 连续两轮 Review `REVISE` 且原因相同（说明不是实现问题，是决策没定）。

**不触发**：实现细节、命名、测试组织、文档措辞——这些是 Agent 的职权，写成 Decision 是浪费人类注意力。

### 6.2 模板全文（协议形态，英文；字段名即协议 token）

```text
[MISSION=<id>][TEAM=<team>][TYPE=DECISION][AGENT=<drafter-id>]
Drafted by: <drafter-id> (never the approver)
Decision: <one line: what must be decided>
Issue / PR: <url or #n>
Options:
  A. <option> — cost: <cost>, risk: <risk>
  B. <option> — cost: <cost>, risk: <risk>
  (default) do nothing — cost: <cost>
Evidence: <links, commands, data; no evidence = opinion>
Recommendation: <option A | B | none>
Confidence: high | medium | low (<reason for the level>)
Reversibility: reversible | costly | irreversible
Human action: <one sentence; what the human must do>
Deadline: <ISO-8601 with offset>
On timeout: <default option; must be "do nothing" unless irreversible>
Affects: <paths / issues / milestones>
```

中文对应（给起草人看，不写进协议文件）：

| 字段 | 要求 |
|---|---|
| 要决定什么 | 一句话，能用「是/否/选 A」回答 |
| 选项 | ≥2 个，每个都写代价；必含「不做」 |
| 证据 | 链接、命令输出、数据；没有证据的推荐视为意见 |
| 推荐 | 一个选项，不写「都可以」 |
| 置信度 | `high` / `medium` / `low` + 一句为什么 |
| 可逆性 | 决定护栏强度：`irreversible` 必须人工、必须冻结超时 |
| 人类动作 | 一行；人类不该需要读完全文才能执行 |
| 截止 | 带时区的 ISO-8601；默认 24 小时 |
| 到期默认 | 必须是「不做」，除非 `irreversible` |

### 6.3 护栏（硬规则）

1. **起草人 ≠ 批准人**。Owner-Agent 起草，Human Owner 批准；Owner-Agent 不得批准自己的推荐，也不得把「默认选项」设成自己想做的那个。
2. **高风险与 A3 只能人工**。`risk/high`、`risk/critical`、任何 A3 动作，批准人必须是 `human-owner`；Review 只能给技术意见。
3. **每日上限 2 份**。同一 Mission 每天最多 2 份 Decision Brief；超出的合并成一份或降级为 Discovery 内部判断并记录「为什么不需要人类」。
4. **超时默认安全**：到期无人回复按「不做」执行；`irreversible` 到期**冻结**（保持现状 + 继续 `decision/needed`），不允许默认放行。
5. **一份一个决策**。多决策拆开，否则批复无法归因。
6. **不可口头批准**。聊天里的「可以」不算，必须落成 §6.4 的批复行。

### 6.4 批复格式与记录

人类回复（Issue 评论，一行即可）：

```text
DECISION: DECISION-002 — ACCEPT A (条件: 先补 CI)
DECISION: DECISION-003 — REJECT (理由: 范围太大)
DECISION: DECISION-004 — DEFER 到 M1
```

记录方式：

1. Owner-Agent 把批复**原文**回贴为 `[TYPE=DECISION]` 评论，附 `approval_ref` = 批复评论链接。
2. Project `Status` 推进；`decision/needed` 摘除，`decision/approved` 或 `decision/rejected` 打上。
3. `Human-touch` +1。
4. 决策落地进 `missions/<id>/decisions/DECISION-00x.md`（本地），并在 Evidence 里引用 ID。

## 7. 审计模型

### 7.1 每个动作五问

任何一条可审计的动作，必须能回答：

| 问 | 字段 | 反例 |
|---|---|---|
| 谁做的 | `actor` | 「团队决定」 |
| 什么时候 | `timestamp` | 「上周」 |
| 为什么 | `input_ref` / `approval_ref` | 直接交付，无原因 |
| 做了什么 | `action` + `output_ref` | 「改了一下」 |
| 证据在哪 | `evidence_ref` | 「跑过了」 |

五问缺一，这个动作在审计里就不存在。

### 7.2 事件 schema

事件不是新数据库：Phase 0/1 的事件就是**评论头 + 固定字段**。同一 schema 保证 Phase 2 能直接解析。

| 字段 | 类型 | 必填 | 来源 | 说明 |
|---|---|---|---|---|
| `event_id` | string | 是 | `<mission>-E<三位序号>` | 同一 Mission 内唯一、单调递增 |
| `timestamp` | string | 是 | ISO-8601 带时区 | 评论时间即时间戳，不手填 |
| `mission` | string | 是 | `ATO-YYYY-NNN` | |
| `task` | string or null | 否 | Issue # / `TASK-00x` | Mission 级事件为 null |
| `actor` | string | 是 | Agent ID 或 `human-owner` | 不接受「team」 |
| `action` | string | 是 | §7.3 词表 | 大写连字符 |
| `input_ref` | string or null | 否 | 链接 / `DECISION-00x` / commit | 触发这个动作的依据 |
| `output_ref` | string or null | 否 | 链接 / commit / 分支 | 产出了什么 |
| `evidence_ref` | string or null | 否 | 命令输出 / CI / PR | 怎么验证的 |
| `approval_ref` | string or null | 否 | 批复评论链接 / `OWNER-APPROVAL` | 谁批的 |
| `result` | string | 是 | `success` / `failed` / `blocked` / `rejected` | 结局 |
| `prev_hash` | string | 否 | Phase 3 保留 | 本期不实现，不要预先写入 |

`prev_hash` 只作为**预留字段**写进 schema 表，禁止现在编造值——否则 Phase 3 的链会被污染。

### 7.3 必须留证的动作

| 动作 | 事件类型 | 最低证据 |
|---|---|---|
| 派活 | `ASSIGN` | 任务、owner、allowed_paths、验收命令 |
| 接活 | `ACK` | 认同范围 + 首个动作 |
| 开工 | `IMPLEMENTATION` | 分支名 + 首个 commit + 计划改动文件 |
| 被阻塞 | `BLOCKED` | 挡在什么上、谁能解、下次检查时间 |
| 交付 | `RESULT` | commit、命令 + 退出码、CI |
| 评审 | `REVIEW` | APPROVE/REVISE/REJECT + 抽检项 |
| 决策 | `DECISION` | 选项、推荐、批复原文、`approval_ref` |
| 合并 | `MERGE` | merge commit、CI、Review 链接、DOC-SYNC 行 |
| 雇人/解雇 | `HIRE` | HIRE 简报、timebox、验收、evidence 或 dismissed_at |
| 收口 | `MISSION-EVIDENCE` | §7.4 全文 |

**不需要留证的**：读文件、跑只读命令、内部思考。留证的门槛是「改变了外部可见状态」。

### 7.4 `MISSION-EVIDENCE` 评论模板（关闭 Issue 前必须回贴）

```text
[MISSION=<id>][TEAM=<team>][TYPE=MISSION-EVIDENCE][AGENT=<owner-agent-id>]
Mission: ATO-YYYY-NNN
Issue: #<n>
Result: Done | Partially done | Abandoned
Commits: <first>..<last>
PR: <url>
CI: <run url> (<job> = success)
Review: <REV id> APPROVE — <comment url>
Decisions: <DECISION-00x: ACCEPT|REJECT|DEFER>, ...
Evidence: <EVIDENCE-00x path or PR summary url>
Scope: <n> files, all inside allowed_paths
Human touches: <n> (<what they were>)
Residual risk: <what is still risky>
Deferred: <follow-up issues or "none">
Audit checklist: <n>/6 (see git-workflow.md §Audit checklist)
```

硬要求：

- `Result` 不能是空的；部分完成也要写清剩余项去了哪个 Issue。
- `Commits` 与 `PR` 至少一个有；`CI` 与 `Review` 必须有。
- `Audit checklist` 的数要和 §7.5 的实跑结果一致，不能凭记忆填。
- 这条评论是**关闭 Issue 的前置条件**，不是「合并后可选」。

### 7.5 审计检查清单（6 项，每次关闭 / 合并 / 雇人时跑）

| # | 检查 | 命令/动作 | 违规判据 |
|---|---|---|---|
| A1 | 关闭有证据 | 看 Issue 最后一条评论 | 不是 `MISSION-EVIDENCE`；缺 commit/PR/CI 任一；含「待补」 |
| A2 | 合并可回溯 | `gh pr view <n> --json reviews,statusCheckRollup` | 无 APPROVE、CI 未过、无 Decision ID、合并人 = 作者 |
| A3 | hire 五件套齐全 | 对照 `mission.json` 的 `hires[]` 与 HIRE 简报 | `delivered` 无 `evidence`；超 timebox 无 DECISION；`dismissed` 无 `dismissed_at` |
| A4 | 无孤儿分支/commit | `git branch -r --no-merged main`；`git log main..<branch>` | 分支或 commit 无法映射到任何 Issue |
| A5 | 状态一致 | Project 里 `Status=Done` 的项 | Issue 仍 open，或无证据评论，或 Milestone 为空 |
| A6 | 无自批 | 比对各评论的 `AGENT=` 与 `DRAFTER=` | 批准人 = 起草人；A3 的批准人 ≠ `human-owner` |

A5 是 `Audit` 视图的过滤器，A4 现在只能手工跑——这两项最容易长期漂移，Phase 2 优先自动化。

## 8. 模板全文（5 份可直接落盘的内容）

### 8.0 通用约束（五份都要满足）

1. GitHub Issue Forms 合法：顶层只允许 `name`/`description`/`title`/`labels`/`body`；`body[]` 的 `type` 只能是 `markdown`/`input`/`textarea`/`dropdown`/`checkboxes`。
2. `id` 全小写 ASCII，`^[a-z][a-z0-9_]*$`，同文件内唯一（GitHub 要求 `[A-Za-z0-9_-]+`，本包收窄到更严的自检规则）。
3. 不写 `labels:` 值（D-03）；不写 `projects:`（Issue Forms 对 Project 的支持随组织策略变化，Phase 2 再评估）——都靠 Owner-Agent 创建后补齐。
4. 不写「自动 merge / 自动关闭」这类措辞（§10.3 会 grep）。
5. `title` 前缀保持 `[Mission] ` / `[Task] ` / `[Decision] ` / `[Hire] `，便于检索与脚本。

### 8.1 `.github/ISSUE_TEMPLATE/mission.yml`（补全，保留原 4 个字段的意图）

```yaml
name: Mission 提案
description: 提出一个新的 Mission（Agent Mission Team 协议），由 Owner-Agent 分诊。
title: "[Mission] "
labels: []
body:
  - type: markdown
    attributes:
      value: |
        协议 token 保持英文：`Mission` / `Decision` / `Packet` / `Evidence`。

        提交后由 Owner-Agent 补齐三件事：Project 字段（`Status`、`Lane`、`Mission`、`Owner`、`Risk`、`Human-touch`、`Target milestone`）；`type/`、`lane/`、`risk/` 三个轴的标签；一条 `[TYPE=ASSIGN]` 或 `[TYPE=ACK]` 评论。

        本表单、Manifest、Packet 三处必须说同一件事；不一致时以已批准版本为准，并立即回贴修正。

  - type: input
    id: mission_id
    attributes:
      label: Mission ID
      description: 格式 `ATO-<年>-<三位序号>`，全局唯一，永不复用。
      placeholder: ATO-2026-009
    validations:
      required: true

  - type: textarea
    id: objective
    attributes:
      label: 目标
      description: 要产出什么结果？一句话、可验收，不写实现方案。
      placeholder: 让每个 Agent 动作可追溯；人类只保留三类决策。
    validations:
      required: true

  - type: textarea
    id: scope
    attributes:
      label: 范围与非目标
      description: 做什么、明确不做什么。非目标比目标更能拦住范围膨胀。
    validations:
      required: true

  - type: textarea
    id: acceptance
    attributes:
      label: 验收标准
      description: 每条都要能被第三个人独立核对：命令、退出码、可观察结果。
      placeholder: |
        1. python3 scripts/check_package.py 退出码 0
        2. 四个 Issue 模板在 templates 选择器中可渲染
    validations:
      required: true

  - type: textarea
    id: team
    attributes:
      label: 团队
      description: Owner-Agent / Discovery / Review / Parent Developer；Sub-Agent 数量与递归深度（默认 0）；WIP 上限。
      placeholder: |
        Owner-Agent: ORCH-01
        Discovery: DISC-03
        Review: REV-07
        Parent Developer: DEV-05
        Sub-Agents: 0
        递归深度: 0
        WIP 上限: 2
    validations:
      required: true

  - type: textarea
    id: locale
    attributes:
      label: 语言与时区
      description: 用户语言、工件语言、代码注释策略、时区、日期格式；协议 token 建议保持英文。
      placeholder: |
        user: zh-CN
        artifacts: zh-CN
        code_comments: match-file
        protocol_tokens: en
        timezone: Asia/Shanghai
        date_format: ISO-8601
    validations:
      required: true

  - type: dropdown
    id: autonomy
    attributes:
      label: 自治等级
      description: A0/A1 自动；A2 需 Review；A3 需 Human Owner 逐次批准。
      options:
        - A0 - 文档、测试、非行为改动
        - A1 - 普通修复或模块内改动
        - A2 - 安全或架构改动，需 Review 与 CI
        - A3 - 发布、对外可见、凭据、历史改写、范围变更
    validations:
      required: true

  - type: dropdown
    id: risk
    attributes:
      label: 风险等级
      description: 决定谁必须批准；high 与 critical 必须 Human Owner 介入。
      options:
        - low
        - medium
        - high
        - critical
    validations:
      required: true

  - type: input
    id: milestone
    attributes:
      label: 交付批次
      description: 填批次名，不是 Mission 名。一个批次可以包含多个 Mission。
      placeholder: M0 协议与模板
    validations:
      required: true

  - type: input
    id: packet
    attributes:
      label: 关联 Implementation Packet
      description: Review 产出的 Packet 路径或链接；尚未产出时填 pending。
      placeholder: missions/ATO-2026-009/reviews/IMPLEMENTATION-PACKET-001.md
    validations:
      required: true

  - type: input
    id: decisions
    attributes:
      label: 关联 Decision
      description: Decision ID 列表，逗号分隔；没有决策的 Mission 不能进入 Ready。
      placeholder: DECISION-001, DECISION-002
    validations:
      required: true

  - type: checkboxes
    id: confirm
    attributes:
      label: 提交前确认
      options:
        - label: 我确认这是 Mission 级需求，单个任务请改用「任务（Sub-issue）」模板
        - label: 我确认 Manifest、本 Issue、Packet 三处描述一致
        - label: 我确认 Mission 边界内没有绕过 Review 的合并或关闭路径
    validations:
      required: true
```

### 8.2 `.github/ISSUE_TEMPLATE/task.yml`（新增）

```yaml
name: 任务（Sub-issue）
description: 一个可独立验收的任务，必须挂在已批准的 Mission 下。
title: "[Task] "
labels: []
body:
  - type: markdown
    attributes:
      value: |
        任务不是 Mission。没有父 Mission 的 Issue 不予受理。
        一个任务 = 一个写者 = 一个可独立回滚的改动。

  - type: input
    id: parent_mission
    attributes:
      label: 父 Mission
      description: Mission Issue 编号或链接；并以 sub-issue 形式挂到该 Mission 下。
      placeholder: "#1 或 https://github.com/OOOom/agent-mission-team/issues/1"
    validations:
      required: true

  - type: textarea
    id: task
    attributes:
      label: 任务
      description: 一句话说清交付物；写结果，不写过程。
    validations:
      required: true

  - type: dropdown
    id: lane
    attributes:
      label: 工作线
      description: 当前由哪条工作线推进；换线时改这里并回贴评论。
      options:
        - discovery
        - review
        - delivery
        - specialist
    validations:
      required: true

  - type: textarea
    id: ownership
    attributes:
      label: 归属与 Skill
      description: 执行 Agent（owner）、需要的 Skill、每个 Skill 是读还是写、为什么。
      placeholder: |
        owner: DEV-05
        skills:
          - path: skills/agent-mission-team
            mode: read
            reason: 只读协议现状，确认模板与 git-workflow.md 一致
    validations:
      required: true

  - type: textarea
    id: acceptance
    attributes:
      label: 验收
      description: 可执行命令加期望输出；Review 按这条独立复核。
      placeholder: |
        python3 scripts/check_package.py  # 期望退出码 0
        四个模板在 issues/new/choose 中可渲染
    validations:
      required: true

  - type: textarea
    id: stop_conditions
    attributes:
      label: 停止条件
      description: 遇到什么必须停下上报，而不是自行扩大范围。
      placeholder: 需要改 schema/validator、需要新建远端对象、需要超出 allowed_paths
    validations:
      required: true

  - type: input
    id: dependencies
    attributes:
      label: 依赖
      description: 阻塞本任务的 Issue 编号或 Decision ID；没有填 none。
      placeholder: none
    validations:
      required: true
```

### 8.3 `.github/ISSUE_TEMPLATE/decision.yml`（新增）

```yaml
name: 决策请求（Decision Brief）
description: 由 Owner-Agent 起草、Human Owner 批复；一份只解决一个决策。
title: "[Decision] "
labels: []
body:
  - type: markdown
    attributes:
      value: |
        起草人不能批准。`risk/high`、`risk/critical` 与任何 A3 动作只能由 Human Owner 批。

        截止到期无人回复：按「到期默认选项」执行；不可逆动作到期一律冻结，不允许默认放行。

        批复只需要一行：`DECISION: <id> — ACCEPT <选项> (条件)`。

  - type: input
    id: decision_id
    attributes:
      label: Decision ID
      description: 格式 `DECISION-<三位序号>`，同一 Mission 内唯一。
      placeholder: DECISION-002
    validations:
      required: true

  - type: input
    id: mission
    attributes:
      label: 所属 Mission
      description: Mission ID 与 Issue 编号。
      placeholder: ATO-2026-009 / #1
    validations:
      required: true

  - type: textarea
    id: question
    attributes:
      label: 要决定什么
      description: 一句话，能用「选 A / 选 B / 不做」回答。
    validations:
      required: true

  - type: textarea
    id: options
    attributes:
      label: 选项
      description: 至少两个，每个都写代价；必须包含「不做」。
      placeholder: |
        A. 先只做 GitHub（代价：GitLab 适配延后）
        B. GitHub 与 GitLab 同时做（代价：本期交付变慢）
        不做：维持现状（代价：Issue 驱动编排继续缺位）
    validations:
      required: true

  - type: textarea
    id: evidence
    attributes:
      label: 证据
      description: 链接、命令输出、数据、外部文档。没有证据的推荐视为意见。
    validations:
      required: true

  - type: textarea
    id: recommendation
    attributes:
      label: 推荐
      description: 一个选项，不写「都可以」；写一句为什么。
    validations:
      required: true

  - type: dropdown
    id: confidence
    attributes:
      label: 置信度
      description: 选 low 时必须在推荐里说明还缺什么证据。
      options:
        - high
        - medium
        - low
    validations:
      required: true

  - type: dropdown
    id: reversibility
    attributes:
      label: 可逆性
      description: irreversible 的动作必须人工批准，且到期冻结。
      options:
        - reversible
        - costly
        - irreversible
    validations:
      required: true

  - type: textarea
    id: human_action
    attributes:
      label: 人类动作
      description: 人类只需要做什么？一行。不要让人读完全文才能执行。
    validations:
      required: true

  - type: input
    id: deadline
    attributes:
      label: 截止
      description: ISO-8601 带时区；默认 24 小时。
      placeholder: 2026-12-03T18:00:00+08:00
    validations:
      required: true

  - type: input
    id: default_on_timeout
    attributes:
      label: 到期默认选项
      description: 必须是「不做」或「维持现状」；不可逆动作填 FREEZE。
      placeholder: 维持现状
    validations:
      required: true

  - type: checkboxes
    id: guardrail
    attributes:
      label: 起草人自检
      options:
        - label: 我不是本决策的批准人，也没有预设「已批准」的结论
        - label: 证据可被第三方独立复核（有链接或可重跑的命令）
        - label: 推荐选项与「到期默认选项」不是我单方面的偏好
    validations:
      required: true
```

### 8.4 `.github/ISSUE_TEMPLATE/hire.yml`（新增）

```yaml
name: 临时专家（HIRE）
description: 为一个窄领域、有明确时间盒的交付临时雇一名专家；专家只向 Owner-Agent 汇报。
title: "[Hire] "
labels: []
body:
  - type: markdown
    attributes:
      value: |
        专家不是 Sub-Agent：不写入 `team_manifest`、不能再雇人、不能 push 或 merge、不持有凭据。

        角色词表封闭：`ui` / `architect` / `dba`。新增角色属于协议变更，不是配置改动。

  - type: input
    id: hire_id
    attributes:
      label: Hire ID
      description: 大写 token，如 `UI-SPEC-01`；同一 Mission 内唯一，永不复用。
      placeholder: UI-SPEC-01
    validations:
      required: true

  - type: dropdown
    id: role
    attributes:
      label: 角色
      description: 必须出现在 hiring_policy.roles_allowed 中。
      options:
        - ui
        - architect
        - dba
    validations:
      required: true

  - type: input
    id: report_to
    attributes:
      label: 汇报对象
      description: 固定为 owner-agent；改成其他值等于改协议。
      value: owner-agent
    validations:
      required: true

  - type: input
    id: mission
    attributes:
      label: 所属 Mission
      placeholder: ATO-2026-009
    validations:
      required: true

  - type: textarea
    id: brief
    attributes:
      label: HIRE 简报
      description: 为什么必须雇专家而不是让现有工作线做；交付什么、明确不交付什么。
    validations:
      required: true

  - type: textarea
    id: read_paths
    attributes:
      label: 读路径
      description: 仓库相对路径，最多 10 条。
    validations:
      required: true

  - type: textarea
    id: write_paths
    attributes:
      label: 写路径（声明，不是授权）
      description: 必须被 hiring_policy.write_allowlist 覆盖；architect 与 dba 必须为空。
      placeholder: "无（只读角色）"
    validations:
      required: true

  - type: input
    id: timebox
    attributes:
      label: 时间盒
      description: 小时数，1 到 40；同时写明截止时区。
      placeholder: 8 小时，Asia/Shanghai
    validations:
      required: true

  - type: textarea
    id: acceptance
    attributes:
      label: 验收
      description: 可执行命令或可核对的结论。
    validations:
      required: true

  - type: textarea
    id: evidence_to_return
    attributes:
      label: 返回什么证据
      description: 交付时必须有 evidence；否则状态只能是 dismissed。
    validations:
      required: true

  - type: textarea
    id: stop_conditions
    attributes:
      label: 停止条件
      description: 超时、越权、需要凭据、需要改范围，都必须停下上报 Owner-Agent。
    validations:
      required: true

  - type: textarea
    id: dismissal
    attributes:
      label: 结束与交接
      description: delivered 需要 evidence 路径；dismissed 需要 dismissed_at 与交接说明。ID 永不复用。
    validations:
      required: false
```

### 8.5 `.github/PULL_REQUEST_TEMPLATE.md`（新增）

```markdown
<!-- 协议 token 保持英文，正文用中文。提交前删掉本注释。 -->

## 关联

- Mission Issue: #
- Decision: DECISION-
- Implementation Packet:
- 解决的 Issue: #

## 变更

- 分支: `mission/<mission-id>/<issue>-<slug>`
- 文件数: N（全部在 `allowed_paths` 内）
- 行为变化: 无 / 有（一句话说明）

## 证据

- Commit:
- 命令与退出码:
- CI:
- Review: REV-<id>，结论 APPROVE / REVISE（链接）

## 检查清单

- [ ] 范围与已批准 Mission 一致，没有夹带无关改动
- [ ] 每条验收命令都实跑过，退出码为 0
- [ ] CI 全绿（不是「稍后重跑」）
- [ ] Review 已在最终补丁上给出 APPROVE
- [ ] 批准人不是作者；A3 动作已由 Human Owner 批准
- [ ] 已写 DOC-SYNC 行：改了哪几个读者可见文件，或为什么没有
- [ ] 回滚方式已写明

## 回滚

<!-- 一行说清如何干净撤回：revert 哪个 commit / 恢复哪个文件 / 关哪个开关。 -->

## 未覆盖与残余风险

<!-- 已知不做的、留给后续 Issue 的。没有就写 none。 -->

## 合并后

- [ ] 合并后已在主分支跑回归，不是只看 PR 检查
- [ ] Mission Issue 已回贴 `MISSION-EVIDENCE` 后再关闭（不由机器人代关闭）
```

## 9. `git-workflow.md` 扩写规格

### 9.1 现状与目标

- 现状 57 行，英文；`## Provider mapping` / `## Branching` / `## Comment protocol` / `## Required links` / `## Merge conditions` 五节。
- 目标：保留全部现有五节与现有条款，追加八个小节（六个新 `##` + DoR/DoD 两个），总长约 400 行。**全篇英文**（D-04），不中英混排。
- 现有 `Types:` 行追加 `MISSION-EVIDENCE`（插在 `EVIDENCE` 之后、`REVIEW` 之前，保持字母/语义分组）。

### 9.2 章节顺序与来源

| 新章节 | 英文标题 | 内容来源（本包章节） | 行数预算 |
|---|---|---|---|
| 1 | `## Object model` | §1.1、§1.3 | 30 |
| 2 | `## Mission state machine` | §2.1、§2.4 | 55 |
| 3 | `## Definition of Ready` / `## Definition of Done` | §2.2、§2.3 | 30 |
| 4 | `## Labels` | §3.1、§3.2 | 45 |
| 5 | `## Milestones` | §4 | 35 |
| 6 | `## Project fields and views` | §5 | 45 |
| 7 | `## Decision Brief` | §6 | 55 |
| 8 | `## Audit model` | §7.1–§7.5 | 70 |

### 9.3 术语对照（翻译时逐条对照，不要另创词）

| 中文 | 英文（写入文件） |
|---|---|
| 对象映射 | Object model |
| 状态机 / 进入条件 / 推进 | state machine / entry condition / who advances |
| 交付批次 | delivery batch |
| 决策记录 / 交付证据 | decision record / delivery evidence |
| 就绪 / 完成 | Ready / Done |
| 停滞 | stale |
| 人类触点 | human touch |
| 审计五问 | the five audit questions |
| 孤儿分支 | orphan branch |
| 自批 | self-approval |
| 到期默认 | on timeout |
| 起草人 / 批准人 | drafter / approver |
| 单写者 | single writer |

### 9.4 必须逐字出现在文件里的句子（审计要靠它们 grep）

```text
Status is never a label. The Project Status field is the only source of truth for progress.
Only the Owner-Agent writes Status. Every other lane advances it by producing an artifact.
Blocked is a condition, not a state: keep the current Status and post a BLOCKED event.
A Milestone is a delivery batch, not a Mission.
Drafters never approve their own Decision Brief.
No Mission Issue is closed before a MISSION-EVIDENCE comment is posted.
```

### 9.5 不能破坏

- `## Provider mapping` 的现有 9 行一行不删（可加行）。
- `## Comment protocol` 的 `[MISSION=<id>][TEAM=<team>][TYPE=<type>][AGENT=<id>]` 原样保留。
- `## Merge conditions` 的现有 6 条一条不删、不改语义；只允许追加。
- `## Required links` 现有 7 项不删；追加 `Decision Brief` 与 `MISSION-EVIDENCE`。
- 全篇不出现中文（`docs/playbook.html` 才是中文读者面）。

## 10. 验收命令

> 全部在 `.worktrees/ato-2026-009` 下执行。所有命令只在本机跑，**不新增依赖、不进 CI**。

### 10.1 YAML 合法性（三选一，本机已验证可用）

```bash
# A) PyYAML 6.0.3（本机已装；不是仓库依赖）
python3 - <<'PY'
import pathlib, sys, yaml
bad = 0
for p in sorted(pathlib.Path('.github').rglob('*.yml')):
    try:
        yaml.safe_load(p.read_text(encoding='utf-8'))
        print('ok  ', p)
    except Exception as exc:
        bad = 1
        print('FAIL', p, exc)
sys.exit(bad)
PY
# 期望：5 行 ok（mission / task / decision / hire / labels）+ 退出码 0
```

```bash
# B) Ruby 2.6.10 stdlib（同样只在本机）
ruby -ryaml -e 'Dir[".github/**/*.yml"].sort.each { |f| YAML.load_file(f); puts "ok #{f}" }'
```

```bash
# C) 完全无 YAML 库时的结构检查（纯标准库，见 10.2）
```

### 10.2 结构断言（纯 Python 标准库，不依赖 PyYAML）

```bash
python3 - <<'PY'
import pathlib, re, sys

ALLOWED = {'markdown', 'input', 'textarea', 'dropdown', 'checkboxes'}
TOP = ('name:', 'description:', 'title:', 'labels:', 'body:')
fail = []

for p in sorted(pathlib.Path('.github/ISSUE_TEMPLATE').glob('*.yml')):
    text = p.read_text(encoding='utf-8')
    lines = text.splitlines()
    for key in TOP:
        if not any(l.startswith(key) for l in lines):
            fail.append(f'{p}: missing top-level {key}')
    starts = [i for i, l in enumerate(lines) if re.match(r'^  - type: ', l)]
    if not starts:
        fail.append(f'{p}: body has no items')
    seen = set()
    for n, i in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        block = lines[i:end]
        kind = block[0].split('type:', 1)[1].strip()
        if kind not in ALLOWED:
            fail.append(f'{p}: bad body type {kind!r}')
        ids = [l.split('id:', 1)[1].strip() for l in block if re.match(r'^\s+id: ', l)]
        if kind == 'markdown':
            if not any('value:' in l for l in block):
                fail.append(f'{p}: markdown block without value')
            continue
        if len(ids) != 1:
            fail.append(f'{p}: item {n} has {len(ids)} ids')
            continue
        if not re.fullmatch(r'[a-z][a-z0-9_]*', ids[0]):
            fail.append(f'{p}: bad id {ids[0]!r}')
        if ids[0] in seen:
            fail.append(f'{p}: duplicate id {ids[0]!r}')
        seen.add(ids[0])
        if not any('validations:' in l or 'required:' in l for l in block) and kind in {'input', 'textarea', 'dropdown'}:
            fail.append(f'{p}: item {ids[0]} has no validation block')

print('\n'.join(fail) if fail else 'structure ok')
sys.exit(1 if fail else 0)
PY
```

预期输出 `structure ok`，退出码 0。

### 10.3 grep 断言

```bash
# 1) 五轴齐全（每轴至少 1 个）
for axis in type lane risk hire decision; do
  grep -q "name: ${axis}/" .github/labels.yml || echo "MISSING AXIS ${axis}"
done

# 2) 状态不进 label
if grep -nE '^[[:space:]]*-[[:space:]]*name:[[:space:]]*(status|s)/' .github/labels.yml; then echo "STATUS LABEL FOUND"; fi

# 3) 不写自动 merge / 自动关闭
if grep -rniE 'auto-merge|auto-close|自动合并|自动关闭|自动 *merge' .github/ skills/agent-mission-team/references/git-workflow.md; then
  echo "AUTOMATION PHRASE FOUND"
fi

# 4) MISSION-EVIDENCE 已注册且模板存在
grep -q 'MISSION-EVIDENCE' skills/agent-mission-team/references/git-workflow.md
grep -q 'TYPE=MISSION-EVIDENCE' skills/agent-mission-team/references/git-workflow.md

# 5) 英文文件里没有中文（BSD grep 无 -P，用 python3；macOS 默认 grep 不支持 -P）
python3 - <<'PY2'
import pathlib, re, sys
t = pathlib.Path('skills/agent-mission-team/references/git-workflow.md').read_text(encoding='utf-8')
bad = [(n, l) for n, l in enumerate(t.splitlines(), 1) if re.search(r'[\u4e00-\u9fff]', l)]
print('CHINESE IN EN FILE: %s' % bad if bad else 'no chinese (good)')
sys.exit(1 if bad else 0)
PY2

# 6) 四个模板 + PR 模板 + labels 都在
for f in .github/ISSUE_TEMPLATE/{mission,task,decision,hire}.yml .github/PULL_REQUEST_TEMPLATE.md .github/labels.yml; do
  test -f "$f" || echo "MISSING $f"
done
```

第 1–4、6 组无输出、第 5 组打印 `no chinese (good)`、且退出码均为 0，即通过。

### 10.4 包校验

```bash
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
```

期望最后一行以 `OK: package, docs, DSH bundle, ...` 开头、退出码 0。已核实该脚本不读 `.github/`，`package.json.files` 也不含 `.github/`，所以本 Mission 的改动对它不可见——**这既是它不会失败的保证，也是它不能帮你发现 YAML 错误的原因**，10.1/10.2 不能省。

### 10.5 改动范围

```bash
git diff --name-only main...HEAD | sort
# 期望恰好 7 行：
# .github/ISSUE_TEMPLATE/decision.yml
# .github/ISSUE_TEMPLATE/hire.yml
# .github/ISSUE_TEMPLATE/mission.yml
# .github/ISSUE_TEMPLATE/task.yml
# .github/PULL_REQUEST_TEMPLATE.md
# .github/labels.yml
# skills/agent-mission-team/references/git-workflow.md

git status --porcelain
# 期望只出现 missions/（gitignore）之外的空输出；未跟踪临时文件必须清掉
```

### 10.6 远端人工项（本 Mission 不做，标为后续）

- 推到远端后打开 `https://github.com/OOOom/agent-mission-team/issues/new/choose`，确认四个模板都出现、能渲染、必填项生效。GitHub 对非法 Issue Forms 的表现是**模板静默消失**，本地 YAML 检查通过不代表远端可渲染。
- `gh label list` 对照 §3.1，确认没有同名不同义的历史 label。
- Project 字段与视图需要手动创建（§5.3），Phase 2 再自动化。

## 11. 停止条件、残余风险、交接顺序

### 11.1 停止条件（遇到即停，报 ORCH-01，不要自行扩大范围）

1. 需要改 `mission.schema.json` / `validate_mission.py` / `check_package.py`。
2. 需要创建 label / Project / Milestone / 远程 Issue（无 token，且 Phase 0 不允许）。
3. 需要改 `docs/playbook.html` / `README*` / `locale/`（不在 `allowed_paths`）。
4. YAML 合法性无法在允许文件内修复（例如为了兼容而必须改 `check_package.py`）。
5. 发现现有 `mission.yml` 被其他仓库或 Mission 依赖，改动会导致其表单失效。
6. 远端 label 已存在同名不同义，且改名会影响历史搜索。

### 11.2 残余风险

| ID | 风险 | 影响 | 缓解 |
|---|---|---|---|
| R-01 | `docs/playbook.html` 协议词表滞后一行（缺 `MISSION-EVIDENCE`） | 读者面与协议不一致，正是 DOC-SYNC 要抓的漏项 | 记 known gap；由本 Mission 的 DOC-SYNC 行登记，后续 Mission（扩 `allowed_paths`，A2）补一行 |
| R-02 | 远端 label 未创建，模板又不带 `labels:` | 视图与筛选初期为空，靠 Owner-Agent 手工补 | §5.3 建立顺序；首次使用时核对 |
| R-03 | Issue Forms 不支持设置 Project 字段 | 每个新 Issue 需要两步（建 + 拖进 Project） | 模板内 markdown 提示；Phase 2 用 API 补 |
| R-04 | 七态状态机与八阶段生命周期靠人映射 | 文档读者混淆 | `git-workflow.md` 明确写「不是同义词，8 ≠ 7」 |
| R-05 | GitHub sub-issues / Projects 在目标仓库的可用性未验证 | 降级路径可能被实际使用 | §1.3 写清降级方案；首次使用时验证 |
| R-06 | `.github/PULL_REQUEST_TEMPLATE.md` 对所有 PR 生效（含依赖升级） | 外部 PR 摩擦 | 模板保持短；不接受时改用 `PULL_REQUEST_TEMPLATE/` 多模板（另立 Issue） |
| R-07 | `Ruby` / `PyYAML` 只在开发机存在 | 换机器后 10.1 可能跑不了 | 10.2 无依赖检查是兜底；不写入 CI |
| R-08 | 审计规则全靠人肉执行 | 规则会随人走 | 规则本身写成可 grep 的短语（§9.4），先让 A5/A1 可被脚本化 |

### 11.3 交接顺序

1. **ORCH-01**：确认 §0.1 的 D-01–D-08，特别是 D-05 与 D-08 的联动（token 正确 + playbook 滞后登记）。
2. **ORCH-01 → REV-07**：填 `reviews/VERIFY-PLAN-001.md`，`May implementation start: yes`（本包 §10 即验收项）。
3. **DEV-05**：按 §9 写 `git-workflow.md`，按 §8 落五个模板文件；每完成一个文件跑 §10.2。
4. **DEV-05 → REV-07**：提交 `EVIDENCE` 前的自检必须包含：§10.1 全绿、§10.2 `structure ok`、§10.4 `OK:`、§10.5 恰好 7 个文件。
5. **REV-07**：按 §10 全量复核 + 抽检 §9.4 的六句是否逐字存在；YAML 用 10.1 与 10.2 双向验证（库解析 + 结构断言）。
6. **ORCH-01**：合并后在 Issue #1 回贴 `MISSION-EVIDENCE`（§7.4），再关闭 Issue。

### 11.4 需要 ORCH-01 先决的条件（本包无法自行解决）

| # | 条件 | 为什么需要先决 | 不满足的后果 |
|---|---|---|---|
| C-1 | 是否扩 `allowed_paths` 以同步 `docs/playbook.html` 的协议词表 | `docs/` 在 forbidden，改它是 A2 范围变更 | 只能接受 R-01 漂移并记 known gap |
| C-2 | 远端 labels 的创建时机与授权（人类/A3） | 创建 label 是外部可见动作，Phase 0 明确不做 | 模板不带默认 label（D-03），视图初期为空 |
| C-3 | 确认 Issue #1 的实际内容与本包输入一致 | 本次无网络（`gh` TLS 超时），输入取自 `issue-draft-git-orchestration.md` | 若 Issue 正文另有要求，需增量补充本包 |
| C-4 | GitLab 是否在 Phase 1 内 | 决定 §1.2 对照表是「规范」还是「已知限制」 | 不影响文件数，只影响 `git-workflow.md` 的措辞强度 |
