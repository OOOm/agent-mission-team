# Implementation Packet PACKET-001

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=IMPLEMENTATION-PACKET]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2（P0 部分）
Baseline: 9ffb421（v0.6.0，无漂移）
Decision: ATO-2026-014-DECISION-001
```

本 Packet 是 Delivery 的唯一施工依据。Review 已在一次性副本中实写候选实现并跑通：71 tests OK、`check_package.py` 全绿、14/14 Mission PASS、`packed ⊆ tracked`。

## 0. 汇总

| # | 缺陷 | 档位 | 根因一句话 |
|---|---|---|---|
| P0-1 | 枚举类型崩溃 | 统一 `check_enum` | 7 处直接对 `value in set` 做成员判断，非 str 不可哈希 |
| P0-2 | `mission_id` 路径穿越 | 字符集 + 长度 + 落盘前自检 | 只校验 `len >= 3` |
| P0-3 | 闸门不可机检 | **B：存在性 + 非 draft 的结构化 verdict** | 只匹配路径字符串；init 写空模板即「已满足」 |
| P0-4 | `update --force` 空操作 | 解析默认源后走 `add` | `source=undefined` 命中「保持原渠道」分支 |
| P0-5 | 安装器自毁 / 越界写 | 先预检、再暂存、后原子替换 | `rmtree` 在 `copytree` 之前；跟随符号链接 |
| P0-6 | Schema 装饰品 | **A：stdlib 全关键字 + 未实现关键字硬失败** | `schema_errors()` 只实现 6 个关键字，dict 分支提前 return |
| P1-7 | 单测从未进 CI | CI 步骤 + `npm test` | workflow 只跑 check_package / npm pack |
| P1-8 | `npm pack` 夹带未跟踪文件 | 收窄 `files`（`.npmignore` 无效） | `files` 含整个 `docs/`，npm 按文件系统打包 |

## 1. 逐缺陷位置（行号按 9ffb421）

### P0-1 枚举崩溃 `validate_mission.py`
`:383-386`（`hires[].status`）、`:603-604`（status）、`:605-606`（mission_type）、`:607-608`（risk_level）、`:609-610`（autonomy）、`:622-623`（provider）、`:694-695`（approval.state）。
同源类型宽松：`:596` `schema_version != 1`（`True`/`1.0` 通过）、`:673` `max_recursion_depth not in (0, 1)`（`0.0`/`True` 通过）。

### P0-2 `mission_id` 穿越
`validate_mission.py:598-600`（只有长度）；`init_mission.py:108-113`（先 mkdir）、`:193-196`（直接落盘，无自检）；`mission.schema.json:25`（`minLength:3`，无 pattern/maxLength）。

### P0-3 闸门
`validate_mission.py:473-483`（check_flow 只判存在）、`:501-510`（dedup_check 只做路径形态）、`:333-341`（brief）、`:402-412`（evidence）；`init_mission.py:167-177`、`:234-247`（无条件写空模板）。

### P0-4 `bin/dsh-agent-mission-team.mjs`
`:224-240`（update）、`:232`（`return install({profile, source, force})`）、`:205-222`（install）、`:213-215`（`current && !source` → `update --latest`）。

### P0-5 `scripts/install_codebuddy.py`
`:67-68`、`:93-100`（先 rmtree 后 copytree）、`:103-107`（copy2 跟随符号链接）、`:38-51`（write_text，`CODEBUDDY.md` 是目录时抛 `IsADirectoryError`）。

### P0-6 `scripts/check_package.py`
`:40-55`（type_matches）、`:58-100`（schema_errors，dict 分支 `:65-76` 提前 return）、`:611-619`（只跑 example）、`:622-688`（只跑 init）。

### P1-7
`validate.yml:28-31`；`package.json:45-47`；`check_package.py:691-694`。

### P1-8
`package.json:37`（`"docs/"`）；`check_package.py:436-480`（只查必需文件在不在）。

## 2. 接口契约

```python
# validate_mission.py
MISSION_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
MIN_MISSION_ID_LENGTH, MAX_MISSION_ID_LENGTH = 3, 64
DEDUP_VERDICTS = {"new", "reuse", "extend", "merge", "drop"}

