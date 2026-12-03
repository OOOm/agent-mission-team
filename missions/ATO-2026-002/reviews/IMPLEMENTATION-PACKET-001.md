# Implementation Packet 001 — Mission Manifest `assignments`

| 项 | 值 |
| --- | --- |
| Mission | `ATO-2026-002`（status=approved，autonomy=A1，risk_level=low） |
| 基线 | `main@cc0738c`（干净；`missions/` 与 `docs/agent-team-os-plan.html` 为本地未跟踪工件） |
| 实现分支 / 工作树 | `mission/ATO-2026-002/skill-assignments` / `.worktrees/ato-2026-002` |
| 编写 | REV-02（Review lane） |
| 实现 | DEV-02（Parent Developer；`developer_subagents: []`，本 Mission 无 Sub-Agent） |
| 依据 | `missions/ATO-2026-002/mission.json`、`docs/agent-team-os-plan.html` §04/§05、REV-02 任务书 |
| 状态 | **READY FOR IMPLEMENTATION** |

设计已锁定，Developer 按本 Packet 实现；**不得自行扩架构或改错误文案**。包内所有代码片段与消息字符串均已用同一逻辑在仓库外的临时目录做过验证（9 个 unittest 全绿、示例 Manifest 通过、`check_package.py` 的 schema 子校验为空错误、旧 Manifest 全部通过）。

## 0. 开工前置提醒

- **P1（流程记录）**：`missions/ATO-2026-002/decisions/DECISION-001.md` 与 `reviews/VERIFY-PLAN-001.md` 目前仍是空模板。若 ORCH-01 按 `SKILL.md` 的「No implementation before a recorded DECISION and VERIFY-PLAN approval」严格执行，这两份工件需先补录并标记批准。REV-02 只被授权写本 Packet，无权代写。是否构成阻塞由 ORCH-01 判定。
- **P2（基线）**：开工前在 `.worktrees/ato-2026-002` 执行 `git status --short`，必须干净或只有本 Mission 的允许文件；HEAD 必须是 `cc0738c`（或 ORCH-01 明确记录的 rebase 后提交）。
- **P3（范围）**：实现改动只允许落在下面 §1.1 的 7 个文件；本 Packet 是第 8 个受控工件（`missions/ATO-2026-002/` 在 `scope.allowed_paths` 内），不计入实现 diff。

---

## 1. Invariants 与不可违反的边界

### 1.1 允许改动的文件（7 个，单写者 = DEV-02）

| # | 文件 | 动作 | 用途 |
| --- | --- | --- | --- |
| F1 | `skills/agent-mission-team/references/mission.schema.json` | 修改 | 新增 `assignments` schema |
| F2 | `skills/agent-mission-team/scripts/validate_mission.py` | 修改 | 新增常量、函数、调用点 |
| F3 | `skills/agent-mission-team/assets/examples/minimal-mission.json` | 修改 | 加 2 个任务示例 |
| F4 | `skills/agent-mission-team/references/mission-reference.md` | 修改 | 字段语义与规则 |
| F5 | `skills/agent-mission-team/SKILL.md` | 修改 | 边界规则 + 脚本说明 |
| F6 | `skills/agent-mission-team/assets/templates/ASSIGNMENT.md` | 修改 | 模板加 Skill 字段 |
| F7 | `skills/agent-mission-team/scripts/test_validate_mission.py` | **新增** | 1 正向 + 8 负向 unittest |

### 1.2 硬性约束

- **I1 无新依赖**：测试只用标准库 `unittest` / `json` / `sys` / `pathlib`；validator 不得引入 `jsonschema` 或任何第三方包。
- **I2 无运行时**：不写调度器、不写权限执行、不加 CLI 参数、不改 `init_mission.py`。`assignments` 是**声明**，不是授权。
- **I3 向后兼容**：`assignments` 可选；不带该字段的旧 Manifest（`missions/ATO-2026-001`、`ATO-2026-002`、`init_mission.py` 生成的草稿）必须继续通过。`TOP_REQUIRED` 不变。
- **I4 不检查 Skill 是否存在**：validator 不碰文件系统，不按 `path` 探测目录；存在性留给父 Agent 装载时报告。
- **I5 错误必须带字段路径**：所有新增错误消息必须含 `assignments[...]` / `assignments[...].skills[...].<field>`；测试按本 Packet 的字符串断言。
- **I6 schema 与 validator 语义一致**：两边都要求显式 `mode`；两边都规定任务上限 20、单任务 Skill 上限 10、`additionalProperties: false`。
- **I7 不得触碰**：`bin/`、`package.json`、`README.md`、`scripts/check_package.py`、`scripts/init_mission.py`、`.github/`、`docs/`、`cordis.patch.yml`、`locale/`、`agents/`。
- **I8 交付纪律**：只在 worktree 内改；不 push、不建远端分支、不在本 Mission 内提交（提交策略由 ORCH-01 统一决定）；不修改 `missions/` 下其他文件。
- **I9 无子 Agent**：`developer_subagents: []`，DEV-02 本人实现，不再外包。
- **I10 语言**：代码注释 `match-file`（英文）；文档沿用各文件现有语言（F4/F5/F6 为英文，本 Packet 为中文）；协议 token、字段名、错误消息保持英文原样。

