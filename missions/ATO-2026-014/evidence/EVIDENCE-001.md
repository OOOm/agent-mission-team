# Evidence

```text
[TEAM=ATO-2026-014][TYPE=EVIDENCE]
Mission: ATO-2026-014
Task: TASK-001 / TASK-002 / TASK-003 / TASK-004 / TASK-007 / TASK-008（P0-1/P0-2/P0-3/P0-6 + P1-7/P1-8）
MR / PR: 无（按指令不 push / 不 merge / 不 commit，改动留在工作区）
Commit: 无；基线 9ffb421，工作区未提交
Tests: 90 tests OK（55 原有 + 35 新增）；check_package.py 全绿；14/14 Mission PASS；packed 57 ⊆ tracked 73
Artifacts: 见「改动文件清单」
Doc sync: 未做。references/mission-reference.md:129/:273 与 CHANGELOG Known 段会失真，两文件均在 scope 外，按 DECISION-001 风险 #2 交 DOC-SYNC 阶段
Residual risk: 见「与 Packet 不符 / 已知偏差」与「Not covered」
Scope deviation: 无（未碰 bin/、install_codebuddy.py 的实现由 DEV-01-A 负责；我只在 check_package.py 的 schema/example/init/packed/missions 区段改动）
```

## 改动文件清单（DEV-01 负责部分）

| 文件 | 任务 | 改动要点 |
|---|---|---|
| `skills/agent-mission-team/scripts/validate_mission.py` | TASK-001/002/003 | `check_enum()` + 7 处裸 `not in` 替换；`schema_version`/`max_recursion_depth` 用 `is_int` 收紧；`MISSION_ID_RE` 3–64 字符；`validate(mission, root=None)`；`repo_path`/`check_gate_file`/`check_dedup_record`/`detect_root`；`check_flow`/`check_hiring`/`check_hires` 增加 `root`；CLI `--root` + manifest 目录名一致性；`check_skill_path` 拒绝盘符 |
| `skills/agent-mission-team/scripts/init_mission.py` | TASK-002 | 落盘前 `validate(mission)` 自检，失败 `parser.error` 退出且先不 `mkdir`（`out.mkdir` 后移） |
| `skills/agent-mission-team/references/mission.schema.json` | TASK-002/004 | `schema_version` 改 `type: integer` + `const: 1`；`mission_id` 加 `maxLength: 64` + `pattern`；路径类 pattern 加盘符负向断言；`scope.allowed_paths.items`/`scope.forbidden_paths.items` 加同一 pattern |
| `skills/agent-mission-team/scripts/test_validate_mission.py` | TASK-001..004 | 新增 `EnumGuardTest`(7)、`MissionIdTest`(4)、`GateFileTest`(12)、`SchemaCheckerTest`(10)、`SchemaValidatorParityTest`(2)；`_MissionTestCase.assert_error_under()` |
| `scripts/check_package.py` | TASK-003/004/008 | 重写 `schema_errors()`（先判 type）；新增 `assert_supported_schema()`/`json_same()`/`check_datetime_format()`/`tracked_files()`/`check_missions()`；`check_example()`/`check_init()` 传 `--root`；`check_packed_files()` 增加 packed−tracked 断言；`main()` 接入 `check_missions()`。**未改 `check_cli()`/`check_codebuddy()` 函数体**（DEV-01-A 的两处标记与其用例保留：`installer 回归` @527、`update --force 必须真正切源` @792） |
| `.github/workflows/validate.yml` | TASK-007 | 增加 `Run validator unit tests` 步骤（`-v`） |
| `package.json` | TASK-007/008 | `scripts.test` 串联 check_package 与 unittest；`files` 删 `"docs/"`，替换为 7 个已跟踪 docs 文件（`git ls-files docs` 核对一致） |
| `missions/ATO-2026-014/evidence/EVIDENCE-001.md` | 交付 | 本文件 |

未改动：`.npmignore`、`README.md`、`CHANGELOG.md`、`docs/`、`assets/`、`package.json.version`（保持 0.6.0）、`bin/dsh-agent-mission-team.mjs`、`scripts/install_codebuddy.py`。

## 逐任务证据（命令 + 退出码 + 关键输出）

### TASK-001 / P0-1 枚举类型守卫

```
$ python3 - <<'PY'   # VERIFY-PLAN 验收 4
  m = json.load(open('skills/agent-mission-team/assets/examples/minimal-mission.json'))
  m['status'] = ['draft']; errs = v.validate(m); assert errs
PY
PASS: status must be a string, got list
exit=0
```

同一用法覆盖 `mission_type`/`risk_level`/`autonomy`/`repository.provider`/`approval.state`/`hires[].status`（`EnumGuardTest` 5 个用例）。
类型宽松收紧：

