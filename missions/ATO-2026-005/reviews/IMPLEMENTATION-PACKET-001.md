# IMPLEMENTATION-PACKET-001 — ATO-2026-005 临时专家雇佣协议（Specialist Hiring）

```text
[ROLE=REVIEWER][AGENT=REV-05][TYPE=IMPLEMENTATION-PACKET]
Mission: ATO-2026-005
Decision reviewed: PRODUCT-BRIEF-001 §9（Human Owner 已拍板 D1–D5，见 missions/ATO-2026-005/mission.json Progress）
Autonomy: A1（协议层改动：schema + validator + 测试 + 文档 + 模板；无运行时、无 CLI、无依赖）
Base: main@75f24cc；实现 worktree <repo>/.worktrees/ato-2026-005，分支 mission/ATO-2026-005/specialist-hiring
Baseline evidence: 在 worktree 实测 — 单测 Ran 9 tests OK；npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py → OK（包级 CI 基线绿）
Local toolchain: Python 3.14.7 / node v24.21.0 / npm 11.19.0
Gate: 本 Packet 经 ORCH-01 记录 VERIFY-PLAN 后（mission.json Gate 2）DEV-04 方可开工
Status: READY FOR DELIVERY（无未决技术分歧；§13 列出需 ORCH-01 / Owner 确认的 5 条先决）
```

## 0. 结论先行

本能力是**协议层**增量：在 Mission Manifest 里加两个可选字段 `hiring_policy` 与 `hires`，在 validator 里加一组带字段路径的规则，在 `assets/` 里加 1 个 HIRE 模板 + 3 个岗位模板，并同步 5 份文档。**不新增运行时、不新增 CLI、不新增依赖、不改 `init_mission.py` / `check_package.py` / `package.json` / `bin/` / `docs/` / `agents/`。**

两个既有冲突的解决方式（不可更改）：

- `team_manifest.subagents_report_to` 保持 `const: "parent-developer"` 不动；专家汇报关系单独由 `hiring_policy.report_to: "owner-agent"` 表达。两类角色**不共用**同一个汇报约束。
- `assignments.owner` 从「只接受 `team_manifest` 内 ID」放宽为**并集**：`team_manifest` 内 ID ∪ `hires[].id`。否则「任务指向临时专家」会直接 ERROR。

不可动摇的语义底线（D2 + brief §8.5）：`hires[].write` / `assignments.skills[].mode: write` 都只是**声明**，不是授权；真实权限仍来自 `autonomy`、`scope.allowed_paths` 与宿主 sandbox；专家永不 push/merge、永不持有生产凭据。

## 1. 与 Owner 决策的映射

| Owner 决策 | 落地机制 | 校验点 | 不可由实现者改动 |
|---|---|---|---|
| D1 每 Mission 批一次 policy，额度内自主，超额/例外升级 | `hiring_policy` 顶层对象 + `require_owner_for_exceptions: const true` | 规则 P1–P14 | 是 |
| D2 独立 `hires` 命名空间，专家向 Owner-Agent 汇报 | 顶层 `hires` 数组 + `hiring_policy.report_to: "owner-agent"`；`team_manifest` 不动 | 规则 P3、H1–H5、H9–H12 | 是 |
| D3 路径 allowlist；默认只读；专家永不 push/merge；禁生产凭据 | `hiring_policy.write_allowlist` + `hires[].read/write`；`read_only_roles` | 规则 P9/P10、H17–H21 | 是 |
| D4 默认额度 `max_active=2`、`max_per_mission=5`、`timebox_hours=8` | schema 默认值写进文档示例；schema 只给边界（1–20 / 1–40） | 规则 P4–P6、H22、H24/H25 | 数量边界可由 DEV 微调，语义不可变 |
| D5 模板位置 `assets/roles/{ui,architect,dba}.md`、简报 `missions/<id>/hires/HIRE-00x.md` | 4 个新文件 + brief 路径 pattern | 规则 H13/H14 | 是 |

## 2. 不变量（Invariants）

| ID | 不变量 | 违反后果 |
|---|---|---|
| I1 | `hiring_policy` 与 `hires` 都可省略；省略时 Manifest 语义与本 Packet 之前完全一致 | 向后兼容被破坏 → BLOCKED |
| I2 | 有 `hires` 必须有 `hiring_policy`，且 `hiring_policy.enabled` 为 `true` | ERROR |
| I3 | 专家是 `hires[]` 命名空间的独立实体，**不写入** `team_manifest`；`team_manifest.subagents_report_to` 仍为 `parent-developer` | ERROR / 文档矛盾 |
| I4 | 专家汇报目标唯一：`hiring_policy.report_to` 只能是 `"owner-agent"`，不接受 `"parent-developer"` | ERROR |
| I5 | 专家不能嵌套：`hires[]` 元素内出现 `hires`、`hiring_policy`、`subagents`、`developer_subagents`、`team_manifest`、`assignments` 任一字段即拒绝 | ERROR |
| I6 | 默认只读：`read`/`write` 缺省视为空；`read_only_roles` 中的角色 `write` 必须为空 | ERROR |
| I7 | `write` 只能落在 `hiring_policy.write_allowlist` 覆盖范围内；`write` 只是声明，永不构成授权 | ERROR + 文档硬规则 |
| I8 | 数量受双重约束：`max_active`（active 数）、`max_per_mission`（总条数），且 `max_active <= max_per_mission <= 20` | ERROR |
| I9 | 解散与交付留痕：`dismissed` 必须带 `dismissed_at`；`delivered` 必须带 `evidence`；反之不得带 | ERROR |
| I10 | hire ID 全 Mission 唯一，且不得与 `team_manifest` 的 Agent ID 冲突（避免 `assignments.owner` 并集歧义）；ID 不复用 | ERROR + 文档 |
| I11 | 专家永不 push / merge / 创建远程 MR/PR、永不使用生产凭据、永不对用户直接负责——此三条**只由文档硬规则约束**，validator 无法校验 | 文档硬规则 + Review 抽检 |
| I12 | 不新增运行时 / CLI / 依赖；不改 `init_mission.py`、`check_package.py`、`package.json`、`bin/`、`docs/`、`agents/`、`locale/` | 越界 → BLOCKED |

## 3. 允许文件清单（唯一可改集合，共 10 个文件）