---

## 2. Schema 改动（F1）

### 2.1 插入位置

`skills/agent-mission-team/references/mission.schema.json`：在 `properties` 内、`team_manifest` 属性块结束的 `},`（基线第 110 行）之后、`"approval"`（基线第 111 行）之前插入下面的键。**不要**把 `assignments` 加进顶层 `required`。

### 2.2 逐字片段（含末尾逗号）

```json
    "assignments": {
      "type": "array",
      "minItems": 1,
      "maxItems": 20,
      "items": {
        "type": "object",
        "required": ["id", "title", "skills"],
        "properties": {
          "id": {"type": "string", "minLength": 1},
          "title": {"type": "string", "minLength": 1},
          "owner": {"type": "string", "minLength": 1},
          "skills": {
            "type": "array",
            "maxItems": 10,
            "items": {
              "type": "object",
              "required": ["path", "mode", "reason"],
              "properties": {
                "path": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "^(?!/)(?!.*\\\\)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"
                },
                "mode": {"enum": ["read", "write"]},
                "reason": {"type": "string", "minLength": 1}
              },
              "additionalProperties": false
            }
          }
        },
        "additionalProperties": false
      }
    },
```

### 2.3 设计说明

- 顶层对象已有 `"additionalProperties": false`；只要在 `properties` 增加 `assignments`，该字段即被放行，其余未知顶层字段仍拒绝。
- 任务对象与 Skill 对象都 `additionalProperties: false`：Skill 里写 `"perm": "rw"` 这类字段会被拒（schema 与 validator 双保险）。
- `skills` 在 schema 中为 **required**（值可为空数组 `[]`）。缺 `skills` 与 `skills` 非数组都会失败。
- `mode` 显式必填（见 §3.4 D1）；协议语义上「历史/未校验数据缺 `mode` 按 `read` 处理」，但**进入本 validator 的 Manifest 必须写 `mode`**。
- `path` 的 `pattern` 是给外部 JSON Schema 校验器的第二道护栏（非权威）：`^(?!/)(?!.*\\)(?!.*(?:^|/)\.\.(?:/|$)).+$`。行为已在 9 个样本上验证：
  - 通过：`skills/a`、`skills/a/b`、`a..b`
  - 拒绝：`..`、`../a`、`a/../b`、`a/..`、`/abs`、`a\b`
  - 正则不匹配空串（另有 `minLength: 1`）。
- 不新增 `$defs` / `if-then`，保持单文件、可被 `check_package.py` 的极简 schema 校验器接受。

### 2.4 与 `scripts/check_package.py` 的兼容性（只读，不修改）

`check_package.py` 的 `schema_errors()` 只实现 `type` / `required` / `enum` / `const` / `minLength` / `minimum` / `minItems` / `additionalProperties`；不认识 `pattern`、`maxItems`、`uniqueItems`，会**忽略**它们而不是报错。已用同一份计划 schema + 计划示例在内存中跑过 `schema_errors()`，结果为空列表。因此 F1 不需要改 `check_package.py`。

---

## 3. Validator 改动（F2）

### 3.1 常量

在 `SUBAGENT_ALLOWED`（基线第 36 行）之后新增：

```python
ASSIGNMENT_ALLOWED = {"id", "title", "owner", "skills"}
SKILL_ASSIGNMENT_ALLOWED = {"path", "mode", "reason"}
SKILL_MODES = {"read", "write"}
MAX_ASSIGNMENTS = 20
MAX_SKILLS_PER_ASSIGNMENT = 10
```

修改 `TOP_ALLOWED`（基线第 17 行）：

```python
TOP_ALLOWED = TOP_REQUIRED | {"created_at", "assignments"}
```

> 关键：不改这一行，任何带 `assignments` 的 Manifest 都会被顶层 `check_unknown` 判为未知字段。

### 3.2 新增函数（逐字）

插在 `check_created_at` 之后、`def validate` 之前（基线第 79–81 行之间）。