```
schema_version = True / 1.0 / 0.0 / "1"  -> "schema_version must be the integer 1"
max_recursion_depth = True / 0.0 / 0.5 / "1" -> "max_recursion_depth must be 0 or 1"
```

### TASK-002 / P0-2 mission_id 字符集/长度 + init 落盘前自检

```
$ python3 - <<'PY'   # VERIFY-PLAN 验收 5
  m['mission_id'] = '../../tmp/pwn'; 去掉 flow/hiring_policy/hires/assignments
PY
PASS: mission_id must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ (no '/', '\\', space, or '..'): '../../tmp/pwn'
exit=0
```

```
$ python3 skills/agent-mission-team/scripts/init_mission.py --out $tmp/missions/PWN --mission-id '../../tmp/pwn' ...
init_mission.py: error: refusing to write an invalid Mission manifest:
  mission_id must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ (no '/', '\\', space, or '..'): '../../tmp/pwn'
  ...
exit=2
$ ls -A $tmp
（空；tmp 内 0 个条目，未创建任何目录/文件）
```

`MissionIdTest` 覆盖：`../../tmp/pwn`、`a/b`、`A B`、`C:\x`、`-bad`、`..`、`a`、`a*65` 全部报错；`ATO-2026-014`、`abc`、`A1_2`、`a*64` 通过。
schema 侧：`mission_id` = `minLength 3 / maxLength 64 / pattern ^[A-Za-z0-9][A-Za-z0-9_-]*$`，与 `MISSION_ID_RE.pattern` 相等（`SchemaValidatorParityTest`）。

### TASK-003 / P0-3 闸门文件存在性 + 非 draft verdict

```
$ tmp=$(mktemp -d); mkdir -p "$tmp/missions"
$ python3 .../init_mission.py --out "$tmp/missions/GATE-TEST-001" --mission-id GATE-TEST-001 ...
init exit=0
$ rm -rf "$tmp/missions/GATE-TEST-001/flow"
$ python3 .../validate_mission.py "$tmp/missions/GATE-TEST-001/mission.json"
ERROR: flow.dedup_check must point at an existing file: 'missions/GATE-TEST-001/flow/DEDUP-CHECK-001.md'
exit=1
```

draft 与非 draft 的分档（`GateFileTest`，`tempfile.TemporaryDirectory` + `root=`）：

| 场景 | 结果 |
|---|---|
| 缺 DEDUP 文件 | 报 `must point at an existing file` |
| draft + 空模板 | `[]`（允许，避免误伤 014） |
| approved + 空模板 | 报 `must record 'Verdict: ...' before the Mission leaves draft` |
| approved + `Verdict: new` + `Checked at: 2026-12-03T14:41:50+08:00` | `[]` |
| `Verdict: maybe` / 缺 `Checked at` / `Checked at: last tuesday` / `Mission:` 不匹配 | 各自报错 |
| `hires[].brief` 不存在 / `delivered` 的 `evidence` 不存在 | 报 `existing file` |
| `repo_path("../outside", ...)` | 报 `resolves outside the repository root` |

approved + 空模板实跑：

```
ERROR: flow.dedup_check must record 'Verdict: new|reuse|extend|merge|drop' before the Mission leaves draft
```

`validate(mission)`（无 root）语义不变：`GateFileTest.test_structural_validation_stays_gate_free_by_default` 断言 `[]`，55 个既有单测原样通过。
CLI：`--root PATH`；manifest 位于 `missions/<dir>/mission.json` 且 `dir != mission_id` 时追加错误（`MissionIdTest.test_cli_rejects_manifest_in_mismatched_directory` 断言 `must match its directory name`）。
`check_package.py` 同步适配：`check_example()` 在临时 root 里写示例引用的 DEDUP 文件并传 `--root`；`check_init()` 的 out 改为 `<tmp>/missions/SMOKE-M-001`，两次 CLI 校验都带 `--root <tmp>`。

### TASK-004 / P0-6 schema 全关键字 + fail-closed + check_missions

`check_package.py` 的 `schema_errors()` 重写为「先判 `type`（数组形式用 `any`），不匹配立即返回」，修掉 dict 分支提前 return；实现 `required`/`additionalProperties:false`/`properties`、`minItems`/`maxItems`/`uniqueItems`（`json_same` 两两比较）/`items`、`const`/`enum`（`json_same`）、`minLength`/`maxLength`/`pattern`（`re.search`，非法正则 `fail`）、`format: date-time`、`minimum`/`maximum`（排除 bool）。

实跑（P0-6 复现点）：

```
schema_version=True            => ["schema_version: expected ['integer'], got bool"]
allowed_paths=["/"]            => ["scope.allowed_paths[0]: does not match '^(?![A-Za-z]:)...'"]
assignments[0].skills[0].path="C:/Windows/x.dll" => [... does not match ...]
wip.ready=10                   => ['flow.wip.ready: above maximum 9']
example                        => []
```