| # | 路径 | 动作 | 说明 |
|---|---|---|---|
| 1 | `skills/agent-mission-team/references/mission.schema.json` | 改 | 顶层加 `hiring_policy`、`hires` 两个 property（不加入 `required`） |
| 2 | `skills/agent-mission-team/scripts/validate_mission.py` | 改 | 新增 hiring 规则；`check_assignments` 的 owner 并集 |
| 3 | `skills/agent-mission-team/scripts/test_validate_mission.py` | 改 | 现有 9 条测试保留，新增 33 条 hiring 测试 |
| 4 | `skills/agent-mission-team/references/mission-reference.md` | 改 | 新增 Hiring 章节；修正 `owner` 规则（现 :119） |
| 5 | `skills/agent-mission-team/references/operating-model.md` | 改 | Specialist lane、汇报、解散；区分两类角色 |
| 6 | `skills/agent-mission-team/SKILL.md` | 改 | 新增 4 条硬规则 + Core model / Scripts / Role routing 增补 |
| 7 | `skills/agent-mission-team/assets/templates/HIRE.md` | 新增 | 单次雇佣简报模板 |
| 8 | `skills/agent-mission-team/assets/roles/ui.md` | 新增 | UI 岗位模板 |
| 9 | `skills/agent-mission-team/assets/roles/architect.md` | 新增 | 架构师岗位模板（只读） |
| 10 | `skills/agent-mission-team/assets/roles/dba.md` | 新增 | DBA 岗位模板（只读） |

**禁区（本 Mission 内一律不改，写进交付说明即可，不要"顺手修"）：**

- `package.json`、`bin/`、`README.md`、`.github/`、`docs/`、`locale/`、`agents/`、`scripts/check_package.py`、`skills/agent-mission-team/scripts/init_mission.py`。
- `skills/agent-mission-team/references/agent-prompts.md`、`git-workflow.md`、`platform-adapters.md`（不在 `mission.json:24-34` 的 `allowed_paths` 内）。
- `skills/agent-mission-team/assets/examples/minimal-mission.json`（**刻意不动**，理由见 §13 P1）。
- `skills/agent-mission-team/assets/templates/` 下除 `HIRE.md` 外的既有模板。
- 任何 `missions/**` 路径（`IMPLEMENTATION-PACKET-001.md` 由 REV-05 写，不由 DEV-04 写）。

**两条"不需要改"的事实（别去改 package.json 证明）**：`package.json:files` 已含 `skills/agent-mission-team/assets/`（整目录），新增 `assets/roles/` 与 `HIRE.md` 会自动入包；`init_mission.py:TEMPLATES` 是显式白名单，新增模板不会改变它生成的工作区（`check_package.check_init` 不受影响）。

## 4. Schema 具体片段

### 4.1 顶层（`mission.schema.json`）

在 `properties` 中、`"assignments"` 之后（现 :143 之后）插入以下两块。**不要**把二者加入顶层 `required`（I1）。顶层 `additionalProperties: false`（现 :171）保持不变。

### 4.2 `hiring_policy`

```json
"hiring_policy": {
  "type": "object",
  "required": [
    "enabled",
    "report_to",
    "max_active",
    "max_per_mission",
    "roles_allowed",
    "write_allowlist",
    "default_timebox_hours",
    "require_owner_for_exceptions"
  ],
  "properties": {
    "enabled": {"type": "boolean"},
    "report_to": {"const": "owner-agent"},
    "max_active": {"type": "integer", "minimum": 1, "maximum": 20},
    "max_per_mission": {"type": "integer", "minimum": 1, "maximum": 20},
    "roles_allowed": {
      "type": "array",
      "minItems": 1,
      "maxItems": 10,
      "uniqueItems": true,
      "items": {"enum": ["ui", "architect", "dba"]}
    },
    "read_only_roles": {
      "type": "array",
      "maxItems": 10,
      "uniqueItems": true,
      "items": {"enum": ["ui", "architect", "dba"]}
    },
    "write_allowlist": {
      "type": "array",
      "maxItems": 20,
      "items": {
        "type": "string",
        "minLength": 1,
        "pattern": "^(?!/)(?!.*\\\\)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"
      }
    },
    "default_timebox_hours": {"type": "integer", "minimum": 1, "maximum": 40},
    "require_owner_for_exceptions": {"const": true}
  },
  "additionalProperties": false
}
```

要点：`report_to` 用 `const`（不是 `enum`）以强调唯一值；`require_owner_for_exceptions` 用 `const: true` 表示**协议不允许**「例外免审批」这一状态——例外只能通过重新审批 policy 表达，不是运行时开关；`write_allowlist` 可为空数组（空 = 全局只读，最强默认）；路径 pattern 与现有 `assignments[].skills[].path`（现 :132）**逐字相同**，禁止另造新 pattern。

### 4.3 `hires`

```json
"hires": {
  "type": "array",
  "minItems": 1,
  "maxItems": 20,
  "items": {
    "type": "object",
    "required": ["id", "role", "brief", "acceptance", "timebox_hours", "status"],
    "properties": {
      "id": {
        "type": "string",
        "minLength": 3,
        "maxLength": 32,
        "pattern": "^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$"
      },
      "role": {"type": "string", "minLength": 1},
      "brief": {
        "type": "string",
        "minLength": 1,
        "pattern": "^missions/[A-Za-z0-9][A-Za-z0-9_-]*/hires/HIRE-[0-9]{3}\\.md$"
      },
      "acceptance": {"type": "string", "minLength": 1},
      "assignment": {"type": "string", "minLength": 1},
      "read": {
        "type": "array",
        "maxItems": 10,
        "items": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?!.*\\\\)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"
        }
      },
      "write": {
        "type": "array",
        "maxItems": 10,
        "items": {
          "type": "string",
          "minLength": 1,
          "pattern": "^(?!/)(?!.*\\\\)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"
        }
      },
      "timebox_hours": {"type": "integer", "minimum": 1, "maximum": 40},
      "status": {"enum": ["active", "delivered", "dismissed"]},
      "evidence": {
        "type": ["string", "null"],
        "minLength": 1,
        "pattern": "^(?!/)(?!.*\\\\)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"
      },
      "dismissed_at": {"type": ["string", "null"], "minLength": 1}
    },
    "additionalProperties": false
  }
}
```

设计说明（DEV 不得自行简化）：

- `brief` 的 pattern 用 `[A-Za-z0-9][A-Za-z0-9_-]*` 表示 mission 目录段——**故意排除 `.`**，使 `..` 无法通过 pattern 层；validator 再补两条（相对路径 + 必须等于本 Mission 的 `hires/` 前缀）。
- `id` pattern 与既有 `team_manifest` 的 ID 风格一致（`ORCH-01`、`DEV-04`、`UI-SPEC-01`），且 protocol token 保持英文。
- `acceptance` 为**必填非空字符串**：这是对 Owner 建议形状的**唯一增补**，目的是让 PM Brief §5 / §7 指标 2「五件套 100%」可被机器判定（brief/acceptance/timebox/evidence/dismissal 缺一即 ERROR）。理由与风险见 §13 P2。
- `evidence` / `dismissed_at` 采用 `["string","null"]`：JSON Schema 的 `pattern`/`minLength` 只作用于字符串，`null` 合法；「何时必须非 null」由 validator 判断（跨字段约束）。
- `read` / `write` 为可选；缺省等价空数组（I6 默认只读）。
- `additionalProperties: false` 是 I5 的 schema 层保障；更友好的嵌套报错文案在 validator（H5）。