```python
def check_skill_path(value: Any, where: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value:
        errors.append(f"{where} must be a non-empty string")
        return
    if value.startswith("/"):
        errors.append(f"{where} must be a repository-relative path, not an absolute path: {value!r}")
    elif "\\" in value:
        errors.append(f"{where} must be a repository-relative path without backslashes: {value!r}")
    elif ".." in value.split("/"):
        errors.append(f"{where} must be a repository-relative path without '..' segments: {value!r}")


def check_assignments(value: Any, approved_ids: set[str], errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("assignments must be a list")
        return
    if not value:
        errors.append("assignments must be a non-empty array")
        return
    if len(value) > MAX_ASSIGNMENTS:
        errors.append(f"assignments must contain at most {MAX_ASSIGNMENTS} tasks (got {len(value)})")
    seen_ids: dict[str, int] = {}
    for index, task in enumerate(value):
        where = f"assignments[{index}]"
        if not isinstance(task, dict):
            errors.append(f"{where} must be an object")
            continue
        check_unknown(task, ASSIGNMENT_ALLOWED, where, errors)
        check_string(task.get("id"), f"{where}.id", errors)
        task_id = task.get("id")
        if isinstance(task_id, str) and task_id:
            if task_id in seen_ids:
                errors.append(f"{where}.id duplicates an earlier task id: {task_id!r}")
            else:
                seen_ids[task_id] = index
        check_string(task.get("title"), f"{where}.title", errors)
        if "owner" in task:
            owner = task.get("owner")
            check_string(owner, f"{where}.owner", errors)
            if isinstance(owner, str) and owner and owner not in approved_ids:
                errors.append(f"{where}.owner is not an approved team agent ID: {owner!r}")
        skills = task.get("skills")
        if not isinstance(skills, list):
            errors.append(f"{where}.skills must be a list")
            continue
        if len(skills) > MAX_SKILLS_PER_ASSIGNMENT:
            errors.append(f"{where}.skills must contain at most {MAX_SKILLS_PER_ASSIGNMENT} skills (got {len(skills)})")
        seen_paths: dict[str, int] = {}
        for skill_index, skill in enumerate(skills):
            skill_where = f"{where}.skills[{skill_index}]"
            if not isinstance(skill, dict):
                errors.append(f"{skill_where} must be an object")
                continue
            check_unknown(skill, SKILL_ASSIGNMENT_ALLOWED, skill_where, errors)
            check_skill_path(skill.get("path"), f"{skill_where}.path", errors)
            path = skill.get("path")
            if isinstance(path, str) and path:
                if path in seen_paths:
                    errors.append(f"{skill_where}.path duplicates an earlier skill in the same task: {path!r}")
                else:
                    seen_paths[path] = skill_index
            if skill.get("mode") not in SKILL_MODES:
                errors.append(f"{skill_where}.mode must be 'read' or 'write'")
            check_string(skill.get("reason"), f"{skill_where}.reason", errors)
```

### 3.3 调用点与 `approved_ids`

在 `validate()` 的 team 段末尾、`approval = check_dict(...)`（基线第 170 行）之前插入：

```python
    approved_ids = set(nonempty_ids)
    if "assignments" in mission:
        check_assignments(mission["assignments"], approved_ids, errors)
```

- `nonempty_ids` 是基线第 154 行已有的列表，包含 `owner_agent`、`discovery`、`review`、`parent_developer`、`developer_subagents[].id` 的全部非空字符串；团队内唯一性已由基线第 155–156 行校验。**不要**另起一套 ID 收集逻辑。
- 用 `"assignments" in mission` 而不是 `mission.get(...)`：显式 `"assignments": null` 会得到 `assignments must be a list`（与 schema `type: array` 一致），不会被当作“缺省”。

### 3.4 校验顺序与错误消息（权威表）

按以下顺序执行；同一输入可能产生多条错误，测试只断言至少一条同时包含期望片段。