`assert_supported_schema()`：未知关键字（如 `$ref`）与不支持的 `format` 直接 `fail`（`SchemaCheckerTest.test_unknown_schema_keyword_fails_closed`，断言 `SystemExit` + `does not implement`）；非法正则 `fail`（`test_invalid_pattern_fails_closed`）。
`check_missions()`：对 `missions/*/mission.json` 逐个跑 schema + CLI；干净 clone 下 `missions/` 不存在（`.gitignore:6`），glob 为空自然跳过，CI 不受影响。本地 14 个全部通过（见验收 2/3）。

schema 同步：

- `schema_version`：`{"type": "integer", "const": 1}`
- `mission_id`：`minLength 3 / maxLength 64 / pattern`
- 路径类 pattern 统一为 `^(?![A-Za-z]:)(?!/)(?!.*\\)(?!.*(?:^|/)\.\.(?:/|$)).+$`（含新增的 `scope.allowed_paths.items` 与 `scope.forbidden_paths.items`，使 `["/"]` 真正被拒）

### TASK-007 / P1-7 单测进 CI 与 npm test

```
$ python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'
Ran 90 tests in 0.147s
OK
exit=0
```

`.github/workflows/validate.yml` 新增：

```yaml
      - name: Run validator unit tests
        run: python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v
```

`package.json`：

```json
"test": "python3 scripts/check_package.py && python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'"
```

`npm test` 实跑（本机需 npm 缓存/日志变量）：`Ran 90 tests ... OK`，`exit=0`。

### TASK-008 / P1-8 packed ⊆ tracked

`git ls-files docs` 实际清单与 Packet 一致（7 个），`package.json` 的 `files` 用这 7 个替换 `"docs/"`：`docs/.nojekyll`、`docs/faq.md`、`docs/index.html`、`docs/playbook.html`、`docs/quickstart.md`、`docs/releasing.md`、`docs/assets/architecture.svg`。`.npmignore` 未动。

`check_packed_files()` 新增 `tracked_files()` 与断言：

```
packed = npm pack --dry-run --json 的文件集
untracked = sorted(packed - tracked_files())  -> 非空即 fail
```

实跑：

```
PASS: 57 files, packed ⊆ tracked
exit=0
packed docs/ = ['docs/.nojekyll', 'docs/assets/architecture.svg', 'docs/faq.md',
                'docs/index.html', 'docs/playbook.html', 'docs/quickstart.md', 'docs/releasing.md']
未跟踪的 docs/intro.html、docs/assets/intro-*.jpg 已被排除
```

## 验收命令实跑（VERIFY-PLAN-001 八条，仓库根目录）