## 5. Validator 规则与错误文案

### 5.1 新增常量（`validate_mission.py`，插在现 :41 常量区）

```python
ROLE_VOCABULARY = {"ui", "architect", "dba"}
HIRE_STATUSES = {"active", "delivered", "dismissed"}
HIRING_POLICY_REQUIRED = {
    "enabled", "report_to", "max_active", "max_per_mission",
    "roles_allowed", "write_allowlist", "default_timebox_hours",
    "require_owner_for_exceptions",
}
HIRING_POLICY_ALLOWED = HIRING_POLICY_REQUIRED | {"read_only_roles"}
HIRE_REQUIRED = {"id", "role", "brief", "acceptance", "timebox_hours", "status"}
HIRE_ALLOWED = HIRE_REQUIRED | {"assignment", "read", "write", "evidence", "dismissed_at"}
NESTED_HIRING_FIELDS = {
    "hires", "hiring_policy", "subagents", "developer_subagents",
    "team_manifest", "assignments",
}
MAX_HIRES = 20
MAX_HIRE_PATHS = 10
MIN_TIMEBOX_HOURS = 1
MAX_TIMEBOX_HOURS = 40
HIRE_ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$")
BRIEF_PATH_RE = re.compile(r"^missions/([A-Za-z0-9][A-Za-z0-9_-]*)/hires/HIRE-[0-9]{3}\.md$")
```

同时：`TOP_ALLOWED = TOP_REQUIRED | {"created_at", "assignments", "hiring_policy", "hires"}`（现 :17）；文件头部 `import re`。

### 5.2 规则表（每条错误都带字段路径）

| # | 触发条件 | 错误文案（英文，含字段路径） |
|---|---|---|
| P1 | 有 `hires` 无 `hiring_policy` | `hires requires an approved hiring_policy in the same manifest` |
| P2 | `hiring_policy.enabled` 为 `false` 且存在 `hires` | `hiring_policy.enabled is false but hires are declared; remove hires or enable the policy` |
| P3 | `hiring_policy.report_to != "owner-agent"` | `hiring_policy.report_to must be 'owner-agent'` |
| P4 | `max_active` 非正整数 | `hiring_policy.max_active must be a positive integer` |
| P5 | `max_per_mission` 非正整数 | `hiring_policy.max_per_mission must be a positive integer` |
| P6 | `max_active > max_per_mission` | `hiring_policy.max_active (3) must not exceed hiring_policy.max_per_mission (2)` |
| P7 | `roles_allowed` 非非空去重字符串数组 | `hiring_policy.roles_allowed must be a non-empty list of unique role tokens` |
| P8 | `roles_allowed[i]` 不在 `ROLE_VOCABULARY` | `hiring_policy.roles_allowed[1] is not a supported role: 'qa' (supported: ['architect', 'dba', 'ui'])` |
| P9 | `read_only_roles` 不是 `roles_allowed` 子集 | `hiring_policy.read_only_roles must be a subset of hiring_policy.roles_allowed: ['qa']` |
| P10 | `write_allowlist[i]` 路径非法 | 复用 `check_skill_path` 三条文案，字段路径为 `hiring_policy.write_allowlist[0]` |
| P11 | `default_timebox_hours` 越界 | `hiring_policy.default_timebox_hours must be an integer between 1 and 40` |
| P12 | `require_owner_for_exceptions is not True` | `hiring_policy.require_owner_for_exceptions must be true` |
| P13 | `hiring_policy` 出现未知字段 | `hiring_policy has unknown fields: ['max_hires']` |
| P14 | `hiring_policy` 缺少必填字段 | `hiring_policy is missing required fields: ['enabled']` |
| H1 | `hires` 非数组 | `hires must be a list` |
| H2 | `hires` 空数组 | `hires must be a non-empty array` |
| H3 | `len(hires) > 20` | `hires must contain at most 20 specialists (got 21)` |
| H4 | 元素非对象 | `hires[0] must be an object` |
| H5 | 元素含 `NESTED_HIRING_FIELDS` | `hires[0] must not contain nested hiring or subagent fields ['hires']; specialists cannot hire or manage agents` |
| H6 | 元素含其他未知字段 | `hires[0] has unknown fields: ['perm']`（已从 H5 命中的字段中扣除，避免重复噪音） |
| H7 | `id` 非非空字符串 | `hires[0].id must be a non-empty string` |
| H8 | `id` 不匹配 `HIRE_ID_RE` | `hires[0].id must be an uppercase token like 'UI-SPEC-01': 'ui spec 1'` |
| H9 | `id` 重复 | `hires[1].id duplicates an earlier hire id: 'UI-SPEC-01'` |
| H10 | `id` 与 team agent ID 冲突 | `hires[0].id collides with a team agent ID declared in team_manifest: 'DEV-04'` |
| H11 | `role` 非非空字符串 | `hires[0].role must be a non-empty string` |
| H12 | `role` 不在 `hiring_policy.roles_allowed`（含不在 `ROLE_VOCABULARY` 的情况） | `hires[0].role is not in hiring_policy.roles_allowed: 'dba'` |
| H13 | `brief` 非相对路径 / 含 `..` / 反斜杠 | 复用 `check_skill_path` 三条文案，字段路径 `hires[0].brief` |
| H14 | `brief` 不在 `missions/<mission_id>/hires/` 且不匹配 `HIRE-00x.md` | `hires[0].brief must live under missions/ATO-2026-005/hires/ as HIRE-00x.md (got 'docs/brief.md')` |
| H15 | `acceptance` 非非空字符串 | `hires[0].acceptance must be a non-empty string` |
| H16 | `assignment` 存在但非非空字符串 | `hires[0].assignment must be a non-empty string` |
| H17 | `read`/`write` 非数组或元素非字符串 | `hires[0].write must be a list of repository-relative paths` |
| H18 | `read`/`write` 超过 10 条 | `hires[0].write must contain at most 10 paths (got 11)` |
| H19 | `read`/`write` 元素路径非法 | 复用 `check_skill_path` 文案，字段路径 `hires[0].write[0]` |
| H20 | 只读角色带非空 `write` | `hires[0].write must be empty because role 'architect' is listed in hiring_policy.read_only_roles` |
| H21 | `write[i]` 未被 `write_allowlist` 覆盖 | `hires[0].write[0] is not covered by hiring_policy.write_allowlist: 'src/server/**'` |
| H22 | `timebox_hours` 越界 | `hires[0].timebox_hours must be an integer between 1 and 40` |
| H23 | `status` 非法 | `hires[0].status must be one of 'active', 'delivered', 'dismissed': 'paused'` |
| H24 | active 数 > `max_active` | `hires has 3 active specialists, exceeding hiring_policy.max_active (2)` |
| H25 | 总条数 > `max_per_mission` | `hires has 4 entries, exceeding hiring_policy.max_per_mission (3)` |
| H26 | `status == "dismissed"` 且 `dismissed_at` 为 null/缺失 | `hires[0].dismissed_at must be an ISO-8601 timestamp when status is 'dismissed'` |
| H27 | `status != "dismissed"` 但 `dismissed_at` 非 null | `hires[0].dismissed_at must be null unless status is 'dismissed'` |
| H28 | `dismissed_at` 非 null 但不是带时区的 ISO-8601 | `hires[0].dismissed_at must be an ISO-8601 timestamp` / `… must include a timezone offset` |
| H29 | `status == "delivered"` 且 `evidence` 为 null/缺失 | `hires[0].evidence must be a repository-relative path when status is 'delivered'` |
| H30 | `status != "delivered"` 但 `evidence` 非 null | `hires[0].evidence must be null unless status is 'delivered'` |
| H31 | `evidence` 非 null 但路径非法 | 复用 `check_skill_path` 文案，字段路径 `hires[0].evidence` |
| H32 | `assignment` 有值但 Manifest 无 `assignments` | `hires[0].assignment requires assignments to be declared in the same manifest` |
| H33 | `assignment` 指向不存在的 task id | `hires[0].assignment does not reference a declared assignment id: 'TASK-999'` |
| H34 | `hires[i]` 缺少必填字段 | `hires[0] is missing required fields: ['acceptance']` |
| A1 | `assignments[i].owner` 既不在 team ID 也不在 hire ID（**文案更新**） | `assignments[0].owner is not an approved team agent or hire ID: 'UI-SPEC-99'` |