def check_enum(value, allowed, where, errors) -> bool
def validate(mission: dict, root: Path | None = None) -> list[str]   # root=None 保持纯结构校验
def check_flow(mission, team, errors, root=None) -> None
def check_hiring(mission, team_ids, assignment_ids, errors, root=None) -> set[str]
def check_hires(mission, values, team_ids, assignment_ids, policy, errors, root=None) -> set[str]
def repo_path(value, where, root, errors) -> Path | None
def check_gate_file(value, where, root, errors) -> str | None
def check_dedup_record(text, where, mission_id, errors) -> None
def detect_root(manifest_path: Path, explicit) -> Path
```

CLI 新增 `--root PATH`：默认向上找最近 `.git`，否则 `Path.cwd()`。manifest 位于 `missions/<dir>/mission.json` 且 `dir != mission_id` 时追加错误。

## 3. 关键实现

### P0-1 / P0-2

```python
def check_enum(value, allowed, where, errors):
    """Type-safe membership test for a closed vocabulary."""
    if not isinstance(value, str):
        errors.append(f"{where} must be a string, got {type(value).__name__}")
        return False
    if value not in allowed:
        options = ", ".join(repr(o) for o in sorted(allowed))
        errors.append(f"{where} must be one of {options}: {value!r}")
        return False
    return True
```

```python
# :596
if not is_int(mission.get("schema_version")) or mission.get("schema_version") != 1:
    errors.append("schema_version must be the integer 1")

# :598-600
mission_id = mission.get("mission_id")
check_string(mission_id, "mission_id", errors)
if isinstance(mission_id, str) and mission_id:
    if not (MIN_MISSION_ID_LENGTH <= len(mission_id) <= MAX_MISSION_ID_LENGTH):
        errors.append(f"mission_id must be {MIN_MISSION_ID_LENGTH}-{MAX_MISSION_ID_LENGTH} "
                      f"characters (got {len(mission_id)})")
    elif not MISSION_ID_RE.match(mission_id):
        errors.append("mission_id must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ "
                      f"(no '/', '\\\\', space, or '..'): {mission_id!r}")

# :603-610
check_enum(mission.get("status"), STATUSES, "status", errors)
check_enum(mission.get("mission_type"), TYPES, "mission_type", errors)
check_enum(mission.get("risk_level"), RISKS, "risk_level", errors)
check_enum(mission.get("autonomy"), AUTONOMIES, "autonomy", errors)

# :622-623
check_enum(repo.get("provider"), PROVIDERS, "repository.provider", errors)

# :673-674
max_recursion_depth = team.get("max_recursion_depth")
if not is_int(max_recursion_depth) or max_recursion_depth not in (0, 1):
    errors.append("max_recursion_depth must be 0 or 1")

# :694-695
check_enum(approval.get("state"), {"pending", "approved", "rejected"}, "approval.state", errors)

# :383-386
check_enum(item.get("status"), HIRE_STATUSES, f"{where}.status", errors)
```

`check_skill_path` 增加盘符拒绝（`:123-132`）：

```python
    if re.match(r"^[A-Za-z]:", value):
        errors.append(f"{where} must not start with a Windows drive letter: {value!r}")
    elif value.startswith("/"):
        ...
```

### P0-3

```python
VERDICT_LINE_RE = re.compile(r"^Verdict:[ \t]*(?P<value>[^\r\n]*)$", re.MULTILINE)
CHECKED_AT_RE = re.compile(r"^Checked at:[ \t]*(?P<value>[^\r\n]*)$", re.MULTILINE)
MISSION_LINE_RE = re.compile(r"^Mission:[ \t]*(?P<value>[^\r\n]*)$", re.MULTILINE)

def repo_path(value, where, root, errors):
    try:
        resolved = (root / value).resolve()
        root_resolved = root.resolve()
    except OSError as exc:
        errors.append(f"{where} cannot be resolved: {exc}")
        return None
    if resolved != root_resolved and root_resolved not in resolved.parents:
        errors.append(f"{where} resolves outside the repository root: {value!r}")
        return None
    return resolved

def check_gate_file(value, where, root, errors):
    resolved = repo_path(value, where, root, errors)
    if resolved is None:
        return None
    if not resolved.is_file():
        errors.append(f"{where} must point at an existing file: {value!r}")
        return None
    try:
        return resolved.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"{where} cannot be read: {exc}")
        return None