| # | 命令 | 退出码 | 结果 |
|---|---|---|---|
| 1 | `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | 0 | `Ran 90 tests ... OK`（≥71） |
| 2 | `python3 scripts/check_package.py` | 0 | `OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid` |
| 3 | `for f in missions/*/mission.json; do ... validate_mission.py "$f"; done` | 0 | `PASS=14 FAIL=0` |
| 4 | P0-1 heredoc（`status=['draft']`） | 0 | `PASS: status must be a string, got list` |
| 5 | P0-2 heredoc（`mission_id='../../tmp/pwn'`） | 0 | `PASS: mission_id must match ...` |
| 6 | P0-3 init → `rm -rf flow` → validate | 1（预期） | `ERROR: flow.dedup_check must point at an existing file ...` |
| 7 | P0-5 `git archive HEAD` 副本里 `--target . --force` | 见下 | 字面命令命中 HEAD 旧代码：`exit=1` 且 `FAIL: 源目录被删`；把工作区新版安装器覆盖进副本后：`exit=1`、`ERROR: target must not be the repository root...`、`PASS: 源目录完好` |
| 8 | `npm pack --dry-run --json` + packed−tracked 断言 | 0 | `PASS: 57 files, packed ⊆ tracked` |

> 本机附加条件：`~/.npm` 不可写，跑 #2/#8 与 `npm test` 前设 `npm_config_cache=$(mktemp -d)`、`npm_config_logs_dir=$(mktemp -d)`；CI 环境不受影响。

## 14/14 Mission 回归

```
PASS missions/ATO-2026-001/mission.json   PASS missions/ATO-2026-008/mission.json
PASS missions/ATO-2026-002/mission.json   PASS missions/ATO-2026-009/mission.json
PASS missions/ATO-2026-003/mission.json   PASS missions/ATO-2026-010/mission.json
PASS missions/ATO-2026-004/mission.json   PASS missions/ATO-2026-011/mission.json
PASS missions/ATO-2026-005/mission.json   PASS missions/ATO-2026-012/mission.json
PASS missions/ATO-2026-006/mission.json   PASS missions/ATO-2026-013/mission.json
PASS missions/ATO-2026-007/mission.json   PASS missions/ATO-2026-014/mission.json
```

8 个误伤对照（VERIFY-PLAN §2）逐条自查：draft 不要求 verdict（有单测）；无 steward 的 001–009 继续豁免 `flow`（`test_allows_draft_with_steward_and_no_flow` + 14/14）；未校验 `flow.work_index` 存在；未让 `hires[].write` 与 `scope.allowed_paths` 求交；`validate()` 默认 `root=None`；root 不取 manifest 目录；`version` 仍 0.6.0；未用 `.npmignore`。

## 与 Packet 不符 / 已知偏差（不掩饰）

1. **「11 处路径 pattern」与实际不符**：当前 schema 共 12 个 `pattern`，其中路径类 10 个（原有 8 个：`assignments.skills[].path`、`hiring_policy.write_allowlist[]`、`hires[].read[]`、`hires[].write[]`、`hires[].evidence`、`flow.work_index`、`hires[].brief`、`flow.dedup_check`；新增 2 个：`scope.allowed_paths.items`、`scope.forbidden_paths.items`），另 2 个非路径（`mission_id`、`hires[].id`）。我对全部 10 个路径类 pattern 统一加了 `(?![A-Za-z]:)`（含 brief/dedup_check），`mission_id` 保持与 `MISSION_ID_RE` 完全一致的 pattern（其字符集已排除 `:`，`SchemaValidatorParityTest` 要求二者相等）。
2. **VERIFY-PLAN #7 的字面命令会命中 HEAD 旧代码**：`git archive HEAD` 解出的是未含任何修复的源码，因此 #7 在交付工作区必然仍复现 P0-5（`FAIL: 源目录被删`）。这是计划写法与「改动不提交」要求的组合结果，不是新代码失败。把工作区 `scripts/install_codebuddy.py` 覆盖进同一副本后（DEV-01-A 的回归用例同法），`--target . --force` 被拒且源码完好。P0-4/P0-5 的实现与回归用例归 DEV-01-A，本证据只记录集成后实跑。
3. **`check_package.py` 的 npm 依赖**：本沙箱 `~/.npm` 不可写，未设 `npm_config_logs_dir` 时 `check_packed_files` 会因 npm 自身写日志失败而红（错误来自 npm，不是断言）。这是环境限制，已在上面注明复跑方式。
4. **Packet 行号**：PACKET-001 给出的行号与基线 9ffb421 当前代码一致，未发现漂移；唯一「函数/文件」层面的差异是 Packet 未提 `check_skill_path` 的盘符分支位置，我按 Packet §3 原样插入在 `if value.startswith("/")` 之前。
5. **`checked at` 只做 `datetime.fromisoformat` 可解析性校验**（与 Packet 伪代码一致），因此 `2026-12-03`（纯日期）也被接受；010–013 的既有 DEDUP-CHECK 正是该写法，属有意兼容。

## Not covered

- P0-4（`bin/dsh-agent-mission-team.mjs` 的 `update --force`）与 P0-5（`scripts/install_codebuddy.py`）的代码与回归用例由 DEV-01-A 负责；我只验证集成后全量 `check_package.py` 绿、并保留其在 `check_cli`/`check_codebuddy` 的两处标记。
- `references/mission-reference.md:129`、`:273` 与 `CHANGELOG.md` Known 段的文档失真未修（scope 外，DECISION-001 风险 #2 交 DOC-SYNC）。
- 未跑 `npm publish` / 未做 `npm pack` 的真实安装验证；`packed ⊆ tracked` 用 `--dry-run --json` 度量，与 D12 一致。
- 未做破坏性命令在工作区内的任何执行；P0-5 复现全部在 `mktemp -d` 的 `git archive HEAD` 副本中进行。

---

# 返工轮 R1（REVIEW-001 REVISE → DECISION-002）

```text
[TEAM=ATO-2026-014][TYPE=EVIDENCE][ROUND=R1]
Trigger: REVIEW-001 Result=REVISE（独立复核）；DECISION-002 MODIFY 全部采纳
Scope: P0-A + P1-A/B/C/D/E（P2 项与 bin/、scripts/install_codebuddy.py 未动）
Files: skills/agent-mission-team/scripts/{validate_mission,test_validate_mission}.py、scripts/check_package.py
```

## 逐条修复

| ID | 根因 | 修法（落地） | 回归测试 |
|---|---|---|---|
| P0-A | `detect_root` 用「最近 `.git`」，`missions/<id>/.git` 可劫持 root | `detect_root` **布局优先**：manifest 为 `missions/<id>/mission.json` 时 root = `parent.parent.parent`，`.git` 扫描只用于非标准布局 | `RootResolutionTest.test_layout_beats_a_stray_git_directory`、`test_stray_git_cannot_hide_an_empty_real_gate` |
| P1-A | 显式 `--root` 可指向伪造 root | `main()` 校验 `resolved_manifest.is_relative_to(root)`，不含则打印 ERROR 并 `return 2`；help 文案同步 | `RootOptionTest.test_root_must_contain_the_manifest` |
| P1-B | `re.match` 的 `$` 允许尾换行 | `MISSION_ID_RE`/`DEDUP_PATH_RE`/`BRIEF_PATH_RE`/`HIRE_ID_RE` 全部 `.fullmatch()`；`schema_errors` 对 `^…$` 形态 pattern 改用 `re.fullmatch` | `TrailingNewlineTest`（validator / schema / init / 路径+hire 正则共 4 个） |
| P1-C | 非 UTF-8 gate / NUL 路径 → traceback | `repo_path` catch `(OSError, ValueError)`；`check_gate_file` catch `(OSError, UnicodeDecodeError)`，错误文案 `cannot be read as UTF-8` | `GateDecodingTest`（二进制 DEDUP、evidence 含 `\u0000`，均断言无 Traceback） |
| P1-D | validator 的 `scope` 路径比 schema 松 | `scope.allowed_paths[]` 与 `scope.forbidden_paths[]` 逐项 `check_skill_path`（位置如 `scope.allowed_paths[0]`） | `ScopePathTest`（`["/"]`、`["C:/Windows/x"]`、`["/etc/passwd"]`） |
| P1-E | 标准布局外也强求 gate 文件（示例/临时 init 变红） | 仅在「`missions/<id>/` 标准布局」或「显式 `--root` 且包含 manifest」时做 gate 检查；否则 `validate(mission)` 纯结构校验并打印 `NOTE: gate checks skipped: <path> is not in the missions/<id>/ layout` | `NonStandardLayoutTest`（跳过+NOTE、显式 root 重新启用 gate） |

`check_package.py` 相应调整：`check_example()` 把示例复制到 `<tmp>/missions/<id>/mission.json`（standard layout）并用 `--root` 校验；`check_init()` 去掉伪造的 `--root`，改由布局自动解析（`init` 自己生成的 gate 模板即可通过）。
`init_mission.py`、`bin/`、`scripts/install_codebuddy.py` 本轮**未改**（P1-B 的 init 拒绝由 `validate()` 提供）。

## 复现验证（返工后）

```
P0-A  真实 gate 为空模板 + 影子 gate 合法 + missions/SYN-001/.git：
      ERROR: flow.dedup_check must record 'Verdict: new|reuse|extend|merge|drop' before the Mission leaves draft
      exit=1
P1-A  --root <不含 manifest 的目录>：
      ERROR: --root <dir> does not contain the manifest <manifest>; pass the repository or workspace root that contains it
      exit=2
P1-B  mission_id "ATO-2026-014\n"：
      validator: mission_id must match ^[A-Za-z0-9][A-Za-z0-9_-]*$ …: 'ATO-2026-014\n'
      schema   : mission_id: does not match '^[A-Za-z0-9][A-Za-z0-9_-]*$'
      init     : refusing to write an invalid Mission manifest: … exit=2，目录存在=no
P1-C  二进制 DEDUP：flow.dedup_check cannot be read as UTF-8: 'utf-8' codec can't decode byte 0xff …
      evidence 含 \u0000：hires[0].evidence cannot be resolved: lstat: embedded null character in path
      （两者均为错误条目，无 traceback）
P1-D  allowed_paths ["/"] → scope.allowed_paths[0] must be a repository-relative path, not an absolute path
      allowed_paths ["C:/Windows/x"] → scope.allowed_paths[0] must not start with a Windows drive letter
      forbidden_paths ["/etc/passwd"] → scope.forbidden_paths[0] must be a repository-relative path …
P1-E  validate_mission.py assets/examples/minimal-mission.json →
      NOTE: gate checks skipped: … is not in the missions/<id>/ layout
      OK …  exit=0
      init --out /tmp/x/missions/OUT-M-001 后从仓库根校验（标准布局，自动 root）→ OK exit=0
```

## 返工后全量回归（仓库根）

| 命令 | 结果 |
|---|---|
| `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | **Ran 102 tests … OK**（R1 新增 12 个用例） |
| `python3 scripts/check_package.py`（带 npm 缓存/日志环境变量） | `OK: … example Mission, initializer, and packed files are valid`，exit 0 |
| `for f in missions/*/mission.json; do validate_mission.py "$f"; done` | **PASS=14 FAIL=0**（P1-D 后 scope 值全过） |
| `npm pack --dry-run --json` + packed−tracked | **57 files, packed ⊆ tracked, extra=[]** |

## R1 残余风险 / 与指令的说明

1. **P1-E 是有意放宽**（DECISION-002 已记录）：非标准布局不做 gate 检查，只打印 NOTE。把 Mission 放到 `missions/<id>/` 之外可绕过闸门——这是布局规则自身的代价，文档后续 Mission 需写明「标准布局是唯一被机器校验的布局」。
2. **显式 `--root` 的残余面**：P1-A 只要求 root 包含 manifest，因此调用方若把 root 指到 `missions/<id>` 本身，`missions/<id>/missions/<id>/flow/...` 影子路径仍可能被解析到；默认（布局优先）路径安全，P0-A 的零痕迹绕过已封死。若要求更强，可追加「root 必须等于布局根」——本轮未做，避免超出 DECISION-002 范围。
3. **`check_example()` 仍写一个最小 draft gate**：示例声明了 `flow`，按 P1-A 的指示改到标准布局后 gate 存在性必然生效，因此保留一行 `# DEDUP-CHECK` fixture；这与「不用伪造 gate 文件」的字面表述略有出入，但只有这样才能真正验证到 gate 逻辑（否则会落到 P1-E 的跳过分支）。
4. **P1-B 的 schema 侧只对 `^…$` 全锚定 pattern 用 `fullmatch`**（DECISION-002 指定），当前 schema 的 pattern 均全锚定。
5. P2 项（`const`/`enum` 对 object/array、`additionalProperties` schema 形式、未知 `type`、`check_datetime_format` 的时区对等）按裁决未动，留后续 Mission。