补充约定：

- **P1 优先级最高**：`hires` 存在而 `hiring_policy` 缺失时，只报 P1 一条，不再对每个 hire 报 P3/H11/H12 等衍生错误（避免错误风暴；`policy` 缺失时 P4–P12 也不跑）。实现建议：`check_hiring` 首行判断后 `return set()`。
- `hiring_policy` 存在但 `hires` 缺失：完全合法（先批 policy、后加 hire 是正常流程）。
- `hiring_policy.enabled == false` 且无 `hires`：合法（显式关闭能力）。
- A1：`approved_ids` 与 `hire_ids` 合并后再传给 `check_assignments`；合并后**去重**，`owner` 命中任一集合即通过。
- 跨字段约束（`max_active` vs `max_per_mission`、只读角色 vs write、allowlist 覆盖、status vs evidence/dismissed_at）**只能**在 validator 实现，schema 不必也无法表达——两侧语义以本表为准。
- 类型守卫：`hiring_policy` 非对象时用既有 `check_dict` 报 `hiring_policy must be an object`；`hires` 非列表时为 H1。两者都视为「policy 不可用」，不再继续下钻（与 P1 同策略）。
- 缺失必填字段（P14/H34）与未知字段（P13/H6）都是 **schema/validator 双写**：schema 用 `required` + `additionalProperties: false`，validator 用 `HIRING_POLICY_REQUIRED`/`HIRING_POLICY_ALLOWED`/`HIRE_REQUIRED`/`HIRE_ALLOWED`，由测试 #33 保证两侧集合相等。
- 所有新增错误一律走 `errors.append(...)`，**不** `raise`、**不** 早退（除 P1 与类型守卫两处特例），使单次运行能报出全部问题。

### 5.3 `write_allowlist` 覆盖算法（H21）

`write_allowlist` 与 `hires[].write` 都允许 `**` 通配。为避免过度工程，采用**两条充分规则**（保守方向：宁可误拒，不可误放）：

```python
def is_write_allowed(path: str, allowlist: list[str]) -> bool:
    for entry in allowlist:
        if path == entry:
            return True
        if entry.endswith("/**"):
            prefix = entry[:-3]
            if path == prefix or path.startswith(prefix + "/"):
                return True
    return False
```

- 命中：`src/ui/**` ⊇ `src/ui/**`、`src/ui/pages/a.tsx`。
- 不命中（会被拒，即使语义上"看起来"更窄）：`src/*/ui`、`**/ui/**`、`src/ui`（相对 `src/ui/**`）。文档必须写明这条保守规则，避免使用者以为支持完整 glob。

### 5.4 实现骨架与插入点

```python
# 新增（放在 check_skill_path 之后）
def check_timestamp(value: Any, where: str, errors: list[str]) -> None:
    """Generalize the existing created_at timestamp check."""

def collect_assignment_ids(value: Any) -> set[str]:
    """Best-effort task-id set; tolerant of malformed assignments."""

def covered_by_allowlist(path: str, allowlist: list[str]) -> bool: ...

def check_hiring_policy(policy: Any, errors: list[str]) -> dict: ...

def check_hires(mission: dict, values: Any, team_ids: set[str],
                assignment_ids: set[str], policy: dict,
                errors: list[str]) -> set[str]:
    """Validate hires and return the set of valid hire IDs."""
```

在 `validate()` 内的具体改动：

1. 现 :178 附近：`check_created_at` 改为调用 `check_timestamp(value, "created_at", errors)`（文案逐字不变，避免无谓回归）。
2. 现 :242-244：

```python
    approved_ids = set(nonempty_ids)
    assignment_ids = collect_assignment_ids(mission.get("assignments"))
    hire_ids = check_hiring(mission, approved_ids, assignment_ids, errors)   # 新增
    if "assignments" in mission:
        check_assignments(mission["assignments"], approved_ids | hire_ids, errors)
```

   其中 `check_hiring` 负责 P1–P14、H1–H34 的调度（读 `mission.get("hiring_policy")` 与 `mission.get("hires")`，两者都缺失时直接 `return set()`，保证 I1）。
3. `check_assignments` 的 `owner` 分支（现 :122-126）文案改为 5.2 的 A1。
4. 函数签名保持 `validate(mission: dict) -> list[str]` 不变——`check_package.py:validate` 与测试都依赖它。

错误累积风格必须与既有代码一致：只 append 字符串，`main()` 统一打印 `ERROR: {msg}`，退出码 1；不抛异常、不提前 return（除 P1 的特例）。