| # | 检查 | 触发条件 | 错误消息（逐字） |
| --- | --- | --- | --- |
| V0 | 缺省 | 顶层无 `assignments` 键 | 不产生错误（调用方跳过） |
| V1 | 类型 | 非 list（含 `null`） | `assignments must be a list` |
| V2 | 非空 | `[]` | `assignments must be a non-empty array` |
| V3 | 任务上限 | `len > 20` | `assignments must contain at most 20 tasks (got N)` |
| V4 | 任务对象 | 元素非 object | `assignments[i] must be an object` |
| V5 | 任务未知字段 | 任务对象多字段 | `assignments[i] has unknown fields: ['x']` |
| V6 | 任务 id | 缺失/非字符串/空 | `assignments[i].id must be a non-empty string` |
| V7 | 任务 id 唯一 | 与先前 id 重复 | `assignments[i].id duplicates an earlier task id: 'TASK-001'` |
| V8 | 任务 title | 缺失/非字符串/空 | `assignments[i].title must be a non-empty string` |
| V9 | owner 值 | 出现但非字符串/空 | `assignments[i].owner must be a non-empty string` |
| V10 | owner 批准 | 出现且不在 `approved_ids` | `assignments[i].owner is not an approved team agent ID: 'DEV-99'` |
| V11 | skills 类型 | 非 list（含缺失） | `assignments[i].skills must be a list` |
| V12 | Skill 上限 | `len > 10` | `assignments[i].skills must contain at most 10 skills (got N)` |
| V13 | Skill 对象 | 元素非 object | `assignments[i].skills[j] must be an object` |
| V14 | Skill 未知字段 | 多字段（如 `perm`） | `assignments[i].skills[j] has unknown fields: ['perm']` |
| V15 | path 值 | 缺失/非字符串/空 | `assignments[i].skills[j].path must be a non-empty string` |
| V16 | 绝对路径 | `path.startswith("/")` | `assignments[i].skills[j].path must be a repository-relative path, not an absolute path: '/etc/passwd'` |
| V17 | 反斜杠 | `"\\" in path` | `assignments[i].skills[j].path must be a repository-relative path without backslashes: 'a\\b'` |
| V18 | `..` 段 | `".." in path.split("/")` | `assignments[i].skills[j].path must be a repository-relative path without '..' segments: '../x'` |
| V19 | path 重复 | 同任务内相同 path | `assignments[i].skills[j].path duplicates an earlier skill in the same task: 'skills/x'` |
| V20 | mode | 缺失或不在 `{read, write}` | `assignments[i].skills[j].mode must be 'read' or 'write'` |
| V21 | reason | 缺失/非字符串/空 | `assignments[i].skills[j].reason must be a non-empty string` |

**决策 D1（mode 是否必填）：必填。** 理由：① plan §04 的「会被拒绝的输入」明确把 `{"path": "a"}`（缺 `mode`）判为 ERROR；② `assignments` 是审计工件，隐式默认读会让漏写/拼错字段静默降级；③ 本 Mission 的负向矩阵要求覆盖「缺 mode」；④ 没有历史 Manifest 带 `assignments`，收紧无兼容成本。为消除语义歧义，文档统一写：**validator 要求显式 `mode`；消费方若在未校验数据中遇到缺失 `mode`，一律按 `read` 处理，绝不按 `write`**。回退方案见 R1。

**决策 D2（owner 校验方式）：** 取 `team_manifest` 中全部 5 类 ID 的集合并做成员判断；`owner` 可省略；出现即校验，不要求它是 Sub-Agent（允许 `DEV-01` 这类 Parent Developer，与 plan 示例一致）。不额外校验 owner 与任务类型/角色的匹配关系（超出本 Mission）。

### 3.5 与 `check_unknown` / `TOP_ALLOWED` 的集成

- 顶层：只改 `TOP_ALLOWED`（§3.1），`TOP_REQUIRED` 不动；`check_unknown(mission, TOP_ALLOWED, "manifest", errors)` 因此放行 `assignments`。
- 任务/Skill：复用现有 `check_unknown(value, allowed, where, errors)`，不修改该函数；消息格式保持 `... has unknown fields: [...]`（排序稳定）。
- 复用现有 `check_string`，保证「非空字符串」口径与全文件一致；只有 path 用新函数 `check_skill_path`。
- 不新增 `main()` 输出行、不改返回码、不改 CLI 参数：`validate_mission.py <manifest>` 的行为除新增错误外完全不变。

### 3.6 明确不做

- 不探测 Skill 目录/文件是否存在。
- 不校验 `id` 与 GitHub Issue / 分支 / 文件名的映射。
- 不校验 `reason` 的语言、长度下限（只要求非空）或敏感词。
- 不拒绝 `.` / `./x` / `C:/x`（POSIX 仓库路径；`C:/` 见 R6）。
- 不对 `assignments` 做权限执行或产物生成。

---

## 4. 测试矩阵（F7）

### 4.1 文件与运行方式

新建 `skills/agent-mission-team/scripts/test_validate_mission.py`，文件头：

```python
"""Unit tests for the optional assignments section of a Mission manifest."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_mission  # noqa: E402

EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "assets" / "examples" / "minimal-mission.json"
```

运行：`python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'`（与 `mission.json` 的 `quality_gates.commands[0]` 一致）。测试不读仓库外文件、不联网、不写文件。

### 4.2 Fixture 与 helper

以**仓库内示例**为基底，避免复制 60 行 Manifest 并在示例变化时失联：

