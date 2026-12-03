# DEDUP-CHECK DEDUP-CHECK-001

```text
[ROLE=STEWARD][AGENT=FLOW-01][TYPE=DEDUP-CHECK]
Mission: ATO-2026-014
Requirement (one line): 修复 issue #2 的 6 个 P0 必修缺陷，并让 55 个单测进 CI、npm pack 不夹带未跟踪文件
Verdict: new
Checked at: 2026-12-03T14:41:50+08:00
```

Verdict 依据：6 个 P0 与 CI/打包补网均无既有 Mission、PR、分支或提交覆盖。既有资产是 55 个单测、`flow/` 契约与模板，属「可复用」而非「已实现」。最近的 `2618b30` 只做 schema 必填/未知字段对齐，不覆盖本批。

## Searched

| Source | Command / scope | Result |
|---|---|---|
| Past Missions | `cat missions/WORK-INDEX.md`；逐个读 `missions/ATO-2026-*/mission.json` 的 `status` | 索引 13 行 + 14 个 manifest；无任何 Mission 覆盖这 6 个 P0；014 是唯一 `draft`；001=`review`、007=`approved`（索引自注二者状态过期） |
| Past Missions | `ls -d missions/ATO-2026-*`；`find missions -type f`；`git ls-files missions` | 14 个 Mission / 134 个文件；`git ls-files missions` = 0（`.gitignore:6` 忽略 `missions/`） |
| Repository text（验证器） | `sed -n '477,484p;598,610p;620,624p;692,696p' skills/agent-mission-team/scripts/validate_mission.py` | 603-609（status/type/risk/autonomy）、622（provider）、694（approval.state）是裸 `not in`；598-600 只查 `len>=3`；477-483 只校验路径字符串，不查文件存在 |
| Repository text（复现探针） | 内存中 `import validate_mission`（不落盘） | `status=["draft"]` → `TypeError: cannot use 'list' as a set element`；legacy 形状下 `mission_id="../../evil"`、`schema_version=true`、`max_recursion_depth=0.0`、`allowed_paths=["/"]` 全部 ACCEPTED |
| Repository text（本 Mission 活例） | `python3 ... validate_mission.py missions/ATO-2026-014/mission.json`；`grep -n 'Verdict:' missions/ATO-2026-014/flow/DEDUP-CHECK-001.md` | 退出码 0、输出 `OK`；同一时刻本文件 `Verdict:` 仍是占位 → P0-3「init 开局即满足」在 014 自身上已成立 |
| Repository text（安装器/CLI） | `sed -n '92,102p' scripts/install_codebuddy.py`；`sed -n '198,204p;224,240p' bin/dsh-agent-mission-team.mjs` | 93-94 先 `rmtree(skill_dest)` 再 `copytree`；232 行以 `source: undefined` 进 `install()`，209-215 走 `update --latest`，从不 `add` |
| Repository text（CI/测试） | `cat -n .github/workflows/validate.yml`；`python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'` | workflow 28-31 只跑 `check_package.py` + `npm pack --dry-run`；本地 `Ran 55 tests … OK`；全仓无任何脚本调用 unittest |
| Repository text（打包） | `npm pack --dry-run --json`（工作区与 `git archive HEAD` 解包副本各一次） | 工作区 60 文件 / 569,586 B；干净树 57 文件 / 114,549 B；差集为 `docs/intro.html` + 2 张 JPG |
| Repository text（schema） | `grep -n '"pattern"' skills/agent-mission-team/references/mission.schema.json`；python 遍历计数 | 9 处 pattern / 8 处 maxItems / 2 处 uniqueItems / 8 处 maximum；`schema_errors()` 只实现 required/type/enum/const/minLength/minimum |
| Git history and decisions | `git log --oneline -20`；`git log -S 'check_enum' --all`；`git log -S 'is_relative_to' --all` | 两条 `-S` 均无输出：P0-1/2/5 从未实现，也无「修过又回退」 |
| Git history and decisions | `cat missions/ATO-2026-002/decisions/DECISION-001.md`、`007`、`010` | 002 R4 定「schema 的 pattern/maxItems 对极简校验器无效，validator 是权威」；010 定「机器闸门只校验结构（路径形态），不校验文件是否存在」→ 014 的 P0-3/P0-6 是对这两条既有取舍的定向推翻，必须在 DECISION-001 显式确认 |
| Templates and schema | `cat assets/templates/DEDUP_CHECK.md`、`WORK_INDEX.md` | DEDUP 模板结构；WORK-INDEX 状态词表 |
| Remote and PR | `gh pr list --state all`；`gh release list`；`git ls-remote --tags origin` | PR 列表为空（中途 GitHub API EOF，未复验）；`v0.6.0` tag = 9ffb421 = HEAD 且有 Release；`v0.5.1` 仅 tag |
| Issue 需求源 | `gh issue view 2`；`gh api repos/OOOm/agent-mission-team/issues/2/comments` | 正文 6 P0 + 7 P1；评论拆成 FIX-00…48 与 D1–D8 决策 |