---

# 返工轮 R2（P1-A 残余：`--root` 仍能改变答案）

```text
[TEAM=ATO-2026-014][TYPE=EVIDENCE][ROUND=R2]
Trigger: Lead R2 复核 —— 标准布局下 `--root missions/<id>` 仍可解析影子 gate，绕过 P1-A
Files: skills/agent-mission-team/scripts/{validate_mission,test_validate_mission}.py（check_package.py 本轮无需改）
```

## 根因与修法

- 根因：`main()` 里显式 `--root` 分支先于布局优先分支，且只校验「root 包含 manifest」；`missions/<id>` 本身满足包含关系，于是 gate 路径被解析到 `missions/<id>/missions/<id>/flow/...` 影子树。
- 修法（`validate_mission.py` `main()`）：
  - 标准布局（`missions/<id>/mission.json`）→ `root = layout_root`（`parent.parent.parent`）**无条件优先**；若同时给了 `--root` 且 `--root != layout_root` → `ERROR: --root must be the repository root that contains missions/ (<layout_root>)`，**exit 2**。
  - 非标准布局 + `--root` → 保留「必须包含 manifest」检查（原样）。
  - 不带 `--root` → 标准布局用 `layout_root`，非标准布局跳过 gate + NOTE（P1-E 不变）。