```python
def base_mission() -> dict:
    mission = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    mission.pop("assignments", None)
    return mission


def mission_with(assignments) -> dict:
    mission = base_mission()
    mission["assignments"] = assignments
    return mission


def task(skills, task_id="TASK-001", title="提取需求", owner=None) -> dict:
    item = {"id": task_id, "title": title, "skills": skills}
    if owner is not None:
        item["owner"] = owner
    return item


def skill(path="skills/jira-reader", mode="read", reason="只读拉取需求") -> dict:
    return {"path": path, "mode": mode, "reason": reason}
```

以上 4 个是模块级 helper。断言 helper 是**测试类的方法**（这样 `self.assert_error(...)` 才能用），与用例一起写：

```python
class AssignmentValidationTest(unittest.TestCase):
    def assert_error(self, mission: dict, *fragments: str) -> None:
        errors = validate_mission.validate(mission)
        self.assertTrue(errors, "expected validation errors")
        self.assertTrue(
            any(all(fragment in error for fragment in fragments) for error in errors),
            f"no error contained {fragments}: {errors}",
        )

    # def test_... 见 §4.3
```

> 正向用例第一步就是断言 `base_mission()` 通过，等价于验证「旧 Manifest 无 `assignments` 仍 OK」；示例文件本身也在正向用例里被完整校验，防止示例与 validator 漂移。

### 4.3 用例矩阵（共 9 个测试方法：1 正向 + 8 负向）

| # | 测试方法 | 输入（在 `base_mission()` 上） | 期望 | 断言片段（须出现在**同一条**错误里） |
| --- | --- | --- | --- | --- |
| T1 | `test_accepts_valid_assignments_and_legacy_manifest` | ① 无 `assignments`；② 两个合法任务（TASK-001 一个 read skill，owner=`DEV-01-SUB-1`；TASK-002 `skills: []`，owner=`DEV-01`）；③ 直接加载 `minimal-mission.json` | OK（`validate(...) == []`） | — |
| T2 | `test_rejects_invalid_mode` | `skill(mode="admin")` | ERROR | `assignments[0].skills[0].mode`、`'read' or 'write'` |
| T3 | `test_rejects_absolute_path` | `skill(path="/etc/passwd")` | ERROR | `assignments[0].skills[0].path`、`absolute` |
| T4 | `test_rejects_parent_directory_segment` | `skill(path="../../.ssh/id_rsa")` | ERROR | `assignments[0].skills[0].path`、`'..'` |
| T5 | `test_rejects_missing_mode_or_reason` | 子例 a：`{"path": "skills/x"}`（缺 mode、reason）；子例 b：`{"path": "skills/x", "mode": "read"}`（缺 reason） | ERROR | a：`assignments[0].skills[0].mode`；b：`assignments[0].skills[0].reason` |
| T6 | `test_rejects_duplicate_skill_path` | 同一任务内 `[skill(), skill(mode="write", reason="需要写入")]` | ERROR | `assignments[0].skills[1].path`、`duplicates` |
| T7 | `test_rejects_duplicate_task_id` | 两个任务都是 `TASK-001`（第二个 title 不同） | ERROR | `assignments[1].id`、`duplicates` |
| T8 | `test_rejects_unknown_skill_field` | `skill()` 再加 `"perm": "rw"` | ERROR | `assignments[0].skills[0]`、`unknown fields` |
| T9 | `test_rejects_more_than_ten_skills` | 11 个不同 path 的 skill（`skills/s0` … `skills/s10`） | ERROR | `assignments[0].skills`、`at most 10` |

计数声明：`grep -c '^    def test_' test_validate_mission.py` 必须等于 **9**；`unittest` 输出必须是 `Ran 9 tests`。

### 4.4 覆盖缺口（已知、由 §6 手动探针补）

受「固定 1 正向 + 8 负向」约束，以下路径不进单测：owner 非法、21 个任务、`assignments: []`、显式 `null`。它们由 V5/V6 手动探针与 `check_package.py` 的 `check_init`（无 `assignments` 的旧 Manifest）覆盖。若 ORCH-01 允许增加第 10 个测试，按 R5 的建议补 `test_rejects_unapproved_owner`；**未获批准前不要加**。

---

## 5. 文档与示例改动

### 5.1 `minimal-mission.json`（F3）

在 `team_manifest` 块结束的 `},`（基线第 43 行）之后、`"approval"` 之前插入（注意前一个块后保留逗号）：

```json
  "assignments": [
    {
      "id": "TASK-001",
      "title": "提取需求",
      "owner": "DEV-01-SUB-1",
      "skills": [
        {
          "path": "skills/jira-reader",
          "mode": "read",
          "reason": "只读拉取需求，不改 JIRA 状态"
        }
      ]
    },
    {
      "id": "TASK-002",
      "title": "写单测",
      "owner": "DEV-01",
      "skills": []
    }
  ],
```

