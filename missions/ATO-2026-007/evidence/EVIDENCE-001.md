# Evidence — EVIDENCE-001

```text
[TEAM=ATO-2026-007][TYPE=EVIDENCE]
Mission: ATO-2026-007（DOC-SYNC 合并前文档同步闸门）
Task: 按 IMPLEMENTATION-PACKET-001 §4 实现 19 个文件（17 改 + 2 新增）
MR / PR: 无远程 MR/PR；本地 worktree 分支 mission/ATO-2026-007/doc-sync（未推送）
Commit: 未提交（按任务约束不 git commit；HEAD 仍为 0be8ce4，改动为工作区未暂存状态）
Tests: python3 scripts/check_package.py → exit 0；npm pack --dry-run → 50 files（基线 48，+2）
Artifacts: 17 个既有文件修改 + 2 个新增文件；evidence/DOC-SYNC-001.md
Doc sync: missions/ATO-2026-007/evidence/DOC-SYNC-001.md（D1–D13；PM=DISC-01 已签（13 行含 2 unchanged）、DEV=DEV-01 已签（13 行含 2 unchanged）、REV=REV-01 APPROVE（抽样 D1/D5/D6））
Residual risk: 矩阵缺行无机器检查，只靠 Review 与 Owner-Agent；模板新增未被 check_package 强制；见「Not covered」
Scope deviation: 见「Results」中的偏差两条
```

## Commands

```bash
cd .worktrees/ATO-2026-007

# 1 包校验（基线 0be8ce4: OK / exit 0）
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py

# 2 打包与文件数
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json | python3 -c "import json,sys; print(len(json.load(sys.stdin)[0]['files']))"

# 3 playbook 新锚点成对
grep -c 'href="#docsync"' docs/playbook.html
grep -c 'id="docsync"' docs/playbook.html

# 4 DOC-SYNC token 覆盖（每个必改文件 ≥1）+ 新文件存在
grep -rc "DOC-SYNC" README.md README.en.md CONTRIBUTING.md CHANGELOG.md docs/faq.md \
  docs/playbook.html skills/agent-mission-team/SKILL.md \
  skills/agent-mission-team/references/{operating-model,git-workflow,agent-prompts,doc-sync}.md
ls skills/agent-mission-team/references/doc-sync.md skills/agent-mission-team/assets/templates/DOC_SYNC.md

# 5 中英一致
grep -n "硬约束有三条" README.md
grep -n "Three hard constraints" README.en.md
grep -c "DOC-SYNC" README.md README.en.md

# 6 agent 数仍为 4
ls agents/*.md | wc -l

# 7 forbidden 路径零改动
git status --porcelain locale package.json cordis.patch.yml paths.cjs .codebuddy-plugin .github \
  icon.svg scripts/check_package.py skills/agent-mission-team/scripts \
  skills/agent-mission-team/references/mission.schema.json

# 8 CHANGELOG 结构
awk '/## \[Unreleased\]/,/## \[0.4.0\]/' CHANGELOG.md | grep -c '^### Changed'
awk '/## \[Unreleased\]/,/## \[0.4.0\]/' CHANGELOG.md | grep -c '^### Added'

# 9 改动面
git status --porcelain
git diff --stat
```

## Results

| # | 命令 | 结果 |
|---|---|---|
| 1 | `check_package.py` | 末行 `OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid`，exit 0 |
| 2 | `npm pack --dry-run` | `total files: 50`（基线 0be8ce4 实测 48；+2 = `references/doc-sync.md` + `assets/templates/DOC_SYNC.md`） |
| 3 | 锚点 | `href="#docsync"` = 1，`id="docsync"` = 1 |
| 4 | token 覆盖 | README.md 2、README.en.md 2、CONTRIBUTING.md 2、CHANGELOG.md 1、docs/faq.md 1、docs/playbook.html 6、SKILL.md 2、operating-model.md 3、git-workflow.md 3、agent-prompts.md 2、doc-sync.md 7；两个新文件均存在 |
| 5 | 中英一致 | `README.md:69`「硬约束有三条」1 行；`README.en.md:71`「Three hard constraints」1 行；DOC-SYNC 各 2 处 |
| 6 | agent 数 | 4（mission-owner / mission-developer / mission-reviewer / mission-subagent），无第 5 个文件 |
| 7 | forbidden 路径 | 输出为空 |
| 8 | CHANGELOG | Unreleased 下 `### Changed` = 1、`### Added` = 1 |
| 9 | 改动面 | 17 `M` + 2 `??` = 19 个文件；`git diff --stat` 17 files, +85/−20 |