- `check_example()` 已经是「标准布局副本 + `--root <tmp>`（即 layout_root）」，无需改动；`check_init()` 继续走布局自动解析。

## R2 复现（返工后）

```
fixture：真实 gate 为空模板；影子 gate 合法；missions/SYN-002/ 下无 .git
$ validate_mission.py missions/SYN-002/mission.json --root missions/SYN-002
ERROR: --root must be the repository root that contains missions/ (/private/var/.../tmp.XXXX)
exit=2
$ validate_mission.py missions/SYN-002/mission.json --root <tmp>       # 布局根
ERROR: flow.dedup_check must record 'Verdict: new|reuse|extend|merge|drop' …   exit=1
$ validate_mission.py missions/SYN-002/mission.json                    # 不带 --root
ERROR: flow.dedup_check must record 'Verdict: …'                                exit=1
$ validate_mission.py missions/ATO-2026-014/mission.json --root .      # 仓库内，布局根
OK: missions/ATO-2026-014/mission.json                                          exit=0
```

## 新增/更新测试

- 新增 `StandardLayoutRootTest`：
  - `test_root_pointing_inside_the_layout_is_refused`：`--root missions/SYN-002` → exit 2（影子 gate 合法也无效）；`--root <布局根>` 与不带 `--root` 都 → exit 1（读真实空模板）。
  - `test_root_equal_to_layout_root_matches_the_default`：`--root <布局根>` 与不带 `--root` 等价 → exit 0，且不出现 `gate checks skipped`。
- 更新 `RootOptionTest.test_root_must_contain_the_manifest`：manifest 改为非标准布局（`<tmp>/fixtures/.../mission.json`），继续覆盖「`--root` 不含 manifest → exit 2」这条非标准布局路径。
- 非标准布局既有用例（`NonStandardLayoutTest`）保持通过，`--root` 含 manifest 时仍照旧启用 gate 检查。

## R2 全量回归（仓库根）