## 6. 测试矩阵

### 6.1 现有 9 条不回归（基线证据：Ran 9 tests, OK）

| 类 | 方法 |
|---|---|
| `AssignmentValidationTest` | `test_accepts_valid_assignments_and_legacy_manifest`、`test_rejects_invalid_mode`、`test_rejects_absolute_path`、`test_rejects_parent_directory_segment`、`test_rejects_missing_mode_or_reason`、`test_rejects_duplicate_skill_path`、`test_rejects_duplicate_task_id`、`test_rejects_unknown_skill_field`、`test_rejects_more_than_ten_skills` |

**约束**：这 9 个方法体一字不改。允许的最小重构仅两处：(a) 把 `AssignmentValidationTest.assert_error`（现 :41-47）上移为共享基类 `_MissionTestCase`，让新测试复用；(b) `base_mission()` 追加 `mission.pop("hires", None)` 与 `mission.pop("hiring_policy", None)`，使 helper 不受示例文件未来变动影响。

### 6.2 测试 helper（追加到现 :38 之后）

```python
def hiring_policy(**overrides) -> dict:
    """Owner-approved default policy: D4 numbers, owner-agent reporting."""

def hire(hire_id="UI-SPEC-01", role="ui", status="active", **overrides) -> dict:
    """One valid hire; overrides replace individual fields."""

def mission_with_hiring(policy=None, hires=None, assignments=None) -> dict:
    """Base mission + optional hiring blocks; None means 'omit the key'."""
```

默认值（与 §4、D4 对齐）：`hiring_policy()` → `{"enabled": True, "report_to": "owner-agent", "max_active": 2, "max_per_mission": 5, "roles_allowed": ["ui", "architect", "dba"], "read_only_roles": ["architect", "dba"], "write_allowlist": ["src/ui/**"], "default_timebox_hours": 8, "require_owner_for_exceptions": True}`；`hire()` → `{"id": "UI-SPEC-01", "role": "ui", "brief": "missions/DEMO-M-001/hires/HIRE-001.md", "acceptance": "pytest -q web/tests", "read": ["src/ui/**"], "write": ["src/ui/**"], "timebox_hours": 8, "status": "active", "evidence": None, "dismissed_at": None}`（`brief` 里的 mission 目录必须等于示例 Manifest 的 `mission_id`：`DEMO-M-001`，否则 H14 会触发——**因此 `hire()` 的默认 `brief` 用 `missions/DEMO-M-001/hires/HIRE-001.md`**）。

### 6.3 新增 33 条 `HiringValidationTest`

| # | 方法名 | 输入 | 期望（`assert_error` 片段 / `assert ok`） |
|---|---|---|---|
| 1 | `test_accepts_legacy_manifest_without_hiring` | `base_mission()` | `[]` |
| 2 | `test_accepts_policy_without_hires` | `mission_with_hiring(policy=hiring_policy(), hires=None)` | `[]` |
| 3 | `test_accepts_hire_with_owner_hire_id` | policy + 1 hire + `task([], owner="UI-SPEC-01")` | `[]`（A1 并集正例） |
| 4 | `test_rejects_hires_without_policy` | `mission_with_hiring(policy=None, hires=[hire()])` | `hires`、`hiring_policy` |
| 5 | `test_rejects_hires_when_policy_disabled` | `hiring_policy(enabled=False)` + 1 hire | `hiring_policy.enabled`、`false` |
| 6 | `test_rejects_unsupported_role_in_policy` | `roles_allowed=["ui", "qa"]`（policy 侧词表外） | `hiring_policy.roles_allowed`、`not a supported role` |
| 7 | `test_rejects_role_outside_roles_allowed` | `roles_allowed=["ui"]`，hire `role="dba"` | `hires[0].role`、`roles_allowed` |
| 8 | `test_rejects_report_to_parent_developer` | `hiring_policy(report_to="parent-developer")` | `hiring_policy.report_to`、`owner-agent` |
| 9 | `test_rejects_read_only_roles_not_subset` | `read_only_roles=["qa"]` | `hiring_policy.read_only_roles`、`subset` |
| 10 | `test_rejects_max_active_above_max_per_mission` | `max_active=4, max_per_mission=2` | `hiring_policy.max_active`、`max_per_mission` |
| 11 | `test_rejects_policy_bad_timebox` | `default_timebox_hours=0` | `hiring_policy.default_timebox_hours`、`1` |
| 12 | `test_rejects_allowlist_absolute_path` | `write_allowlist=["/etc"]` | `hiring_policy.write_allowlist`、`absolute` |
| 13 | `test_rejects_missing_required_and_unknown_fields` | 三个子例：(a) policy + `{"max_hires": 5}`；(b) policy 删掉 `enabled`；(c) hire 删掉 `acceptance` | (a) `hiring_policy`、`unknown fields`；(b) `hiring_policy`、`missing required`；(c) `hires[0]`、`missing required` |
| 14 | `test_rejects_duplicate_hire_id` | 两个 `hire()` | `hires[1].id`、`duplicates` |
| 15 | `test_rejects_hire_id_colliding_with_team_agent` | `hire(hire_id="DEV-04")` | `hires[0].id`、`team agent` |
| 16 | `test_rejects_invalid_hire_id_token` | `hire(hire_id="ui spec 1")` | `hires[0].id`、`uppercase` |
| 17 | `test_rejects_absolute_brief_path` | `brief="/etc/brief.md"` | `hires[0].brief`、`absolute` |
| 18 | `test_rejects_brief_parent_segment` | `brief="../brief.md"` | `hires[0].brief`、`'..'` |
| 19 | `test_rejects_brief_outside_mission_hires` | `brief="docs/brief.md"` | `hires[0].brief`、`missions/` |
| 20 | `test_rejects_invalid_status` | `status="paused"` | `hires[0].status`、`'active'` |
| 21 | `test_rejects_more_active_than_max_active` | `max_active=2` + 3 个 active hire（不同 id） | `hiring_policy.max_active`、`active` |
| 22 | `test_rejects_more_than_max_per_mission` | `max_per_mission=2` + 3 个 hire（其中 1 个 dismissed 且带 `dismissed_at`） | `hiring_policy.max_per_mission` |
| 23 | `test_rejects_write_for_read_only_role` | `hire(role="architect", write=["src/ui/**"])` | `hires[0].write`、`read-only` |
| 24 | `test_rejects_write_outside_allowlist` | `write=["src/server/**"]`，allowlist `["src/ui/**"]` | `hires[0].write[0]`、`write_allowlist` |
| 25 | `test_accepts_write_inside_allowlist_prefix` | `write=["src/ui/pages/a.tsx"]` | `[]` |
| 26 | `test_rejects_dismissed_without_dismissed_at` | `status="dismissed", dismissed_at=None` | `hires[0].dismissed_at`、`dismissed` |
| 27 | `test_rejects_dismissed_at_on_active_hire` | `status="active", dismissed_at="2026-12-02T08:00:00+08:00"` | `hires[0].dismissed_at`、`unless` |
| 28 | `test_rejects_delivered_without_evidence` | `status="delivered", evidence=None` | `hires[0].evidence`、`delivered` |
| 29 | `test_rejects_assignment_reference_to_unknown_task` | `hire(assignment="TASK-999")` + 1 assignment | `hires[0].assignment`、`TASK-999` |
| 30 | `test_rejects_assignment_reference_without_assignments` | `hire(assignment="TASK-001")`，无 assignments | `hires[0].assignment`、`assignments` |
| 31 | `test_rejects_owner_not_in_team_or_hires` | `task([], owner="UI-SPEC-99")` + 1 hire | `assignments[0].owner`、`UI-SPEC-99` |
| 32 | `test_rejects_nested_hiring_fields` | `hire()` + `{"hires": [...]}`；另放宽一个 `{"subagents": []}` | `hires[0]`、`nested`（两例各断言一次，`subagents` 例再断言 `subagents`） |
| 33 | `test_schema_matches_validator_contract` | 读 `mission.schema.json` | 非 `assert_error`，四条 `assertEqual`/`assertIs`：`set(hires.items.required) == HIRE_REQUIRED`、`hires.items.additionalProperties is False`、`set(hiring_policy.required) == HIRING_POLICY_REQUIRED`、`hiring_policy.additionalProperties is False`；失败消息 `schema and validator disagree` |