def check_dedup_record(text, where, mission_id, errors):
    verdicts = [m.group("value").strip() for m in VERDICT_LINE_RE.finditer(text)]
    if not verdicts:
        errors.append(f"{where} must record 'Verdict: new|reuse|extend|merge|drop' "
                      "before the Mission leaves draft")
        return
    if len(verdicts) > 1:
        errors.append(f"{where} must record exactly one Verdict line (found {len(verdicts)})")
    if verdicts[0] not in DEDUP_VERDICTS:
        options = ", ".join(repr(o) for o in sorted(DEDUP_VERDICTS))
        errors.append(f"{where} has an unfilled or unknown Verdict {verdicts[0]!r} "
                      f"(expected one of {options})")
    checked = [m.group("value").strip() for m in CHECKED_AT_RE.finditer(text)]
    if not checked or not checked[0]:
        errors.append(f"{where} must record a non-empty 'Checked at:' date")
    else:
        try:
            datetime.fromisoformat(checked[0])
        except ValueError:
            errors.append(f"{where} has an invalid 'Checked at:' value: {checked[0]!r}")
    missions = [m.group("value").strip() for m in MISSION_LINE_RE.finditer(text)]
    if missions and mission_id and missions[0] != mission_id:
        errors.append(f"{where} records Mission {missions[0]!r}, expected {mission_id!r}")
```

接入 `check_flow`（原 `:501-510`）：路径形态校验之后，`elif root is not None:` 里 `check_gate_file`，且 `mission.get("status") != "draft"` 时再 `check_dedup_record`。
接入 `check_hires`：`brief` 与 `delivered` 状态的 `evidence` 同样在 `root is not None` 时 `check_gate_file`。
`validate()` 末尾：`check_flow(mission, team, errors, root)`、`check_hiring(..., root)`。
`main()`：

```python
def detect_root(manifest_path, explicit):
    if explicit:
        return Path(explicit).expanduser().resolve()
    for candidate in (manifest_path.resolve().parent, *manifest_path.resolve().parents):
        if (candidate / ".git").exists():
            return candidate
    return Path.cwd().resolve()

parser.add_argument("--root", help="Repository root for gate checks; "
                    "default: nearest .git ancestor, else cwd")
root = detect_root(path, args.root)
errors = validate(mission, root)
if path.name == "mission.json" and path.parent.parent.name == "missions":
    expected_dir = path.parent.name
    if isinstance(mission.get("mission_id"), str) and mission["mission_id"] != expected_dir:
        errors.append(f"mission_id {mission['mission_id']!r} must match "
                      f"its directory name {expected_dir!r}")
```

### P0-2 `init_mission.py`

```python
from validate_mission import validate   # 同目录
# 原 :113 的 out.mkdir(...) 后移到 validate() 之后
mission = { ... }
errors = validate(mission)
if errors:
    parser.error("refusing to write an invalid Mission manifest:\n  " + "\n  ".join(errors))
out.mkdir(parents=True, exist_ok=True)
(out / "mission.json").write_text(...)
```

### P0-4 `bin/dsh-agent-mission-team.mjs`

```js
async function update({ profile, source, force }) {
  const manifest = await readManifest(profile);
  const current = installedSpec(manifest);
  if (!current) {
    throw new Error(`profile「${profile}」尚未安装 ${PACKAGE_NAME}，请先运行 install。`);
  }
  const isLocal = Boolean(current.spec && isLocalSpec(current.spec));
  if (isLocal && !force) throw localInstallError(profile, current.spec);
  if (isLocal || (source && source !== current.spec)) {
    const target = source ?? resolveSource(process.env[SOURCE_ENV] ?? DEFAULT_SOURCE);
    return install({ profile, source: target, force });
  }
  const before = await installedVersion(profile);
  runDsh(['plugin', '--profile', profile, 'update', '--latest', '--save-exact', PACKAGE_NAME]);
  await report(profile, before);
}
```

不变量：`install()` 不变（`current && !source` 仍表示保持渠道）；`update()` 负责把「本地 + force」翻译成显式 source。

### P0-5 `scripts/install_codebuddy.py`

```python
def is_within(child, parent):
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False

def plan(target):
    """Validate every destination before touching the filesystem."""
    skill_dest = target / "skills" / "agent-mission-team"
    agent_dest = target / "agents"
    memory = target / "CODEBUDDY.md"

    if target == ROOT.resolve():
        fail("target must not be the repository root; pass the .codebuddy directory instead")

    for path in (skill_dest, agent_dest, memory):
        if path.is_symlink():
            fail(f"refusing to write through a symbolic link: {path}")

    skill_resolved = skill_dest.resolve()
    if skill_resolved == SKILL_SRC or is_within(skill_resolved, SKILL_SRC) or is_within(SKILL_SRC, skill_resolved):
        fail("skill destination overlaps the source skill directory "
             f"({skill_dest} -> {skill_resolved}); choose a target outside the repository")

    agent_resolved = agent_dest.resolve()
    if agent_resolved == AGENT_SRC or is_within(agent_resolved, AGENT_SRC) or is_within(AGENT_SRC, agent_resolved):
        fail(f"agents destination overlaps the source agents directory: {agent_dest}")

    for path, label in ((skill_dest, "skill destination"),
                        (agent_dest, "agents destination"), (memory, "CODEBUDDY.md")):
        resolved = path.resolve()
        if resolved != target and not is_within(resolved, target):
            fail(f"{label} would be written outside the target directory: {path} -> {resolved}")

    if skill_dest.exists() and not skill_dest.is_dir():
        fail(f"skill destination exists but is not a directory: {skill_dest}")
    if agent_dest.exists() and not agent_dest.is_dir():
        fail(f"agents destination exists but is not a directory: {agent_dest}")
    if memory.exists() and not memory.is_file():
        fail(f"CODEBUDDY.md exists but is not a regular file: {memory}")

    return {"skill": skill_dest, "agents": agent_dest, "memory": memory}