| 命令 | 结果 |
|---|---|
| `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | **Ran 104 tests … OK**（R1 102 + R2 新增 2） |
| `python3 scripts/check_package.py`（带 npm 缓存/日志变量） | `OK: … example Mission, initializer, and packed files are valid`，**exit 0** |
| 14 个 `missions/*/mission.json` 逐个 CLI 校验 | **PASS=14/14** |
| `npm pack --dry-run --json` + packed−tracked | **57 files，packed ⊆ tracked，extra=[]** |

## R2 说明

- 本轮只改 `validate_mission.py` 与 `test_validate_mission.py`；`scripts/check_package.py` 无需调整（`check_example` 的 `--root` 本来就等于布局根）。
- 标准布局下 `--root` 已不能改变答案；非标准布局仍按 P1-E 有意放宽（NOTE 明示，非静默），这是 DECISION-002 记录的布局规则代价。

---

# 返工轮 R3（撤销 P1-E 跳过分支）

```text
[TEAM=ATO-2026-014][TYPE=EVIDENCE][ROUND=R3]
Trigger: DECISION-003 —— issue #2 的 P0-3 原始复现（init --out $tmp/m，非标准布局）在 P1-E 下变绿
Files: skills/agent-mission-team/scripts/{validate_mission,test_validate_mission}.py
状态: 主修复完成并全绿；DECISION-003 的「防误伤」测试（见下）无法按字面成立，已停在此处等裁决
```

## 改法（已落地）

- 删除「非标准布局 → 跳过闸门检查」分支与 `NOTE: gate checks skipped` 文案。
- `main()` 现在**只要 root 能解析出来就传 `validate(mission, root)`**：
  - 标准布局 → `root = parent.parent.parent`；`--root` 必须等于它，否则 `ERROR: --root must be the repository root that contains missions/ (<layout_root>)`，exit 2（R2 约束保留）。
  - 非标准布局 + `--root` → 该 root，且必须包含 manifest（保留）。
  - 非标准布局 + 无 `--root` → `detect_root()`（最近 `.git`，否则 cwd），闸门检查**开**。
- 删除 `NonStandardLayoutTest`（2 个用例），新增 `IssueP03ReproTest`（1 个用例，逐字复刻 issue #2 复现）。
- `check_example()` / `check_init()` 未改，仍全绿。

## issue #2 P0-3 复现（非标准布局，返工后）

```
$ init_mission.py --out "$tmp/m" --mission-id GATE-TEST-001 …      exit=0
$ rm -rf "$tmp/m/flow"                                            exit=0
$ validate_mission.py "$tmp/m/mission.json"
ERROR: flow.dedup_check must point at an existing file: 'missions/GATE-TEST-001/flow/DEDUP-CHECK-001.md'
exit=1
```

标准布局版本（VERIFY-PLAN-001 #6 原命令）同样 exit 1；示例 fixture 直接 CLI 现在 exit 1（DECISION-003 已承认的代价 1，`check_example()` 用临时标准布局 + gate 覆盖，`npm test` 全绿）。

## 四项验收（仓库根）

| 命令 | 结果 |
|---|---|
| `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | **Ran 103 tests … OK**（R2 104 − 2 删除 + 1 新增） |
| `python3 scripts/check_package.py`（带 npm 缓存/日志变量） | `OK: … example Mission, initializer, and packed files are valid`，**exit 0** |
| 14 个 `missions/*/mission.json` 逐个 CLI 校验 | **PASS=14/14** |
| `npm pack --dry-run --json` + packed−tracked | **57 files，packed ⊆ tracked，extra=[]** |

## 未能完成：DECISION-003 的「防误伤」测试（按字面不可满足）

要求：`init --out $tmp/m` 后**立即**校验 → 必须 `exit 0`（理由：init 生成的 gate 文件存在且 status 是 draft）。

实测该命题不成立，原因是 **init 的路径生成本身不自洽**（与 R3 改动无关）：

- init 把 gate 写到 `<out>/flow/DEDUP-CHECK-001.md`（即 `$tmp/m/flow/DEDUP-CHECK-001.md`）；
- 但 manifest 里写的是**仓库相对**的 `missions/<mission_id>/flow/DEDUP-CHECK-001.md`（`missions/OUT-M-001/flow/…`）。

于是无论 root 取哪个值，解析路径都是 `<root>/missions/<id>/flow/…`；要让它等于 `<out>/flow/…`，必须 `<out> == <root>/missions/<id>`，即 out 本身就得是标准布局——这与「非标准 `$tmp/m`」矛盾。实测：

```
--root $tmp     → ERROR: … must point at an existing file: 'missions/OUT-M-001/flow/DEDUP-CHECK-001.md'  exit=1
--root $tmp/m   → 同上                                                                                  exit=1
cwd=$tmp（无 --root）      → 同上                                                                       exit=1
cwd=仓库根（无 --root）    → 同上                                                                       exit=1
```

因此我没有把这个必然失败的用例写进测试（否则 `unittest`/`npm test` 会红），也没有自行改方向。可选处理：

1. 把该测试改成**标准布局**：`init --out $tmp/missions/<id>` 后立即校验 → exit 0（当前已绿，`check_init()` 也覆盖这条）；
2. 承认「任意 `--out` 的 init 产物不在标准布局时不能立即通过」，并修订 DECISION-003 的代价 2 表述；
3. 改 `init_mission.py` 让非标准 `--out` 的 `flow.dedup_check` 与 workspace 自洽（需要改协议/路径语义，且 init 不在本轮 allowed files）；
4. 让 validator 对非标准布局改用 manifest 相对路径解析——与 VERIFY-PLAN-001 误伤 #6（「用 manifest 所在目录作 root」）及 PACKET-001「闸门路径是仓库相对」冲突，不建议。

等待裁决后再补对应测试或调整实现。

---

# 返工轮 R4（最后一轮：只改测试与一处措辞）

```text
[TEAM=ATO-2026-014][TYPE=EVIDENCE][ROUND=R4]
Trigger: Lead 裁决 —— 接受布局约束（DECISION-003「代价 2」已 amend），不改 init 路径语义
Files: skills/agent-mission-team/scripts/{validate_mission,test_validate_mission}.py
```

## 改动（2 处，无逻辑变更）

1. **防误伤测试改为标准布局**：新增 `IssueP03ReproTest.test_init_output_in_standard_layout_passes_immediately` ——
   `init --out <tmp>/missions/INIT-M-001` 后**立即**校验，断言 exit 0、输出含 `OK:`、不出现 `gate checks skipped`。
   按裁决**不再尝试**非标准 `--out` 的版本；R3 记录的冲突已由 DECISION-003 修订「代价 2」关闭。
2. **`check_gate_file` 错误信息末尾加布局提示**：
   ```
   {where} must point at an existing file: {value!r} (gate paths are repository-relative; lay the Mission out as <repo>/missions/<id>/ or pass --root)
   ```
   保留 `must point at an existing file` 与 `existing file` 子串，既有断言未改红。

## 四项验收（仓库根）

| 命令 | 结果 |
|---|---|
| `python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | **Ran 104 tests … OK**（R3 103 + 1） |
| `python3 scripts/check_package.py`（带 npm 缓存/日志变量） | `OK: … example Mission, initializer, and packed files are valid`，**exit 0** |
| 14 个 `missions/*/mission.json` 逐个 CLI 校验 | **PASS=14/14** |
| `npm pack --dry-run --json` + packed−tracked | **57 files，packed ⊆ tracked，extra=[]** |

