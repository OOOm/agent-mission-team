# Implementation Packet — IMPLEMENTATION-PACKET-001

Mission: ATO-2026-010（常驻 Flow Steward）
Base: `347d67b`（v0.5.1）· 目标版本 0.6.0 · Autonomy A1

## 1. 设计约束（先读）

1. Steward 是**角色**，不是第 4 条工作线、不是 hire、不是 Sub-Agent。任何文件不得把它写进 `hires[]` 或 `developer_subagents`。
2. 字段可选，旧 manifest 仍有效：`steward` 缺省 → 该 Mission 没有常驻角色；一旦声明，`flow.dedup_check` 在离开 `draft` 后必须存在（结构校验，不校验文件存在）。
3. 机器闸门只做结构：路径形态、字段类型、枚举、唯一性。不做内容判断。
4. CodeBuddy agent 关闭集合从 4 改为 5，这是对 ATO-2026-007 备选 3 的定向推翻，必须在 `check_package.py` 同步，禁止只加文件不改校验。
5. 既有 `hiring_policy`/`hires`/`assignments` 语义不动；`team_manifest` 必填集合不动。

## 2. 字段契约

```json
"team_manifest": {
  "steward": "FLOW-01"
},
"flow": {
  "dedup_check": "missions/ATO-2026-010/flow/DEDUP-CHECK-001.md",
  "work_index": "missions/WORK-INDEX.md",
  "wip": {"ready": 3, "delivery": 2, "review": 2}
}
```

| 字段 | 必填 | 约束 | 校验 |
|---|---|---|---|
| `team_manifest.steward` | 否 | 非空字符串；与其它 team ID 唯一；不参与 hires 命名空间 | `check_string` + ID 唯一性 + `TEAM_ALLOWED` |
| `flow` | 否 | 仅当声明 steward 时允许；对象；`additionalProperties: false` | `FLOW_ALLOWED` |
| `flow.dedup_check` | 是（有 flow 时） | `missions/<mission_id>/flow/DEDUP-CHECK-00x.md` | `DEDUP_PATH_RE` + mission_id 匹配 |
| `flow.work_index` | 否 | 仓库相对路径，结尾 `WORK-INDEX.md` | `check_skill_path` + 后缀 |
| `flow.wip` | 是（有 flow 时） | 对象，`ready`/`delivery`/`review` 均为整数 1..9 | 逐字段校验 |
| 闸门 | — | `steward` 存在且 `status != draft` → 必须有 `flow.dedup_check` | 缺失即 ERROR |

## 3. 文件级规格

### 3.1 `skills/agent-mission-team/references/mission.schema.json`

- `team_manifest.properties` 增加 `steward`：`{"type": "string", "minLength": 3}`；不加进 `required`。
- 顶层 `properties` 增加 `flow`（与 `hiring_policy` 并列，字母序放在 `hiring_policy` 前后均可）：`required: ["dedup_check", "wip"]`、`additionalProperties: false`；
  - `dedup_check`：`type: string`，`pattern: "^missions/[A-Za-z0-9][A-Za-z0-9_-]*/flow/DEDUP-CHECK-[0-9]{3}\\.md$"`；
  - `work_index`：`type: string`，`pattern` 限制为仓库相对路径且以 `WORK-INDEX.md` 结尾；
  - `wip`：对象，`required: ["ready","delivery","review"]`，三个 `integer` `minimum: 1` `maximum: 9`，`additionalProperties: false`。
- 不改 `required` 顶层数组、不改 `schema_version`。

### 3.2 `skills/agent-mission-team/scripts/validate_mission.py`

- 常量：`TOP_ALLOWED` 加 `"flow"`；`TEAM_ALLOWED` 加 `"steward"`；新增 `FLOW_ALLOWED = {"dedup_check","work_index","wip"}`、`FLOW_REQUIRED = {"dedup_check","wip"}`、`WIP_ALLOWED = {"ready","delivery","review"}`、`DEDUP_PATH_RE`、`MAX_WIP = 9`。
- `validate()` 的 team 段：`check_string(team.get("steward"), ...)`（仅当存在），把 steward 放进唯一性列表。
- 新增 `check_flow(mission, steward, errors)`：
  - 无 `flow` 且无 steward → 返回；
  - 有 `flow` 但无 steward → ERROR「flow requires team_manifest.steward」；
  - 有 steward 且 `status != "draft"` 且无 `flow` → ERROR「steward declared but flow.dedup_check is missing before Authorize」；
  - 有 `flow` → 未知字段、必填、`dedup_check` 形态与 mission_id 匹配、`work_index` 形态、`wip` 三键整数 1..9。