```

```python
def install_skill(skill_src, skill_dest):
    """Copy to a staging directory first, then swap; never delete the source."""
    staging = skill_dest.parent / f".{skill_dest.name}.tmp-{os.getpid()}"
    backup = skill_dest.parent / f".{skill_dest.name}.bak-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    try:
        staging.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_src, staging, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        if skill_dest.exists():
            skill_dest.rename(backup)
        try:
            staging.rename(skill_dest)
        except OSError:
            if backup.exists():
                backup.rename(skill_dest)   # 回滚到旧版本，而不是留半装
            raise
        if backup.exists():
            shutil.rmtree(backup)
    except OSError as exc:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        fail(f"cannot install the skill: {exc}")
```

`update_memory`：签名改 `update_memory(path)`，写 `path.with_name(f"{path.name}.tmp")` 后 `os.replace`。
`main()` 顺序：解析参数 → 收集 agents → `destinations = plan(target)` → 冲突检查（无 `--force` 时）→ 每个 agent 目标 `is_symlink()` 预检 → `--dry-run` 打印后 return → `install_skill` → 逐文件 `copy2` → `update_memory`。**所有 `plan()` 检查必须在任何写操作之前**。

### P0-6 `scripts/check_package.py`

```python
SCHEMA_KEYWORDS = frozenset({
    "$schema", "$id", "title", "description",
    "type", "required", "properties", "additionalProperties", "items",
    "const", "enum", "minLength", "maxLength", "pattern",
    "minItems", "maxItems", "uniqueItems", "minimum", "maximum", "format",
})
SUPPORTED_FORMATS = frozenset({"date-time"})

def assert_supported_schema(schema, path="$"):
    if not isinstance(schema, dict):
        fail(f"{path}: schema node must be an object")
    unknown = sorted(set(schema) - SCHEMA_KEYWORDS)
    if unknown:
        fail(f"{path}: schema uses keywords this checker does not implement: {unknown}")
    fmt = schema.get("format")
    if fmt is not None and fmt not in SUPPORTED_FORMATS:
        fail(f"{path}: schema uses an unsupported format: {fmt!r}")
    if isinstance(schema.get("items"), list):
        fail(f"{path}: tuple-form items is not supported")
    for key, child in schema.get("properties", {}).items():
        assert_supported_schema(child, f"{path}.properties.{key}")
    if isinstance(schema.get("items"), dict):
        assert_supported_schema(schema["items"], f"{path}.items")