人工核对：

- `SKILL.md:47-50` 4 条 hire 边界仍连续，新边界在 `:51`，`## Language policy` 紧随其后；Workflow 为 10 项，新增第 8 步，原 8/9 顺延为 9/10。
- `operating-model.md:46-55` 生命周期仍 8 条，第 7 条含 DOC-SYNC；`:69-78` Specialist lane 与 `:57-67` Sub-Agent 节零改动（diff 仅 `:44`/`:54`/`:84`/`:89`/`:106`）。
- `git-workflow.md` Merge conditions 6 → 7 条，新条目在 post-merge 条之前；Types 行含 `DOC-SYNC`。
- 四处放行条件语义一致，且均覆盖 merge 与 direct push：`git-workflow.md:54`、`operating-model.md:44`（execute a merge or direct push）、`docs/playbook.html:250`、`README.md:69`（不合并或直接推送到 main）+ `README.en.md:71`（no merge or direct push into main）。
- `docs/playbook.html` TOC 01–15 与 `<h2>` 01–15 连续无重复；`<b>8</b><span>交付阶段</span>`（`:51`）未改；§10–§14 未动；无外部 CSS/JS/字体（`<link rel="stylesheet"` 与 `<script src=` 计数 0）。HTML 标签配对检查：无未闭合、无错配。
- `README.md` 的 `dsh-agent-mission-team-0.4.0.tgz`（`:98`/`:110`）与两条 npx 命令（install 3 处、update 1 处）原样保留；`README.en.md` 同。
- `CHANGELOG.md` 首次把两个 `### Changed` 合并为一个，4 条 bullet 原文与顺序保留（对外文档统一 → CONTRIBUTING/SECURITY → nightly 发布 → nightly 版本）；Added 补 DOC-SYNC 一行与 hiring 事实一行（`hiring_policy`/`hires`、`HIRE.md` 为行内代码）。
- `agents/*.md` 仅正文加段，frontmatter 未改；`mission-reviewer.md` 仍以 `Do not approve implementation you wrote.` 收尾。

偏差（2 条，均已在下方说明）：

1. 打包文件数的绝对值与预期不符：VERIFY-PLAN 期望 44 → 46，本环境基线即 48 → 50。已在主 checkout `0be8ce4` 实测同为 48（npm 11.19.0 / node v24.21.0），增量 +2 与规格一致；44/46 疑为不同 npm 版本计数口径，未改任何打包配置。
2. README 实际改 3 处（Packet §4.15 的两处 + §4.19(3) 要求的 FAQ 话题清单「文档同步闸门」词），因为该要求同时写在 VERIFY-PLAN-001「Required changes」第 2 条；未扩展其他 README 结构。

## 复核修订（REV 语义修正，2026-12-02）

按 lead 的 4 条复核意见修改（只动已改文件，不扩范围），改后重跑全部验收命令：