- 只加这 **2 个任务**：TASK-001 有 1 个 `read` Skill；TASK-002 为 `skills: []`，证明空数组合法。
- owner 必须是已批准 ID：`DEV-01-SUB-1`、`DEV-01` 都在示例 `team_manifest` 内。
- 示例 `status` 仍是 `draft`；不要顺手改 approval、locale、acceptance。

### 5.2 `mission-reference.md`（F4）

1. 修改第 23 行（Optional metadata）为：

   > Optional metadata: `created_at` as an ISO-8601 timestamp with a timezone offset, and `assignments` for per-task Skill declarations. `scripts/init_mission.py` writes `created_at` automatically.

2. 在文件末尾（`## Approval` 之后）追加以下整节（英文，与文件现有语言一致）：

````markdown
## Assignments (optional)

`assignments` records, per task, which Skills are needed, whether they are read-only or write, and why. It is a declaration, not a permission grant.

```json
{
  "assignments": [
    {
      "id": "TASK-001",
      "title": "Extract requirements",
      "owner": "DEV-01-SUB-1",
      "skills": [
        {"path": "skills/jira-reader", "mode": "read", "reason": "Read JIRA issues only; never change status"}
      ]
    },
    {"id": "TASK-002", "title": "Write unit tests", "owner": "DEV-01", "skills": []}
  ]
}
```

Rules:

- Optional. When present it must be a non-empty array of at most 20 tasks; omitting it keeps older manifests valid.
- `id` and `title` are required non-empty strings; `id` is unique within the Mission.
- `owner` is optional. When set it must be an Agent ID declared in `team_manifest` (owner, discovery, review, parent developer, or a Developer Sub-Agent).
- `skills` is required and may be empty. At most 10 Skills per task.
- Each Skill object accepts only `path`, `mode`, and `reason`.
- `path` is a repository-relative path: no absolute paths, no backslashes, no `..` segments.
- `mode` is required and must be `read` or `write`. Consumers that meet historical data without `mode` must treat it as `read`, never as `write`.
- `reason` is required and non-empty. State the purpose and the data the Skill may touch.
- The same `path` must not appear twice in one task.
- `mode: write` only declares intent. Actual permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox.
- The validator does not check whether a Skill directory exists.
````

### 5.3 `SKILL.md`（F5）

1. 在 `## Non-negotiable boundaries` 列表内（建议紧跟第 39 行 `No Sub-Agent without an approved Team Manifest.` 之后）加一条：

```markdown
- A Parent Developer may not start a Sub-Agent before the task's entry is recorded in the Mission Manifest `assignments`; `mode: write` declares intent and never grants permission.
```

2. 更新 `## Scripts` 里 `validate_mission.py` 的说明（基线第 85 行）：

```markdown
- `scripts/validate_mission.py` validates a manifest, including approval, autonomy, team topology, locale, Sub-Agent limits, and optional `assignments`.
```

### 5.4 `ASSIGNMENT.md`（F6）

在文本块内 `Task:`（基线第 7 行）之后插入 3 个静态字段：

```text
Task:
Skills:
Skill modes:
Data touched:
Goal:
```

- 含义：`Skills` 列仓库相对 path（逗号分隔）；`Skill modes` 与之一一对应（`read` / `write`）；`Data touched` 写可能读取或修改的数据。
- **不要**引入新的 `{{PLACEHOLDER}}`：`init_mission.py` 不在允许改动文件内，无法填充新占位符（保持静态标签即可，初次生成后由 Agent 手填）。
- 不改 `[ORCH={{OWNER_AGENT}}][TYPE=ASSIGN]` 协议行与 `## Required evidence` 段。

### 5.5 三处口径一致性（验收会逐条核对）

| 口径 | F4 reference | F5 SKILL.md | F6 ASSIGNMENT.md |
| --- | --- | --- | --- |
| `assignments` 是声明，write ≠ 授权 | 明文两条 | 边界条款明文 | `Skill modes` 字段存在，不暗示授权 |
| mode 必须显式 read/write | 明文 | 由 reference 承接 | `Skill modes:` 字段 |
| 未记录 assignment 不得起 Sub-Agent | — | 边界条款明文 | 模板提供记录位 |

---

## 6. 验收命令、停止条件、残余风险

### 6.1 验收命令（全部在 worktree 根目录执行）

**C1 单元测试（权威计数）**

```bash
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v
```

期望：`Ran 9 tests` + `OK`；9 个方法名与 §4.3 完全一致。

