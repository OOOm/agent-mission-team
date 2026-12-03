# Decision DECISION-001

```text
[ROLE=OWNER-AGENT][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-014
Issue: OOOm/agent-mission-team#2（P0 部分）
Decision: ACCEPT
Decision-ID: ATO-2026-014-DECISION-001
Proposed approach: 按 Implementation Packet 的 §E.2 顺序修 8 项（P0-1..6 + P1-7/8）
Why: 见下「决策明细」
Alternatives: 见下「被拒方案」
Tradeoffs / risks: 见下「风险与已知漂移」
Affected paths: 见 mission.json 的 scope.allowed_paths
Tests: 见 reviews/VERIFY-PLAN-001.md
Target release: 不发布（0.6.0 保持不动；发版属 A3，留给后续 Release Mission）
Owner actions: 合并/push 前需人类 Owner 明确批准
```

## 决策明细

| ID | 决策 | 取值 | 理由 |
|---|---|---|---|
| D2 | schema 怎么变真 | **A：stdlib 全关键字实现 + 未实现关键字硬失败**（不引 `jsonschema`） | `check_package.py` 头行写的是 *Dependency-free package checks*，且它随 npm 包发布、`npm test` 直接执行。加 pip 依赖会让干净机器上的 `npm test` 直接失败，而 `CONTRIBUTING.md` 目前教的就是裸跑 `python3 scripts/check_package.py`。schema 只用了 20 个关键字，stdlib 可覆盖；fail-closed 让未来引入 `$ref`/`oneOf` 时响亮失败而不是静默忽略。**定向推翻 ATO-2026-002-DECISION-001 R4（「schema 关键字对极简校验器无效、validator 是权威」）**。 |
| D3 | 闸门要不要看文件 | **B：文件必须存在 + 非 draft 必须有已填的 `Verdict`/`Checked at`** | 只查存在（档位 A）不解决 issue 的核心指控「init 开局即满足」——空模板文件是存在的。档位 B 只读模板里已有的三行文本，不加字段、不升 `schema_version`、不解析 YAML。010–013 的 DEDUP-CHECK 已是 `Verdict: new\|extend` + `Checked at:`，迁移成本为零。**定向推翻 ATO-2026-010-DECISION-001 的「机器闸门只校验结构」**。 |
| D5 | `work_index` 是否也查存在 | **不查** | `init` 从不创建 `WORK-INDEX.md`，且 `missions/` 被 gitignore；一旦校验，010–014 在干净 clone 下必红。 |
| D9 | `hires[].write` 是否与 `scope.allowed_paths` 求交 | **不做** | 有现成反例：`ATO-2026-006` 的 `scope.allowed_paths` 是 `.bench/dryrun/`（纯前缀），hire 的 `write` 是 `.bench/dryrun/index.html`；用现有 `covered_by_allowlist` 语义求交会误杀 006。留后续 Mission。 |
| D10 | `package.json.version` 是否升 | **不升** | `check_version_docs()` 要求 `README.md` 出现新 tarball 名，而 `README.md` 不在 allowed_paths。发版属 A3。 |
| D11 | 打包怎么修 | **收窄 `package.json` 的 `files` 白名单**，不用 `.npmignore` | 已实测：`files` 命中 `docs/` 时根 `.npmignore` 被忽略，加排除项后 `npm pack` 仍是 60 文件。issue #2 与 FIX-20 建议的 `.npmignore` 路线是错的。 |
| D12 | 验收 #3 的度量 | **改为「`packed ⊆ git ls-files` 且必需文件齐全」** | `files` 是有意白名单，`tracked − packed` 恒为 16（`.github/`、`research/`、`CONTRIBUTING.md` 等不发布），实测 packed 57 / tracked 73，「== `git archive HEAD`」永远不可能成立。 |

## 被拒方案

- **只改文档**：把 README 的「硬约束」「不进入实现」降级成自律清单。这是把 bug 转成定位变更，会让产品核心主张消失，且 `README.md` 不在本批范围。若真要选，应单开 Mission 改定位。
- **P0-1 用 `try/except` 吞异常**：把「崩溃」变成「无错误但 exit 1」，更误导，且拿不到错误清单——正是 issue 指控的核心。
- **P0-4 删掉 `--force` 改文案**：诚实但用户要两步操作，且 `check_cli` 已有假 `dsh` 夹具，修 `add` 只多 4 行。
- **P0-5 只加文档警告**：删除源码不可逆，默认目标就是 `cwd/.codebuddy`，用户 `.` 一下即中招。必须代码拒绝。
- **P0-6 引入 `jsonschema`**：破坏零依赖卖点，本地 `npm test` 离线不可跑，且双源漂移仍存在。
- **把 8 项塞成一个原子提交**：无法逐条回滚、无法逐行 Review。按 Packet §E.2 分 8 步，每步带测试。

## 风险与已知漂移

1. **收紧型行为变更**：`mission_id` 含 `/`、空格、盘符或 >64 字符的旧 manifest 将被拒绝；非 draft 但 DEDUP 为空的旧 Mission 将被拒绝。已实测仓库内 14/14 Mission 在新实现下仍通过。
2. **文档会失真，本批不改**：`references/mission-reference.md:129` 与 `:273` 明写「validator 不检查文件存在 / 不读内容」；`CHANGELOG.md` 的 Known 段同理。两者都不在 `scope.allowed_paths`。→ **在 DOC-SYNC 阶段提请 Owner 决定：要么加这两处 2 行事实修正，要么记录为已知漂移交给后续 A0 文档 Mission。**
3. **`ATO-2026-014` 自身**：本 Mission 的 DEDUP-CHECK 已由 FLOW-01 填写归档，否则 014 自己无法离开 draft——这正是 P0-3 的活样本。
4. **回归基线**：候选实现 71 tests 全绿、`check_package.py` 全绿、14/14 Mission PASS、`packed ⊆ tracked`。Delivery 必须复现这四条，缺一不算交付。

## Owner-Agent 签署

```text
Recorded (OWNER-AGENT): ORCH-01 — 2026-12-03T14:55+08:00
Human approval: 团队与 locale 已由人类 Owner 于 preflight 批准；scope 改为 issue #2 由人类 Owner 指定
May implementation start: yes
```