## Reuse instead of re-derive

| Artifact | Location | Use |
|---|---|---|
| 验证器错误收集器 `check_string` / `is_int` / `check_skill_path` | `skills/agent-mission-team/scripts/validate_mission.py:76-134` | 新增统一 `check_enum()` 替换 7 处裸 `not in`；不重写验证器 |
| 55 个单测与 `_MissionTestCase.assert_error` 夹具 | `skills/agent-mission-team/scripts/test_validate_mission.py` | 直接扩核心字段正反例；不新建测试框架 |
| `schema_errors()` 与两条 contract test | `scripts/check_package.py:58-100`；`test_validate_mission.py:520`、`:616` | D2=A 下扩展关键字与 fail-closed，并加对等断言；不引 `jsonschema` |
| `check_packed_files()` 的 `npm pack --json` 解析 | `scripts/check_package.py:436-480` | 加「`packed − git ls-files` 非空即失败」；不写第二套打包检查 |
| 假 `dsh` 记录 argv 的 CLI 测试 | `scripts/check_package.py:551-600` | 复用为 P0-4 回归 |
| issue #2 评论的 FIX 表 | `gh issue view 2 --comments` | 当任务分解用；不重新规划 |
| 013 的 CI 触发事实 | `DELIVERY-PROFILE.md` 事实 1、`missions/ATO-2026-013/` | 加单测只改 job steps，不改 `on:`，不重开 013 已关闭的触发讨论 |

## Overlap risks

| Risk | Relation | Handling |
|---|---|---|
| R1：P0-3 把闸门从「只校验路径」改成「校验文件存在 + 非 draft 要有 verdict」，推翻 ATO-2026-010 DECISION-001 的明确取舍 | overlaps（定向推翻） | DECISION-001 记录 D3=B 及推翻理由；CHANGELOG 不在范围内，改为在 DOC-SYNC 记录已知漂移 |
| R2：P0-6 让 schema 变权威，推翻 ATO-2026-002 DECISION-001 R4 | overlaps（事实源权威翻转） | DECISION-001 记录 D2=A；扩 contract test 防回退；FIX-40「常量由 schema 生成」留后续 |
| R3：闸门语义变了，README / playbook / operating-model 仍按旧语义承诺，但 `docs/` 是 forbidden | overlaps（代码与文档不同步） | 本批只在 DOC-SYNC 与 DECISION 记录已知漂移；文档 sweep 留给后续 A0 Mission |
| R4：acceptance #3「`npm pack` 文件集 == `git archive HEAD`」不可能成立 | different meaning（度量写错） | 已改为「`packed ⊆ git ls-files` 且必需文件齐全」；见 `mission.json` |
| R5：issue 建议把 `docs/intro.html` 与 JPG 移出 `docs/`，但 `docs/` 是 forbidden | overlaps（范围冲突） | 只用 `package.json` 的 `files` 白名单达成，不移文件 |
| R6：`missions/WORK-INDEX.md` 被 `.gitignore` 忽略，去重证据只在本地 | different meaning（索引不可审计） | 014 非目标已明确不改 gitignore；FLOW-REVIEW 记录该限制 |
| R7：`work_index` 不能做存在性校验 | overlaps（会误伤） | `init` 从不创建它，一旦校验，010–014 在干净 clone 下必红；本批明确不做 |

## Result

```text
Recorded (STEWARD): FLOW-01 — 2026-12-03T14:41:50+08:00
Owner-Agent: accepted — 采纳 R4 的 manifest 修改（acceptance #3 改写为 packed ⊆ git ls-files，
             已写入 mission.json）；R1/R2 的定向推翻记录在 decisions/DECISION-001.md（D2=A、D3=B）；
             R7 明确不做。Verdict 仍为 new。
```

## WIP 读数（Owner-Agent 采纳）

数据源：`missions/WORK-INDEX.md` + 各 `mission.json` 实际 status。

| 档位 | 计数 | 限制 | 是否满 |
|---|---|---|---|
| Ready | 0 | ≤3 | 未满 |
| Delivery | 0 | ≤2 | 未满 |
| Review | 1（ATO-2026-001，索引自注未核实是否结项） | ≤2 | 未满 |

结论：WIP 未满，可以开工。三个限制在本仓库实践中是名义约束（历史上从未使用 `ready` / `in-progress`）。