**C2 示例 Manifest**

```bash
python3 skills/agent-mission-team/scripts/validate_mission.py skills/agent-mission-team/assets/examples/minimal-mission.json
```

期望：退出码 0，首行 `OK: skills/.../minimal-mission.json`。

**C3 旧 Manifest 兼容（无 assignments）**

```bash
python3 - <<'PY'
import json, sys
sys.path.insert(0, "skills/agent-mission-team/scripts")
import validate_mission as v
m = json.load(open("skills/agent-mission-team/assets/examples/minimal-mission.json"))
m.pop("assignments", None)
errors = v.validate(m)
print(errors or "OK: legacy manifest accepted")
raise SystemExit(bool(errors))
PY
```

期望：`OK: legacy manifest accepted`，退出码 0。

**C4 全包校验（含 schema/示例/初始化器/npm 打包）**

```bash
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
```

期望：退出码 0，末行 `OK: package, docs, ... are valid`。若仅因本机缺 `node`/`npm` 失败，按 S6 处理。

**C5 owner 手动探针（补 §4.4 缺口）**

```bash
python3 - <<'PY'
import json, sys
sys.path.insert(0, "skills/agent-mission-team/scripts")
import validate_mission as v
m = json.load(open("skills/agent-mission-team/assets/examples/minimal-mission.json"))
m["assignments"][0]["owner"] = "DEV-99"
errors = v.validate(m)
print(errors)
assert any("assignments[0].owner" in e and "approved team agent ID" in e for e in errors)
print("OK: unapproved owner rejected")
PY
```

**C6 集合级边界探针（空数组 / 21 任务 / 显式 null）**

```bash
python3 - <<'PY'
import copy, json, sys
sys.path.insert(0, "skills/agent-mission-team/scripts")
import validate_mission as v
base = json.load(open("skills/agent-mission-team/assets/examples/minimal-mission.json"))
cases = {
    "empty": [],
    "null": None,
    "21-tasks": [{"id": f"T{i}", "title": "t", "skills": []} for i in range(21)],
}
for name, value in cases.items():
    m = copy.deepcopy(base)
    m["assignments"] = value
    errors = v.validate(m)
    assert errors, name
    print(name, "->", errors[0])
PY
```

期望：三行分别以 `assignments must be a non-empty array`、`assignments must be a list`、`assignments must contain at most 20 tasks` 开头。

**C7 Diff 范围**

```bash
git status --short
git diff --name-only
```

期望：恰好 F1–F6 六个已修改文件 + F7 一个新文件；无 `missions/`、`docs/`、`package.json`、`bin/` 等。`git diff --stat` 的删除行只出现在 F2/F4/F5 的行内替换处（F2 的 `TOP_ALLOWED`、F4 的第 23 行、F5 的 Scripts 说明）。

### 6.2 停止条件

- **S1** 需要修改 §1.1 之外的任何文件（尤其 `init_mission.py` / `check_package.py` / `package.json`）→ 停，回报 ORCH-01，不要自行扩权。
- **S2** 按 §2 落地后 `check_package.py` 报 schema/示例错误 → 停并回报；禁止改 `check_package.py` 迁就。
- **S3** 测试不是 9 个，或任一错误消息缺少字段路径 → 停，按 §4.3 修正，不得放宽断言。
- **S4** C2/C3/C4 任一失败 → 停；不得通过跳过测试、`xfail`、try/except 吞错。
- **S5** P1 的 DECISION/VERIFY-PLAN 门禁被 ORCH-01 判定为阻塞 → 等补录后再开工。
- **S6** `check_package.py` 仅因环境缺 node/npm/网络失败 → 记录原始错误与环境，作为环境阻塞上报；不要改代码绕过。
- **S7** 需求被扩张到运行时调度、权限执行、Skill 存在性检查、任务↔Issue 映射 → 停，回到 manifest 变更流程。

### 6.3 残余风险