def json_same(left, right):
    """JSON value equality: true != 1, numbers compare by value."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(json_same(a, b) for a, b in zip(left, right))
    if isinstance(left, dict) and isinstance(right, dict):
        return set(left) == set(right) and all(json_same(left[k], right[k]) for k in left)
    return type(left) is type(right) and left == right
```

`schema_errors()` 重写要点：① 先判 `type`（数组形式用 `any`），不匹配立即返回（修掉 dict 分支提前 return）；② dict：`required` / `additionalProperties: false` / 递归 properties；③ list：`minItems` / `maxItems` / `uniqueItems`（`json_same` 两两比较）/ 递归 items；④ 标量：`const`/`enum`（`json_same`）、`minLength`/`maxLength`、`pattern`（`re.search`，非法正则 `fail`）、`format: date-time`、`minimum`/`maximum`（排除 bool）。

新增 `check_missions()`：对 `missions/*/mission.json` 逐个跑 schema + CLI；`check_example()` 用临时 root 提供示例引用的闸门文件并传 `--root`；`check_init()` 的 `out` 改为 `Path(tmp)/"missions"/"SMOKE-M-001"` 且两次校验都带 `--root tmp`。

**schema 同步修改**（`mission.schema.json`）：

```json
"schema_version": {"type": "integer", "const": 1},
"mission_id": {"type": "string", "minLength": 3, "maxLength": 64,
               "pattern": "^[A-Za-z0-9][A-Za-z0-9_-]*$"},
```

11 处路径类 `pattern` 统一加盘符负向断言：`^(?![A-Za-z]:)(?!/)(?!.*\\\\)(?!.*(?:^|/)\.\.(?:/|$)).+$`；`scope.allowed_paths.items` / `scope.forbidden_paths.items` 加上同一 pattern（这是让 `["/"]` 真正被拒绝的唯一办法）。

### P1-8

```python
def tracked_files():
    git = shutil.which("git")
    if git is None:
        fail("git is required to compare the packed file list with git ls-files")
    result = run([git, "ls-files", "-z"], cwd=ROOT)
    if result.returncode != 0:
        fail(f"git ls-files failed: {result.stderr.strip()}")
    return {entry for entry in result.stdout.split("\0") if entry}

# check_packed_files 内、required 检查之后：
    untracked = sorted(packed - tracked_files())
    if untracked:
        fail(f"packed tarball contains files that are not tracked by git: {untracked}")
```

`package.json` 的 `files`：删 `"docs/"`，替换为 7 个已跟踪文件：

```json
"docs/.nojekyll",
"docs/faq.md",
"docs/index.html",
"docs/playbook.html",
"docs/quickstart.md",
"docs/releasing.md",
"docs/assets/architecture.svg"
```

`.npmignore` **不改**（对 `files` 命中项无效，改了只制造假象）。

### P1-7

```yaml
      - name: Run validator unit tests
        run: python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v
```

```json
"test": "python3 scripts/check_package.py && python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'"
```

## 4. 测试计划

| P0 | 文件 | 用例 | 断言 |
|---|---|---|---|
| P0-1 | `test_validate_mission.py` | `EnumGuardTest`（4+） | `validate()` 不抛异常；错误含字段名与 `string`；bool `schema_version` 被拒 |
| P0-2 | 同上 | `MissionIdTest` | `../../tmp/pwn`、`a/b`、`A B`、`C:\x`、`-bad`、`A*65` 全报错；`ATO-2026-014` 通过 |
| P0-3 | 同上 | `GateFileTest`（4+） | 缺文件→报错；draft 空模板→`[]`；approved 空模板→报 `Verdict`；approved 已填→`[]` |
| P0-4 | `check_package.py` 的 `check_cli` | 假 dsh | argv 含 `add` 与 `github:OOOm/agent-mission-team`，exit 0 |
| P0-5 | `check_package.py` 的 `check_codebuddy` | 3 个 | `--target . --force`、符号链接、`CODEBUDDY.md` 是目录，三者均非 0 且源码完好 |
| P0-6 | 新 `SchemaCheckerTest` | 5+ | `schema_version: true`、`C:/Windows/x.dll`、重复 roles、21 条 assignments、`wip.ready: 10` 均报错；example 通过 |
| P0-6 | 新 `SchemaValidatorParityTest` | 2 | 枚举集合与 validator 常量相等；`mission_id` pattern/maxLength 相等 |

`_MissionTestCase` 新增 `assert_error_under(mission, root, *fragments)`。

## 5. 施工顺序（每步独立可回滚）

1. P0-1（check_enum + 7 处替换 + `is_int` 两处）→ `EnumGuardTest`
2. P0-2（validator 正则 + schema + init 自检）→ `MissionIdTest`
3. P0-3（root 参数、三 helper、detect_root、example/init 的 --root 适配）→ `GateFileTest`。**此步必须同时改 `check_example`/`check_init`，否则 `check_package.py` 立刻红**
4. P0-6（schema_errors 重写 + assert_supported_schema + check_missions + schema 的 3 处）→ `SchemaCheckerTest` + parity
5. P0-4（`update()`）→ `check_cli` 用例
6. P0-5（安装器预检/暂存/原子写）→ `check_codebuddy` 三个用例
7. P1-7（workflow + `npm test`）
8. P1-8（`files` 收窄 + `tracked_files()`）

## 6. 硬性禁止

- 不改 `assets/`、`docs/`、`CHANGELOG.md`、`README.md`。
- 不升 `package.json` 的 `version`（`check_version_docs()` 要求 README 含新 tarball 名）。
- 不用 `.npmignore` 解决打包。
- 不把 `validate()` 的 `root` 改成必填。
- 不校验 `flow.work_index` 的存在性。
- 不让 `hires[].write` 与 `scope.allowed_paths` 求交。
- 不重写验证器、不做全仓格式化。

```text
Recorded (REVIEWER): REV-01 — 2026-12-03T14:53+08:00
```