| # | 文件:行 | 修改 |
|---|---|---|
| R1 | `assets/templates/VERIFY_PLAN.md:12-13` | 实现前语义不成立：`DOC-SYNC recorded: yes \| no \| n/a` → `DOC-SYNC required: yes \| no (reason) \| n/a`；`Doc impact (matrix ref):` → `Doc impact matrix (recorded at merge):` |
| R2 | `references/doc-sync.md:15,17` | `before the merge button` → `before the merge or push`；`## Where it sits` 末尾补直接 push 路径句（`:17`：treat the push as the merge and the change set as the MR/PR） |
| R3 | `references/doc-sync.md:122`、`CHANGELOG.md:13`、本目录 `DOC-SYNC-001.md` D5/Not covered、本文件 | `ATO-2026-008` 前向引用改为「后续文档补齐 Mission（建议 ATO-2026-008，尚未立项）」，不写成已立项 |
| R4 | `SKILL.md:51`、`operating-model.md:44`、`README.md:69`、`README.en.md:71`、`docs/playbook.html:549` | merge 语义覆盖 direct push：`No merge or direct push into main`、`execute a merge or direct push`、`不合并或直接推送到 main`、`no merge or direct push into main`；playbook §15 导语补「直接 push 的平台把这次 change set 当作 MR/PR」 |

重跑结果：`check_package.py` 末行 `OK`、exit 0；`npm pack --dry-run` 仍 50 files；`href="#docsync"`=1 / `id="docsync"`=1；Unreleased 下 `### Changed`=1；`agents/*.md`=4；forbidden 路径为空；`git status` 仍 17 M + 2 ??（文件集合未变）。

## PM 反查轮次（REVISE 修正，2026-12-02）

DISC-01 反查给 REVISE（未签署），指出 2 阻塞 + 1 非阻塞 + 1 矩阵计数问题；已全部修正，PM 待重签：

| # | 阻塞性 | 问题 | 修正 | 位置 |
|---|---|---|---|---|
| R5 | 阻塞 | `references/doc-sync.md` 正文引用的字段名与模板不一致 | 改为与模板逐字一致：`DOC-SYNC required:` / `Doc impact matrix (recorded at merge):`（两处） | `references/doc-sync.md:121` |
| R6 | 阻塞 | `README.en.md` FAQ 话题清单未同步中文新增的「文档同步闸门」 | 英文补 `documentation sync gate`，置于 `version compatibility and upgrades` 之后，中英清单同序 | `README.en.md:150` |
| R7 | 非阻塞 | Tiers 与 playbook 分档表存在「A0 一行」与「触及 public promise 全量」的优先级冲突 | `doc-sync.md` `## Tiers` 补 `A public promise always uses the full matrix, even for a two-file change.`；`playbook.html` 分档表全量行补「只要触及对外承诺，一律走全量矩阵，即使只改两个文件」 | `references/doc-sync.md:103`、`docs/playbook.html:555` |
| R8 | 矩阵计数 | D8 写「10 节」实为 9 个 H2；DEV 签署行未写 unchanged 计数 | D8 改为「9 个 H2，124 行」并更新行号；DEV 签署行改为 `checked 13 rows, including 2 unchanged (D5, D6)` | `DOC-SYNC-001.md` D8、签署块 |

重跑结果：`check_package.py` 末行 `OK`、exit 0；`npm pack --dry-run` 仍 50 files；`href="#docsync"`=1 / `id="docsync"`=1；token 覆盖每文件 ≥1（README.md 2、README.en.md 2、CONTRIBUTING.md 2、CHANGELOG.md 1、docs/faq.md 1、docs/playbook.html 6、SKILL.md 2、operating-model.md 3、git-workflow.md 3、agent-prompts.md 2、doc-sync.md 7）；`agents/*.md`=4；forbidden 路径为空；`git status` 仍 17 M + 2 ??。

## REV 终审修正（APPROVE 后 5 条一致性修，2026-12-02）

REV-01 终审给 APPROVE，剩 5 条非阻断一致性修；改后重跑，未 commit：