补充（计入 33 之内的子断言，不另立方法）：#32 同时覆盖 `hires` 与 `subagents` 两个嵌套字段；#33 是 schema/validator 防漂移闸门（`check_package.py` 只校验示例 Manifest，不覆盖 hiring 分支，故此测试是唯一的 CI 级 schema 保护，见 §13 R8）。

**测试计数口径**：现有 9 + 新增 33 = **42**，全部在同一文件，`python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` 输出 `Ran 42 tests`。新增测试只用标准库（`json`、`re`、`unittest`、`pathlib`），不引入 `jsonschema` 等第三方包。

## 7. 文档改动

语言规则：三个 `.md` 与模板沿用文件现有语言（**英文**）；代码、字段名、错误文案、protocol token 一律英文；本 Packet 为中文。

### 7.1 `references/mission-reference.md`

1. 现 :23「Optional metadata」句补一句：`hiring_policy` and `hires` are also optional; manifests without them stay valid.
2. `## Team manifest`（:57-77）后加一段**两类角色对照**（I3 的文档锚点）：

   | | Developer Sub-Agent | Specialist (temporary hire) |
   |---|---|---|
   | Declared in | `team_manifest.developer_subagents` | `hires[]` |
   | Reports to | `subagents_report_to` → `parent-developer`（const） | `hiring_policy.report_to` → `owner-agent`（const） |
   | Lifetime | Mission 期间常设 | 单次 hire，交付或解散即终止，ID 不复用 |
   | Hiring authority | Parent Developer 在被批准的 Team Manifest 内 | Owner-Agent 在已批准 `hiring_policy` 额度内 |
   | Typical work | 实现任务（写代码） | 跨专业窄任务（UI 改版、架构 ADR、DB 迁移方案） |

3. `## Assignments` 的 `owner` 规则（:119）改为：`owner` is optional. When set it must be an Agent ID declared in `team_manifest` **or a hire ID declared in `hires`**.
4. 新增 `## Hiring policy and hires (optional)`，含：两个完整 JSON 示例（policy + 一个 active hire + 一个 delivered hire）、逐字段表格（字段 / 类型 / 必填 / 约束 / 含义）、规则清单（对应 §5.2 的 P/H 组，用自然语言）、`write_allowlist` 覆盖算法（§5.3 的两条规则 + 正反例）、状态机（`active → delivered`、`active → dismissed`；`delivered`/`dismissed` 为终态；ID 不复用）。
5. 结尾追加一句与 :126 对称的声明：`hires[].write` only declares intent. Actual permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox. Specialists never push, merge, or hold production credentials.

### 7.2 `references/operating-model.md`

1. TOC（:5-10）加 `- Specialist lane (temporary hires)`。
2. Team topology（:14-26）改为在 Owner-Agent 下并列两条线：

```text
Human Owner
  |
Owner-Agent
  |
Mission Team
  |-- Discovery lane
  |-- Review lane
  |-- Delivery lane
  |     |
  |   Parent Developer
  |     `-- Developer Sub-Agents (0..N, one level)
  `-- Specialist lane (0..N temporary hires, one level)
        `-- report_to: owner-agent
```

3. Authority 表（:32-38）加两行：`Specialist | One timeboxed narrow deliverable inside the hire brief | Everything else to the Owner-Agent`；`Owner-Agent` 行的 Must escalate 补 `hiring outside the approved hiring_policy`。
4. 新增 `## Specialist lane (temporary hires)` 小节，内容：
   - **When to hire**：先问现有 lane 能否覆盖；小任务不 hire（brief §8.4）。
   - **Authority**：policy 内自主；超额/越角色/越写路径/超 timebox 一律升级 Owner（重新审批 policy，不存在运行时例外开关）。
   - **Reporting**：`hiring_policy.report_to: "owner-agent"`；专家不向 Parent Developer、Review、其他专家或用户汇报。与 Developer Sub-Agent 的对照见 `mission-reference.md`。
   - **Permission model**：默认只读；写仅限 `write_allowlist` 覆盖的路径与 brief 声明；`write` 是声明不是授权；专家永不 push/merge、永不持有生产凭据。
   - **Dismissal**：`status: dismissed` + `dismissed_at` + 移交说明（交给谁、还剩什么、证据在哪）；ID 不复用；交付用 `status: delivered` + `evidence`。
   - **Timebox**：超过 `policy.default_timebox_hours` 需 Owner 记录例外（DECISION）。
5. Developer Sub-Agent rules（:53-61）开头加一句区分：these rules cover Developer Sub-Agents only; specialists follow the Specialist lane.
6. Metrics（:74-83）加三条：hires per Mission、write-boundary violations (target 0)、timebox hit or escalated on time。

### 7.3 `SKILL.md`

在 `## Non-negotiable boundaries`（:35-45）追加 4 条硬规则（**英文，与现有条目同句式**）：