- 在 team 校验之后调用 `check_flow`；错误前缀用 `flow.` / `team_manifest.steward`。

### 3.3 `skills/agent-mission-team/scripts/init_mission.py`

- 新参数 `--steward`，默认 `FLOW-01`；`--no-steward` 时不写 steward/flow（只用于旧行为回归）。
- `team_manifest` 写入 `steward`；顶层写入 `flow`（dedup_check 用 mission_id 拼路径，work_index 固定 `missions/WORK-INDEX.md`，wip 3/2/2）。
- `TEMPLATES` 增加 `DEDUP_CHECK.md → flow/DEDUP-CHECK-001.md`、`FLOW_REVIEW.md → flow/FLOW-REVIEW-001.md`。
- `values` 增加 `STEWARD`；`MISSION.md`/`TEAM_CHARTER.md` 模板加 Steward 行。
- 输出提示增加一行：先去重、再授权。

### 3.4 `skills/agent-mission-team/scripts/test_validate_mission.py`

新增 `FlowStewardValidationTest`，至少覆盖：合法声明通过；`flow` 无 steward 报错；steward + approved 无 flow 报错；dedup 路径不属于本 Mission 报错；wip 越界报错；未知字段报错；steward ID 与其它 team ID 冲突报错；`base_mission()` 仍通过（旧 manifest 兼容）。并增加 schema 与 validator 常量一致性断言（`FLOW_REQUIRED` / `WIP_ALLOWED`）。

### 3.5 模板

- 新增 `assets/templates/DEDUP_CHECK.md`：`[ROLE=STEWARD]` 头、Verdict 枚举、已查来源表、复用清单、重叠风险、结论与签署行。
- 新增 `assets/templates/FLOW_REVIEW.md`：返工轮次、重复拦截、卡点与处置、交接、至多一条流程变更（DECISION 引用）、复用产出、carry-over。
- 新增 `assets/templates/WORK_INDEX.md`：仓库级索引表（Mission / 标题 / 状态 / 关键决策 / 可复用产出 / 备注）+ 维护规则（只在 Close 与 Intake 更新；单写者 Owner）。
- `TEAM_CHARTER.md`、`MISSION.md` 各加一行 Steward。

### 3.6 `skills/agent-mission-team/SKILL.md`

- Core model 增加 **Flow Steward** 一条（常驻、只读、向 Owner-Agent 汇报、四件事、不是第 4 条工作线）。
- Non-negotiable 增加两条：① 有 steward 的 Mission，未记录 `DEDUP-CHECK` 不进入 Authorize；② Steward 不批准、不写代码/文档、不填 DOC-SYNC、不合并，结论只能是选项。
- Workflow：第 1 步改为「先由 Steward 做去重普查，再建 manifest」；第 10 步（Close）加入 `FLOW-REVIEW` 与 WORK-INDEX 更新。
- Role routing 增加 operating-model 的 steward 段说明；Scripts 行补 `flow` 字段。
- 保持 8 阶段表述不变。

### 3.7 `references/operating-model.md`

- Topology 增加 `Steward lane (resident, read-only)`，注明不占递归层级。
- Authority 表增加 Steward 行（Owns：去重结论、WIP/单写者、卡点上报、复盘的复用清单；Must escalate：scope、staffing、merge、product）。
- Lifecycle：Intake 加去重；Close 加 FLOW-REVIEW。
- Developer Sub-Agent 规则后加「Flow Steward rules」5 条（常驻、只读、一文件一写者守卫、结论是选项、A0 一行）。
- Metrics 增加：重复拦截数、复用率（复用制品数/产出数）、返工轮次、卡点停留次数、索引过期次数。**不写时间类指标**（无精确时间源）。

### 3.8 `references/agent-prompts.md`

- 新增 `## Flow Steward` 提示词（定位、四个动作、输出格式、禁止项）。
- 文末 preflight summary 增加 `Steward:` 一行。

### 3.9 `references/mission-reference.md`