| # | 文件:行 | 修改 |
|---|---|---|
| R9 | `references/git-workflow.md:54` | merge condition 补直接 push：`DOC-SYNC recorded (for direct pushes, the change set counts as the MR/PR), and every matrix row has a link or a falsifiable reason;` |
| R10 | `docs/playbook.html:250` | 硬门禁补直接 push：`…DOC-SYNC 文档矩阵，不合并或直接 push 到 main。` |
| R11 | `references/doc-sync.md:113` | `invents no rows` → `no changed or added row without a diff hunk`（避免把 unchanged 行误判为凭空行） |
| R12 | `assets/templates/DOC_SYNC.md:16` | 示例 D3 的 Triggering diff 由 `own change` 改为实际 `SKILL.md:36-50` |
| R13 | 本文件头 + `DOC-SYNC-001.md` | PM 由「待重签」改为「已签（DISC-01，13 行含 2 unchanged）」；REV 记为 APPROVE（抽样 D1/D5/D6）；DOC-SYNC-001 的 D7/D9 同步补 direct-push 括注与 D3 示例说明 |

重跑结果：`check_package.py` 末行 `OK`、exit 0；`npm pack --dry-run` 仍 50 files；`href="#docsync"`=1 / `id="docsync"`=1；Unreleased 下 `### Changed`=1；`agents/*.md`=4；forbidden 路径为空；`git status` 仍 17 M + 2 ??（`git diff --stat` 17 files +85/−20 未变）。

## Not covered

- 未 `git commit`、未 push、未创建远程 Issue/MR/PR（任务约束）。
- 未跑真实浏览器的视觉回归：`docs/playbook.html` 仅做 HTML 结构、锚点、编号与自包含静态检查，未在 Tabbit 中目视 §15 表格折行与打印样式。
- 未在 DSH / CodeBuddy 宿主里安装本包做端到端验证（`check_package.py` 只覆盖安装器与清单，不覆盖宿主渲染）。
- `missions/` 被 gitignore，故 DOC-SYNC 矩阵无法随分支提交；MR/PR 描述摘要尚未书写（无远程 MR）。
- 未改 `docs/quickstart.md`、`docs/index.html`、`locale/`（Owner 裁定 residual，见 DOC-SYNC-001 D6）。
- 未修 0be8ce4 的 hiring 对外文档缺口（known gap，留待后续文档补齐 Mission，建议 ATO-2026-008，尚未立项，见 DOC-SYNC-001 D5）。

## 14. 集成边界与远端状态（ORCH-01，2026-12-02）

- 分支提交：`3af715e`（19 files，+237/−21）；`git push -u origin mission/ATO-2026-007/doc-sync` 成功。
- 远端校验：`git ls-remote origin refs/heads/mission/ATO-2026-007/doc-sync` = `3af715e`。
- main 边界：本地 main 仍 `0be8ce4`，origin/main 仍 `ffd0e48`；未执行任何 main 推送或合并（DECISION-002）。
- 公开面说明：分支的父提交是 `0be8ce4`（ATO-2026-005 hiring），因此 hiring 代码在该公开分支可见，但不在 main；005 的用户文档缺口仍按 known gap 记录。
- 待办：005 文档补齐后 rebase 本分支 → 重跑 check_package → 复审 DOC-SYNC → 合并 main。

## 15. 最终集成（ORCH-01，2026-12-02，DECISION-003）

- 人类 Owner 指示「都推送」后：本地 main `ffd0e48` →（含 `0be8ce4`）→ `3af715e`，`git push origin main` 成功（首次 SSL_ERROR_SYSCALL，重试 1 次成功）。
- 远端：`refs/heads/main` = `3af715e`；`mission/ATO-2026-007/doc-sync` 分支保留在远端。
- CI：`validate` run 46831567219 success（14s）；分支推送的 run 46831402957 也 success。
- Pages：`pages build and deployment` success；线上 `https://ooom.github.io/agent-mission-team/playbook.html` 已含 `id="docsync"`、TOC「15 DOC-SYNC 文档同步」与 §15 标题。
- 已知遗留：ATO-2026-005 的 hiring 用户文档缺口（README/playbook/FAQ），按 DOC-SYNC-001 D5 与 CHANGELOG 记录，转 ATO-2026-008 跟进。