```
- No hire without an approved `hiring_policy`; a hire that exceeds its quotas, roles, or write allowlist is an Owner escalation, not a runtime exception.
- A Specialist reports only to the Owner-Agent through `hiring_policy.report_to`; it never reports to a Parent Developer and never hires or spawns agents of its own.
- Specialists never push, merge, create remote MRs/PRs, or hold production credentials; `hires[].write` declares intent and never grants permission.
- A hire ends with `status: delivered` plus evidence or `status: dismissed` plus `dismissed_at` and a handover; hire IDs are never reused.
```

另三处小改：`Core model`（:26-33）在 Parent Developer 条目后加 `**Specialist**` 一条（temporary, one level, reports to Owner-Agent, dismissed at the end of the timebox）；`Role routing`（:71-81）加 `[Hiring templates](assets/roles/)`；`Scripts`（:83-86）把 `validate_mission.py` 那句补上 `and optional hiring_policy/hires`。注意 `check_package.check_frontmatter` 禁止 SKILL.md 出现 `TODO`。

### 7.4 `assets/templates/HIRE.md`（新增）

```text
# Specialist Hire {{HIRE_ID}}

[HIRE={{HIRE_ID}}][ROLE={{ROLE}}][REPORT=owner-agent][TYPE=HIRE]
Mission:
Hire ID:
Role:
Owner request (why a specialist instead of an existing lane):
Assignment (task id or none):
Brief version and date:
Read paths:
Write paths (declaration only; never authorization):
Forbidden actions:
Deliverables:
Acceptance command:
Timebox and timezone:
Evidence to return:
Stop conditions:
Dismissal and handover:
```

正文后附三小节：`## Permission note`（write=声明；无 push/merge/凭据）、`## Reporting`（只向 Owner-Agent；不向其他角色）、`## Recorded in`（`hiring_policy` 与 `hires[]` 的字段一一对应，指向 `mission.json`）。

### 7.5 三个岗位模板（`assets/roles/`，新增）

统一结构：`Scope` / `Default permissions` / `Default timebox` / `Deliverables` / `Acceptance` / `Stop conditions` / `Forbidden` / `Prompt`（`text` 代码块）。角色差异：

| | `ui.md` | `architect.md` | `dba.md` |
|---|---|---|---|
| Default permission | write，仅限 policy `write_allowlist`（示例 `src/ui/**`） | 只读（`read_only_roles`） | 只读（`read_only_roles`） |
| Timebox | 8h | 8h | 8h |
| Deliverables | 页面 diff + 截图对比 + build log + a11y 记录 | ADR（≥2 方案、决策矩阵、迁移顺序、回滚）、风险清单 | explain before/after、迁移与回滚 SQL、staging 证据 |
| Acceptance | build 通过、3 页视觉对比、无越界文件 | Review 接受 ADR、代码 diff 为空 | 回滚演练成功、无生产连接、迁移由人类执行 |
| Stop conditions | 需要改路由/API、design token 缺失、需求歧义 | 结论需要改代码才可验证、约束缺失 | 需要生产凭据或生产写、schema 未脱敏 |
| 明确禁止 | 改路由/API/后端、改 design token 版本之外的文件 | 写任何产品代码 | 连接生产库、持有凭据、执行迁移 |

`Prompt` 块必须包含：`report only to the Owner-Agent`、`never push, merge, or open a remote MR/PR`、`stop and return BLOCKED with a concrete counterexample`、`return the deliverables listed in HIRE-00x.md with evidence paths`。只读角色再加一句：artifacts are returned to the Owner-Agent, which records them; the specialist writes nothing.

## 8. 特别标注（必须原样进入文档，不得弱化）

1. **`write` 只是声明，不是授权。** 真实权限来自 `autonomy` + `scope.allowed_paths` + 宿主 sandbox。validator 通过 ≠ 有权写盘。与 `mission-reference.md:126` 同口径。
2. **专家永不 push / merge / 创建远程 MR/PR**（`SKILL.md:43` 既有边界对专家同样成立并加强）。写权限专家的产出是本地 commit/分支 + 由 Owner-Agent 集成交付。
3. **DBA 与架构师默认只读**：`read_only_roles` 默认 `["architect", "dba"]`，其 `write` 必须为空；只读专家的产出**由 Owner-Agent 代为落盘**（专家自己不写文件）。
4. **生产凭据一律禁止**：不写进任何字段（schema 无凭据字段是刻意的），不能通过 policy 授权。
5. **专家不嵌套**：不得雇佣、不得创建 subagent（H5 拒绝，文档重复声明）。

## 9. 验收命令

在 worktree 根 `<repo>/.worktrees/ato-2026-005` 执行，全部必须通过：

```bash
# 1. 单测：42 条全绿（9 旧 + 33 新）
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v

# 2. 真实 Manifest 向后兼容（本 Mission 的 mission.json 未改、无 hiring 字段，必须仍 OK）
#    注意：worktree 内没有 missions/（.gitignore:6 忽略，属主工作区本地状态），必须用主工作区绝对路径
python3 skills/agent-mission-team/scripts/validate_mission.py <repo>/missions/ATO-2026-005/mission.json

# 3. 示例 Manifest 未被破坏
python3 skills/agent-mission-team/scripts/validate_mission.py skills/agent-mission-team/assets/examples/minimal-mission.json

# 4. schema 是合法 JSON
python3 -m json.tool skills/agent-mission-team/references/mission.schema.json > /dev/null

# 5. 包级 CI（含 npm pack 文件清单、示例校验、init 冒烟、CodeBuddy 安装器）
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py

# 6. 变更面只允许 §3 的 10 个文件（新增文件计入）
git status --porcelain
git diff --stat

# 7. CLI 负例：有 hires 无 policy → 退出码 1 且带字段路径
tmp="$(mktemp -d)"; python3 - "$tmp/m.json" <<'PY'
import json, sys
m = json.load(open("skills/agent-mission-team/assets/examples/minimal-mission.json"))
m["hires"] = [{"id": "UI-SPEC-01", "role": "ui",
               "brief": "missions/DEMO-M-001/hires/HIRE-001.md",
               "acceptance": "make check", "timebox_hours": 8, "status": "active"}]
json.dump(m, open(sys.argv[1], "w"), ensure_ascii=False)
PY
python3 skills/agent-mission-team/scripts/validate_mission.py "$tmp/m.json"; echo "exit=$?"   # 期望 exit=1 且含 "hiring_policy"

# 8. 文档一致性 grep（每项必须命中/不得命中）
grep -n "subagents_report_to" skills/agent-mission-team/references/mission.schema.json   # 仍为 const parent-developer
grep -c "owner-agent" skills/agent-mission-team/references/mission-reference.md          # >= 2
grep -n "hiring_policy" skills/agent-mission-team/SKILL.md                               # >= 2
grep -rn "TODO" skills/agent-mission-team/SKILL.md                                       # 无输出
grep -rn "reports to.*parent-developer" skills/agent-mission-team/assets/roles/          # 无输出
```