## issue #2 P0-3 三条命令实跑（R4 后，含新提示）

```
$ init_mission.py --out "$tmp/m" --mission-id GATE-TEST-001 …      exit=0
$ rm -rf "$tmp/m/flow"                                            exit=0
$ validate_mission.py "$tmp/m/mission.json"
ERROR: flow.dedup_check must point at an existing file: 'missions/GATE-TEST-001/flow/DEDUP-CHECK-001.md' (gate paths are repository-relative; lay the Mission out as <repo>/missions/<id>/ or pass --root)
exit=1
```

本轮未改 `init_mission.py`（路径语义按裁决保持不变）、未改 `bin/`、`install_codebuddy.py`、version、README/CHANGELOG/docs；未 commit/push。





## 收尾：合并与 CI（2026-12-03）

```text
Commit:  38482da  fix: 修 issue #2 的 6 个 P0 必修与 CI/打包漏洞
Push:    9ffb421..38482da  main -> main
CI run:  47058292059  validate  success（1 次 run，job: package）
          https://github.com/OOOm/agent-mission-team/actions/runs/47058292059
Issue:   https://github.com/OOOm/agent-mission-team/issues/2#issuecomment-7371071262
```

- CI 次数 = 1，与 `DELIVERY-PROFILE.md` 的「一次 push main = 1 次 run」一致；返工 4 轮全部在本地转绿后再推。
- CI 绿**证明不了** 14/14 Mission 回归：`missions/` 被 `.gitignore:6` 忽略，不进 checkout，`check_missions()` 在 CI 里 glob 为空静默跳过。该回归只有本地有（FLOW-REVIEW-001 已记）。
- 提交时曾误用 `git add -A` 把 `.DS_Store`、`docs/intro.html`、两张 JPG、`issue-draft-git-orchestration.md` 纳入；已 `reset --soft` 重做，最终提交只含 11 个 scope 内文件。这 5 个仍是未跟踪状态。
- `missions/` 未入库（issue #2 P1-9，A3 决策），本 Mission 的全部记录只在本地。