| ID | 风险 | 等级 | 缓解 |
| --- | --- | --- | --- |
| R1 | `mode` 必填比 plan 文字「默认 read，不写就是只读」更严格；若 Owner 坚持隐式默认，需回退 | 中 | 回退共 4 处：schema 从 `required` 删 `mode` 并把 `mode` 改为可选；validator 把缺省 `mode` 视为 `read`、非法值仍报错；F4/F5 文档改为「默认 read」；T5 改为只测缺 reason。**须经 Owner/REV 书面确认后才可执行**，不得由 Developer 自行回退。 |
| R2 | owner 校验依赖 `team_manifest`；team 段本身非法时 `approved_ids` 不完整，会叠加额外的 owner 错误 | 低 | 错误只是噪声，不影响拒绝语义；测试 fixture 的 team 始终合法。 |
| R3 | **`assignments` 只是声明，没有任何运行时强制**：validator 绿不等于权限边界，`mode: read` 的 Agent 仍可能写入 | 高 | 本 Mission 明确非目标；真权限仍由 autonomy、`scope.allowed_paths`、宿主沙箱控制。文档（F4/F5）反复写明 write≠授权，避免误读。 |
| R4 | schema 的 `pattern`/`maxItems` 仅对外部 JSON Schema 校验器生效，`check_package.py` 的极简校验器忽略它们；两套校验存在语义差 | 低 | `validate_mission.py` 是权威；schema 是第二道护栏。已在 9 个 path 样本与示例上验证一致。 |
| R5 | ≤8 负向预算下，owner 非法、21 任务、空数组、`null` 无单测 | 低 | C5/C6 手动探针 + 代码评审；如 Owner 放宽计数，建议补 `test_rejects_unapproved_owner`（1 个方法）。 |
| R6 | `C:/x`、`./x`、`.` 等 Windows/相对写法不会被判为绝对路径 | 极低 | 本仓库与 Mission 路径为 POSIX；schema pattern 同样只拦 `/` 开头与 `\`。 |
| R7 | 不检查 Skill 目录存在 → 拼错 path 仍通过校验 | 中 | 设计如此（plan §04 callout）；由父 Agent 装载时报告。文档写明。 |
| R8 | 新测试文件命中 `package.json` 的 `skills/agent-mission-team/scripts/*.py`，会随 npm 包发布 | 低 | 仅标准库、体积小；`.npmignore` 已排除 `__pycache__`。若 Owner 反对，需改 `package.json`（超出本 Mission，另立任务）。 |

---

## 7. Developer 完成前逐项打勾（自检清单）

### 7.1 文件 ↔ 需求追溯

| 文件 | 承载需求 | 覆盖验证 |
| --- | --- | --- |
| F1 schema | 字段形状、上限、`additionalProperties:false`、path pattern、mode 二值 | C2/C4 + R4 样本 |
| F2 validator | 9 条规则、字段路径错误、向后兼容 | C1/C2/C3/C5/C6 |
| F3 示例 | 2 个任务（read skill + 空 skills） | C1 正向、C2、C4 |
| F4 reference | 字段语义、mode 必填与 fail-safe、write≠授权、不查存在性 | §5.5 人工核对 |
| F5 SKILL.md | 未记录 assignments 不得起 Sub-Agent；脚本说明 | §5.5 人工核对 |
| F6 ASSIGNMENT.md | Skills / Skill modes / Data touched 记录位 | §5.5 人工核对 |
| F7 测试 | 1 正向 + 8 负向、字段路径断言 | C1 |

### 7.2 开工前

- [ ] worktree 分支 = `mission/ATO-2026-002/skill-assignments`，HEAD 基线可追溯（P2）。
- [ ] `git status --short` 无与本 Mission 无关的改动。
- [ ] P1 的 DECISION/VERIFY-PLAN 门禁已由 ORCH-01 明确（阻塞或已补录）。
- [ ] 已读 F1–F6 当前内容，确认 §2/§3/§5 的行号锚点仍能对上（行号仅提示，按锚点文本定位）。

### 7.3 完成后

- [ ] F1：`assignments` 只加在 `properties`，**未**加进 `required`；JSON 可被 `python3 -m json.tool` 解析；片段与 §2.2 逐字一致。
- [ ] F2：`TOP_ALLOWED` 含 `assignments`；5 个常量值正确（20/10）；`check_assignments` 只被调用一次且用 `"assignments" in mission`；`check_unknown` 未被修改；错误消息与 §3.4 逐字一致。
- [ ] F3：恰好 2 个任务；TASK-001 一个 `read`；TASK-002 `skills: []`；owner 均为示例 team 内 ID；未改其他字段。
- [ ] F4：新增整节 + 第 23 行更新；与 §5.2 文案一致（英文）。
- [ ] F5：边界条款 1 条 + Scripts 说明 1 处；SKILL.md 无 `TODO`。
- [ ] F6：新增 3 个静态字段；无新占位符。
- [ ] F7：9 个测试方法，名称与 §4.3 一致；不含网络/文件写入；只用标准库。
- [ ] C1–C7 全绿（C4 环境阻塞时按 S6 记录）。
- [ ] `git diff --name-only` 恰为 7 个文件（6 改 + 1 新）；无提交、无 push。
- [ ] 证据回填：把 C1–C7 的命令与输出粘贴到 `missions/ATO-2026-002/evidence/`（由 ORCH-01 指定的文件，不在本 Packet 修改范围）。