判定：1–5 全部退出码 0；6 只列出 §3 的 10 个路径（`missions/` 在 worktree 不存在，因此不会出现在 `git status`）；7 为 1；8 符合注释。任何一项不符 → DEV-04 报 BLOCKED，不得自行放宽规则。

## 10. 停止条件（DEV-04 需 BLOCKED 的情形）

1. 某条规则需要 Manifest 之外的信息（文件是否存在、git 历史、token 用量）→ **不要发明 `--check-files` 或新参数**，报 BLOCKED，交 REV-05 决定是否降级为文档规则。
2. 为了通过测试必须修改 §6.1 的 9 个既有测试方法 → BLOCKED（说明规则设计伤到了既有语义）。
3. 为了通过 `check_package.py` 必须改 §3 禁区（尤其 `package.json` / `check_package.py` / 示例 Manifest）→ BLOCKED，由 ORCH-01 走 scope 变更。
4. `npm pack` 未自动收录 `assets/roles/` 或 `assets/templates/HIRE.md` → 报 BLOCKED 并附 `npm pack --dry-run --json` 输出（禁止改 `package.json` 绕过）。
5. 发现 schema 与 validator 无法达成一致语义（例：某约束 JSON Schema 可表达但 Python 侧判定不可行）→ BLOCKED，附最小反例。
6. 需要修改 `team_manifest.subagents_report_to` 才能让专家通过校验 → **直接拒绝并 BLOCKED**（I3/I4 核心，做错等于推翻 D2）。

## 11. 残余风险

| # | 风险 | 影响 | 缓解 |
|---|---|---|---|
| R1 | `write` 仅是声明，validator 通过不等于有权写 | 越权需靠宿主 sandbox 拦截 | 文档硬规则 + Review 抽检；指标「越权写入 0」 |
| R2 | validator 静态校验：`brief` / `evidence` 路径**不检查存在性** | 可引用不存在的简报而通过 | 与既有「不校验 Skill 目录存在」保持一致；Review 在 verify 阶段人工点名 |
| R3 | `write_allowlist` 覆盖算法保守（仅精确匹配或 `dir/**` 前缀） | `src/*/ui`、`**/ui/**` 会被误拒 | 文档给正反例；误拒是安全方向，必要时让 policy 用更宽的字面前缀 |
| R4 | `timebox_hours > default_timebox_hours` 属于例外，但**无字段记录例外审批** | 例外不可机器审计，PM Brief 指标 4 只能人工统计 | 依赖 DECISION-00x 记录；列为 Should（后续可加 `exception_decision` 字段） |
| R5 | `max_active` 与 `team_manifest.max_concurrent_agents` 语义独立、不交叉校验 | 可能同时"满编"导致宿主过载 | 明确两者计数对象不同（hire vs team agent）；真并发由宿主限制 |
| R6 | `acceptance` 只是非空字符串，质量不可校验 | 形式上满足「五件套」，实质可能空泛 | Review 抽检 + HIRE 模板强制写「可执行的验收命令」 |
| R7 | 只读专家仍可读取仓库任意路径（read 无 allowlist） | 只读也可能带走数据 | PM Brief §8.5 已承认；靠简报约束 + sandbox + 脱敏 |
| R8 | `check_package.py` 只校验示例 Manifest，hiring 分支不进 CI 的 schema-示例闭环 | schema 漂移只能靠测试 #33 兜 | #33 做 required/additionalProperties 对齐；若 Owner 要求更强闭环见 §13 P1 |
| R9 | 岗位模板是「组织记忆」，但角色泛滥风险仍在 | 什么都像需要专家 | policy 上限 + 指标 hires/Mission + 模板复用要求 |

## 12. 交接顺序（Owner-Agent → Review → Delivery）

1. ORCH-01 记录 VERIFY-PLAN 批准（Gate 2），把本 Packet 摘要投到 TASK-001。
2. DEV-04 在 worktree `mission/ATO-2026-005/specialist-hiring` 实施（该 worktree 不含 `missions/`，属主工作区本地状态），顺序建议：schema → validator → 测试（先红后绿）→ 文档 → 模板。
3. DEV 交付时必须附：42 条测试输出、`check_package.py` 输出、`git status --porcelain`（只含 10 个文件）、`npm pack --dry-run --json` 中 `assets/roles/` 与 `assets/templates/HIRE.md` 的条目。
4. REV-05 复核 diff、负例路径（P1/P2/H5/H21/H29）、文档三类角色对照是否清楚，再出 VERIFY-PLAN 结论。

## 13. 需 ORCH-01 / Owner 先决的条件

| # | 事项 | 我的建议 | 若不确认的后果 |
|---|---|---|---|
| P1 | `assets/examples/minimal-mission.json` 是否加 hiring 示例 | **不加**（保持"最小示例"与 `check_package` 现有语义；hiring 的 schema 保护由测试 #33 承担）。若 Owner 要 CI 级"示例即契约"，需改 `check_package.py`（本 Mission 禁区）→ 必须 scope 变更 | 不加：R8 留存；加了：CI 冒烟与 `check_init` 对比面扩大，且示例不再"最小" |
| P2 | `hires[].acceptance` 是否保留为必填 | **保留**（满足 PM Brief §5 与 §7 指标 2「五件套」）。它与 Owner 建议形状相比是唯一新增字段 | 去掉：指标 2 无法机器判定，`delivered` 之前无验收锚点 |
| P3 | 角色词表是否封闭为 `{ui, architect, dba}` | **封闭**：新增角色 = 模板 + schema enum + validator 常量 + 文档，属审批事件 | 放开：角色泛滥（brief §8.1），且 `ROLE_VOCABULARY` 与模板会脱钩 |
| P4 | hire ID 大写 token + 不得与 team agent ID 冲突 | **采纳**（消除 `assignments.owner` 并集歧义） | 冲突时 owner 指向不明确，审计无法回放 |
| P5 | 专家是否计入 `team_manifest.max_concurrent_agents` | **不计入**（独立命名空间，D2）；宿主并发另行约束 | 若 Owner 要求计入，需加一条跨字段规则（与 P6 同级的跨字段约束），DEV 需追加 2 条测试 |

以上 P1–P5 均不阻塞 DEV-04 按本 Packet 开工（默认取「我的建议」）；若 Owner 改判 P1/P5，按 §10 第 3 条走 BLOCKED + scope/规则变更，不要边做边改语义。