- Required/optional 段：补 `flow` 与 `steward` 为可选。
- 新节 `## Steward and flow (optional)`：字段表、闸门、与 hire/Sub-Agent 的三向对比表、`WORK-INDEX` 约定、失败模式。

### 3.10 `references/git-workflow.md`

- Types 行加 `DEDUP-CHECK`、`FLOW-REVIEW`。
- Merge conditions 增加一条：有 steward 的 Mission 必须记录 `flow.dedup_check`。
- Ready 状态定义补一句（去重记录 + DECISION + VERIFY-PLAN 三者齐）。

### 3.11 `agents/mission-steward.md`

frontmatter：`name: mission-steward`、description、`model: default`、`effort: medium`、`maxTurns: 16`、`disallowedTools: Write, Edit`。正文：常驻、只读、四件事、输出格式（Verdict / 复用 / 重叠风险 / 一条流程变更）、禁止项。

### 3.12 `scripts/check_package.py`

- `expected_agents` 增加 `mission-steward`；`check_files` 与 packed `required` 增加 `agents/mission-steward.md`。
- `check_init` 增加 `flow/DEDUP-CHECK-001.md`、`flow/FLOW-REVIEW-001.md`。
- 新增断言：`init_mission.py` 生成的 manifest 含 `team_manifest.steward` 与 `flow.wip`（防止以后被删）。

### 3.13 文档

- `README.md`：核心模型/工作方式后新增「## 流程管家（常驻）」段；硬约束三条 → 四条；`4 个 mission-*` → 5；目录树 agents 行改 5。
- `README.en.md`：同上英文版，Three → Four hard constraints，four → five。
- `docs/playbook.html`：TOC 增加 17；新增 `<section id="steward">`（定位、四件事、字段、闸门、与 hire/子 Agent 对比、A0 退化）；§04 角色表加 Steward 行；§05 lifecycle 两步提及；§12 指标加 3 行。
- `docs/faq.md`：新增 Q13「流程管家会不会又多一个 Agent、把流程拖慢？」。
- `docs/quickstart.md`：版本 0.5.1 → 0.6.0；`4 个 mission-*` → 5。
- `docs/index.html`：版本号 3 处 → 0.6.0；`4 个 mission-*` → 5。
- `docs/releasing.md`：版本引用与文件计数（若有）同步。
- `locale/{zh,en}.json`：描述补常驻流程管家一句。
- `CHANGELOG.md`：新增 `## [0.6.0] - 2026-12-03`，Added/Changed。
- `package.json`：`version` → 0.6.0；README tarball 名同步。
- `.codebuddy-plugin/{plugin,marketplace}.json`：`version` → 0.6.0。
- `CONTRIBUTING.md`：`four agents/mission-*.md` → five；文档纪律加一条「新增角色必须同时更新 check_package 的 agent 集合」。

### 3.14 `assets/examples/minimal-mission.json`

- 增加 `steward: "FLOW-01"` 与 `flow` 块（dedup_check 用 `missions/DEMO-M-001/flow/DEDUP-CHECK-001.md`），保持 schema 通过。

## 4. 实现顺序（减少返工）

1. schema → validator → 单测（先红后绿）。
2. init → 模板 → check_package。
3. 协议文档（SKILL/references/agent-prompts）。
4. agent 文件 + 文档（README/playbook/FAQ/locale/CHANGELOG/版本）。
5. 全量校验 → DOC-SYNC → IGNORE。
6. 本 Mission 自证：DEDUP-CHECK（已做）、FLOW-REVIEW、DOC-SYNC。

## 5. 停止条件

- 需要改 `assignments`/`hires` 语义才能实现 → 停下重议。
- `check_package` 需要放宽（例如忽略第 5 个 agent）→ 停下。
- 需要运行时、CI 新作业或外部 API → 停下。
- playbook 需要拆阶段或改 8 阶段计数 → 停下。

## 6. 已知残余

- validator 不检查 `flow.dedup_check` 文件是否存在（与 hiring brief 一致）。
- Steward 的「减少重复」无法机器度量，FLOW-REVIEW 只记录可核对的计数（重复拦截、复用引用、返工轮次），不写节省了多少小时。
- `docs/intro.html` 是未跟踪草稿，不在本 Mission 范围；DOC-SYNC 中记为「不在版本化文档内」。
