# IMPLEMENTATION-PACKET-001 — DOC-SYNC 合并前文档同步闸门

- Mission: ATO-2026-007｜Lane: Review（REV-01）｜基线: `main@0be8ce4`｜语言: zh-CN
- 输入: `DOC-SYNC-BRIEF.md`（DISC-01，180 行）、`reviews/PROTOCOL-AUDIT-001.md`（165 行）、Owner 裁定 8 条
- 本包性质: 只写规格，不含实现代码；开发者照抄「目标文字」即可落地。
- 已并入的 Owner 裁定: ①PM=Discovery、不新增 agent/manifest 字段 ②DOC-SYNC 是 Integrate 子步骤、8 阶段不变 ③分档（A0/Fast 一行；Shaped/Governed 全量；≤2 文件可退化 2–3 行）④Specialist 不进签署链、`assets/roles/*.md` 是角色 brief 非 agent ⑤`doc-sync` label 非硬依赖 ⑥hiring 文档缺口记 known gap 不修（CHANGELOG 补一行事实）⑦合并 CHANGELOG 重复 `### Changed` ⑧不碰 quickstart/index/locale，记 residual

## 1. 目标与非目标

### 1.1 目标

1. 在 Integrate 内、merge 前建立「发现 → 记录 → 反查 → 放行」四段闭环，且只靠协议文本 + 模板 + 既有 CI。
2. 让「文档漏改」成为可判定的 blocking 项：矩阵每行要么有更新链接，要么有可证伪的不改理由。
3. 与 0be8ce4 hiring 协议共存：不切断 `SKILL.md:47-50` 与 `operating-model.md:69-78` 的既有段落。
4. 本 Mission 自身跑一次 dogfood（`evidence/DOC-SYNC-001.md`）。

### 1.2 非目标

1. 不新增运行时、脚本、CI 步骤、`check_package.py` 检查项。
2. 不改 `mission.schema.json`、`validate_mission.py`、`skills/agent-mission-team/scripts/`、`agents/` 目录文件数。
3. 不改版本号、tarball 名、`locale/*.json`、`package.json`、`cordis.patch.yml`、`paths.cjs`、`.codebuddy-plugin/`、`.github/`。
4. 不在本 Mission 修 0be8ce4 的 hiring 对外文档缺口（另立 ATO-2026-008）。
5. 不引入固定时长、覆盖率或效率指标。
6. 不新增第 9 个生命周期阶段。

## 2. 术语裁定

| 候选 | 裁定 | 理由 |
|---|---|---|
| `DOC-SYNC` | 事件类型 + 闸门名，全大写连字符 | `git-workflow.md:33` 要求「same hyphenated spellings」，与 `VERIFY-PLAN`/`OWNER-APPROVAL` 同风格 |
| `DOC-IMPACT` | 仅作矩阵标题（`Doc impact matrix`），不注册为第二个事件类型 | 两个 token 会稀释 `grep` 检索；一个事件 + 一个工件名足够 |
| `doc-sync` label | 只写「若平台用 label，可用 `doc-sync`」，不作硬依赖 | `git-workflow.md:9` 只有 scoped labels 与事件类型，无小写 label 词表；平台侧现状未验证 |
| 产品经理 | 一律写「产品经理（Discovery 工作线）」，不落成新 agent/新字段 | `check_package.py:376-384` 的 4 个 agent 名是关闭集合；`mission.json:66` 已把「不新增角色字段」列为 non_goal |
| Specialist / hire | 不进签署链；hire 交付物含对外可见改动时由接收人（Parent Developer）并入矩阵 | 裁定 4；`assets/roles/*.md` 是角色 brief，不是 CodeBuddy agent |
| 模板字段语言 | `DOC_SYNC.md` 字段名用英文、行内容用 Mission 语言 | 与 `EVIDENCE.md`/`VERIFY_PLAN.md`/`TEAM_CHARTER.md` 一致；`doc-sync.md` 全篇英文，与 `references/` 其余 5 篇一致 |
| 文件命名 | `references/doc-sync.md`（连字符）、`assets/templates/DOC_SYNC.md`（下划线） | 沿用现有两套惯例 |

## 3. 变更总览

| # | 文件 | 动作 | 必改 | 约束 |
|---|---|---|---|---|
| 1 | `skills/agent-mission-team/SKILL.md` | 改 2 处 | 是 | hiring 4 条连续不切断 |
| 2 | `references/operating-model.md` | 改 4 处 | 是 | 生命周期仍 8 步 |
| 3 | `references/git-workflow.md` | 改 3 处 | 是 | merge conditions 由 6 条变 7 条 |
| 4 | `references/agent-prompts.md` | 改 2 处 | 是 | 角色仍是 4 个 prompt |
| 5 | `references/doc-sync.md` | **新增** | 是 | 与其余 reference 同英文风格 |
| 6 | `assets/templates/DOC_SYNC.md` | **新增** | 是 | 列不删 |
| 7 | `assets/templates/VERIFY_PLAN.md` | 改 1 处 | 是 | 保留 `TYPE=VERIFY-PLAN` 头 |
| 8 | `assets/templates/EVIDENCE.md` | 改 1 处 | 是 | 保留块字段顺序 |
| 9 | `assets/templates/TEAM_CHARTER.md` | 改 1 处 | 是 | 加在 Quality 节内 |
| 10–13 | `agents/mission-{owner,developer,reviewer,subagent}.md` | 各改 1 处（只加正文） | 是 | frontmatter 不动；不得新增第 5 个 `.md` |
| 14 | `docs/playbook.html` | 改 5 处 + 新增 §15 | 是 | TOC 与 section id 成对 |
| 15 | `README.md` | 改 2 处 | 是 | 不碰 tarball 名与两条 npx 命令 |
| 16 | `README.en.md` | 改 2 处 | 是 | 与中文同事实 |
| 17 | `CONTRIBUTING.md` | 改 2 处 | 是 | 不重写既有 10 条规则 |
| 18 | `CHANGELOG.md` | 改 3 处 | 是 | 只留一个 `### Changed` |
| 19 | `docs/faq.md` | 新增 1 问 | 是 | 追加为 Q11，不改既有编号 |

## 4. 逐文件规格

### 4.1 `skills/agent-mission-team/SKILL.md`

1. **插入位置 A**：`SKILL.md:50`（hiring 第 4 条 `A hire ends with status: delivered…`）之后、`SKILL.md:52` 的 `## Language policy` 之前，追加一条边界。
2. **目标文字 A**：
   > - No merge into `main` before a recorded DOC-SYNC matrix: the product manager (Discovery lane) and the Parent Developer judge every reader-facing doc against the same diff, and Review counter-checks it; a missing record blocks the merge.
3. **插入位置 B**：`SKILL.md:69-74` 的 Workflow 列表，在 `7. Review the integrated patch and evidence.` 与 `8. Merge only…` 之间插入新第 8 步，原 8/9 顺延为 9/10。
4. **目标文字 B**：
   > `8. Run DOC-SYNC inside Integrate before the merge: the Parent Developer publishes the diff list, Discovery fills the document impact matrix, Review counter-checks it, and the Owner-Agent records it before merging.`
5. **不能破坏**：`SKILL.md:47-50` 的 4 条 hire 边界必须仍然连续；`:38` 的 DECISION/VERIFY-PLAN 句不动；Workflow 变 10 项但生命周期仍是 8 阶段（全仓无「9 步」引用，已核）；`check_frontmatter:107-121` 要求无 `TODO` 字样。

### 4.2 `references/operating-model.md`

1. **位置 A**：`:44`（`Owner-Agent may execute a merge only after…`）。**目标**：句末加 `, and a recorded DOC-SYNC matrix approved by Review`。
2. **位置 B**：`:54`（`7. **Integrate** – merge and verify the target branch.`）。**目标**：改为 `7. **Integrate** – record DOC-SYNC, merge, and verify the target branch.`
3. **位置 C**：`:84`（Agile routing 的 Fast 行）。**目标**：所需工件由 `MR/PR + CI` 改为 `MR/PR + CI + one-line DOC-SYNC`，并在表下补一句：`A0 and Fast Lane still record one row; Shaped and Governed use the full matrix.`
4. **位置 D**：`:91-103` Metrics。**目标**：追加 `- doc-impact rows missed at merge review (target 0)`。级别：可选但建议一条。
5. **不能破坏**：`:46-55` 生命周期仍是 8 条；`:5-11` 的 Contents 无需改（不新增小节）；`:69-78` Specialist lane 一字不动。

### 4.3 `references/git-workflow.md`

1. **位置 A**：`:33` Types 行。**目标**：在 `DONE` 前插入 `DOC-SYNC`，保持同一行的反引号与连字符风格。
2. **位置 B**：`:35-44` Required links。**目标**：追加 `- DOC-SYNC record (matrix or MR/PR summary)`。
3. **位置 C**：`:46-53` Merge conditions。**目标**：追加第 7 条 `- DOC-SYNC recorded, and every matrix row has a link or a falsifiable reason;`。
4. **不能破坏**：`:27-33` 评论头格式不变；`:53` post-merge 一条保持在末尾（新条目插在它之前）；`git-workflow.md` 全篇英文。

### 4.4 `references/agent-prompts.md`

1. **位置 A**：`:29-37` Parent Developer prompt。**目标**：在 `Integrate all results…` 后加一句 `Derive the DOC-SYNC rows from `git diff --name-status main...HEAD`, update the affected docs in the same MR/PR, and never mark a doc "not affected" without a diff reference.`
2. **位置 B**：`:19-27` Review prompt。**目标**：加一句 `At merge review, re-derive the DOC-SYNC matrix from the diff instead of reading it; one missing row or one unfalsifiable reason is a REVISE.`
3. **可选**：`:47-67` preflight 清单加 `Doc sync owner:` 一行（不改结构）。
4. **不能破坏**：`:39-45` Sub-Agent prompt 的「不联系用户/Owner」条款不动；4 个 prompt 顺序不变。

### 4.5 新增 `references/doc-sync.md`（章节级大纲）

英文，约 90–120 行，章节固定为：

1. `# DOC-SYNC` + 一句定义（Integrate 内、merge 前、按 MR/PR、两人签署）。
2. `## Where it sits` — 用一个 text 块画 `5 Deliver → 6 Verify → 7 Integrate{DOC-SYNC → merge → post-merge} → 8 Close`；写明「不是第 9 阶段」。
3. `## Who does what` — 4 行表：PM（Discovery）/ Parent Developer / Review / Owner-Agent，含「不能做」列（照抄简报 §3）。
4. `## When it runs` — 必跑 9 项（简报 §4）+ 一行清单 6 项 + `when in doubt, treat as must-run`。
5. `## Where to look` — 7 类读者面分类表（简报 §5），并注明「扫描用 `git ls-files` + `git grep`，表是起点不是全部」。
6. `## Acceptable "no change" reasons` — 4 条有效理由（行为等价/文档不承诺该层/已有权威描述仍成立/登记延期）+ 8 条偷懒清单（Review 直接 REVISE）。
7. `## The matrix` — 8 列定义 + 列不删 + 落盘路径 `missions/<id>/evidence/DOC-SYNC-00x.md` + MR/PR 只放 5–10 行摘要与链接（点名 `missions/` 被 gitignore）。
8. `## Tiers` — 全量 / 一行 / 退化 2–3 行三档，含触发条件（A0·Fast；≤2 文件且无对外行为）。
9. `## Counter-check` — Review 的 5 条反查规则（见本包 §5）。
10. `## Boundaries and known gaps` — 不新增字段/脚本/CI；0be8ce4 的 hiring 文档缺口记为 known gap 并指向 ATO-2026-008；residual：`docs/quickstart.md`、`docs/index.html`、`locale/`。

### 4.6 新增 `assets/templates/DOC_SYNC.md`（矩阵列 + 签署 + 示例）

字段名英文、行内容用 Mission 语言，结构：

```text
# DOC-SYNC {{DOC_SYNC_ID}}

[TEAM=][TYPE=DOC-SYNC]
Mission:
MR / PR:
Base -> Head:
Tier: full | one-line | reduced
Files changed:

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
| D1 | User entry | README.md#5-分钟上手 | SKILL.md:64-74 | changed | README.md:13 | PM+DEV | REV |
| D2 | Usage doc | docs/faq.md Q5 | none | unchanged | behavior equivalent, diff: x.py:12-20 | PM | REV |
| D3 | Protocol | skills/agent-mission-team/SKILL.md:36-50 | own change | added | commit <sha> | DEV | REV |

Signed (PM / Discovery): checked N rows, including X unchanged — <date>
Signed (DEV / Parent Developer): checked N rows — <date>
Reviewed (REV): APPROVE | REVISE — sampled D1, D2
Owner-Agent: recorded — <id/link>

## Not covered
```

约束：8 列不删；`Action` 仅 `changed`/`unchanged`/`added`/`removed`；每行必须有链接或可核对理由；两行示例保留（一行改、一行不改），供复制时对照。

### 4.7 `assets/templates/VERIFY_PLAN.md`

1. **位置**：`:11`（`Acceptance tests:`）之后、`:12`（`May implementation start:`）之前。
2. **目标文字**：
   > `DOC-SYNC recorded: yes | no | n/a`
   > `Doc impact (matrix ref):`
3. **不能破坏**：`:4` 的 `[ROLE=REVIEWER][AGENT=][TYPE=VERIFY-PLAN]` 原样；`Result:`/`May implementation start:` 仍在（脚本/文档引用这两个字段名）。

### 4.8 `assets/templates/EVIDENCE.md`

1. **位置**：`:10`（`Artifacts:`）后、`:11`（`Residual risk:`）前。**目标**：加一行 `Doc sync:`。
2. **不能破坏**：`:15-19` 的 `## Commands`/`## Results`/`## Not covered` 三节保留。

### 4.9 `assets/templates/TEAM_CHARTER.md`

1. **位置**：`:32-37` 的 `## Quality`。**目标**：加 `- Doc sync owner:` 与 `- Doc impact matrix:`。
2. **不能破坏**：`:39-45` Developer Sub-Agents 节不动。

### 4.10–4.13 `agents/mission-{owner,developer,reviewer,subagent}.md`

| 文件 | 插入位置 | 目标文字（追加为新段落） | 不能破坏 |
|---|---|---|---|
| `mission-owner.md` | `:19` 正文末 | `Before any merge into the target branch, require a recorded DOC-SYNC matrix produced by Discovery and the Parent Developer and counter-checked by Review. Route a missing row back to those lanes; do not fill or sign it yourself.` | `:1-8` frontmatter 与 `disallowedTools: Write, Edit` 不动 |
| `mission-developer.md` | `:13` 正文末 | `For every MR/PR, derive DOC-SYNC rows from the actual diff, update affected docs in the same change, and never mark a doc "not affected" without a diff reference. You are the single writer for those docs.` | `:11` 的「one accountable change request」表述不改 |
| `mission-reviewer.md` | `:14` 正文末 | `At merge review, re-derive the DOC-SYNC matrix from the diff: sample at least one unchanged and one changed row, require each to point at a path:line, and run the package checks. A missing row or an unfalsifiable reason is a REVISE.` | 末句 `Do not approve implementation you wrote.` 保留在最后 |
| `mission-subagent.md` | `:14` 正文末 | `If your task changes anything a reader can see, report it to your Parent Developer as a doc-impact note. Do not edit user-facing docs, and do not open DOC-SYNC rows yourself.` | `:5` `isolation: worktree` 不动；不得新增 5 号文件 |

约束：`check_codebuddy`（`check_package.py:376-397`）要求 frontmatter 的 `name` 与文件名一致、body ≥40 字符、无 `hooks`/`mcpServers`/`permissionMode`；`check_files:134-137` 固定 4 个文件名。

### 4.14 `docs/playbook.html`

1. **TOC**：`:68` 之后加 `<a href="#docsync">15 DOC-SYNC 文档同步</a>`（`check_playbook:211-223` 要求锚点有 id）。
2. **事件词表**：`:244-248` 的三行列表加一行 `DOC-SYNC`，与 `git-workflow.md:33` 镜像。
3. **INTEGRATE 卡**：`:162` 的 `<small>在目标主分支做组合回归</small>` 改为 `在目标主分支做组合回归；合并前先跑 DOC-SYNC`。
4. **硬门禁**：`:249` 的 callout 追加`没有已记录并经 Review 反查的 DOC-SYNC 文档矩阵，不合并到 main。`
5. **§09 Fast 行**：`:310` 的 `MR / PR + CI` 改为 `MR / PR + CI + 一行 DOC-SYNC`。
6. **新增 §15**：在 `:543` 的 `</section>`（§14 末尾）之后、`:545` `<footer>` 之前插入：
   ```html
   <section id="docsync">
     <h2>15　DOC-SYNC：合并前的文档同步</h2>
     <p>代码合并了，README、FAQ、模板和 Agent prompt 可能还停在上一版。</p>
     <p>它在 Integrate 内、合并之前按 MR/PR 跑，不新增阶段：产品经理（Discovery）从 diff 列出受影响的读者面，开发者给出 diff 行，Review 反查漏项，Owner-Agent 记录后才放行。</p>
     <p>产出一张矩阵（8 列）：每行要么有更新链接，要么有不改的理由；没有记录不合并。</p>
     <div class="table-wrap"><table>… 必跑/一行 分档表、矩阵列说明、检查命令 …</table></div>
     <div class="callout"><strong>分档：</strong>A0/Fast Lane 记一行；≤2 文件且无对外行为可退化为 2–3 行；Shaped/Governed 走全量矩阵。</div>
   </section>
   ```
7. **不能破坏**：`<b>8</b><span>交付阶段</span>`（`:51`）保持 8；§10–§14 编号与内容不动；`docs/playbook.html` 自包含，不引外部 CSS/JS/字体（`CONTRIBUTING.md:45`）。

### 4.15 `README.md`

1. **位置 A**：`:69`「硬约束有两条」→「硬约束有三条」，并在句末（`不关闭 Mission。` 之后）加 `没有已记录并通过反查的 DOC-SYNC 文档矩阵，不合并到 main。`
2. **位置 B**：`:69` 之后、`:71`（`完整规范见…`）之前，加一段（简报 §10 原文）：
   > 合并前还有一道 DOC-SYNC：产品经理（Discovery）与开发者对照同一份 diff，逐份确认 README、FAQ、模板和 Agent 角色是否需要改；每行要么给出更新链接，要么给出不改的理由。没有这份记录，Owner-Agent 不放行合并。
3. **不能破坏**：`:96`/`:108` 的 `dsh-agent-mission-team-0.4.0.tgz`（`check_version_docs:171-182`）；`:14`/`:30`/`:41`/`:88` 的 `npx -y github:OOOm/agent-mission-team install|update`（`check_cli:502-513`）；`:123` 的「4 个 mission-*」。

### 4.16 `README.en.md`

1. **位置 A**：`:71`「Two hard constraints」→「Three hard constraints」，句末加 `and no merge into main before a recorded DOC-SYNC matrix has been counter-checked by Review.`
2. **位置 B**：`:71` 之后、`:73`（`The full specification…`）之前，加简报 §10 英文原段。
3. **不能破坏**：`:3` 的「Chinese README is normative」声明；`:98`/`:110` tarball 名；`:32`/`:43` 的 npx 命令；`:125` 的「four mission-*」。

### 4.17 `CONTRIBUTING.md`

1. **位置 A**：`:8`（规则 2「Update the Skill, templates, and platform adapters together when behavior changes.」）。**目标**：扩为 `…together when behavior changes, and record a DOC-SYNC row for every reader-facing doc the change touches (see `references/doc-sync.md`).`
2. **位置 B**：`:48` 之后（文档纪律第 6 条之后）加第 7 条：
   > `7. 合并前跑 DOC-SYNC：矩阵落在 `missions/<id>/evidence/DOC-SYNC-00x.md`，MR/PR 描述放 5–10 行摘要；矩阵缺行或理由不可证伪，Review 直接 REVISE。`
3. **不能破坏**：`:11-12` 的 DSH/CodeBuddy「一起改」清单；`:44` 的 tarball + 两条 npx 纪律原文；既有编号 1–6 不改。

### 4.18 `CHANGELOG.md`

1. **合并重复标题**：删除 `:18` 的第二个 `### Changed`，把 `:19-21` 两条并入 `:13-16` 的第一个 `### Changed`（顺序：对外文档统一 → CONTRIBUTING/SECURITY → nightly 发布 → nightly 版本）。
2. **Added 补 DOC-SYNC**（`:11` 之后）：`- 新增 DOC-SYNC 合并前文档同步闸门：Integrate 内按 MR/PR 记录文档影响矩阵，产品经理与开发者签署、Review 反查，未记录不放行合并。`
3. **Added 补 hiring 一行（事实级）**：追加 `- 协议支持临时专家（hiring_policy/hires）并新增 HIRE.md 与 UI/架构/DBA 三个角色 brief（0be8ce4）；用户侧文档补记见 ATO-2026-008。`，落地时把 hiring_policy、hires、HIRE.md 三处写成行内代码（反引号）。
4. **不能破坏**：`:23` 的 `## [0.4.0] - 2026-12-02` 与 `:30-32` 的 0.3.0 注记不动；Unreleased 下 Add/Changed 各只出现一次；不写版本号变更。

### 4.19 `docs/faq.md`

1. **位置**：`:46` 之后追加 Q11（不改既有 Q1–Q10 编号，无外部锚点引用编号，已核）。
2. **目标文字**：
   > `## 11. 文档没跟着改会怎样？`
   > `合并前有一道 DOC-SYNC：产品经理（Discovery）与开发者对照同一份 diff 逐份判定，Review 反查。矩阵每行要么有更新链接，要么有不改的理由；缺行或理由不可证伪就不合并。它不替代 CI，也不替代人工评审。`
3. **不能破坏**：`:9`/`:17`/`:21`/`:33` 的事实性表述不动；README:146 的 FAQ 话题清单末尾追加「文档同步闸门」一词。

## 5. 反查规则（Review 怎么判）

1. 逐行：矩阵每行必须有链接或可证伪理由；空行、`无影响`、`下次统一改` → REVISE（简报 §6）。
2. 抽样：至少抽 1 行「不改」+ 1 行「改/新增」，要求当场指到 `path:line` 或 commit；指不到 → REVISE。
3. 随机抽 2 行按 `git diff --name-status main...HEAD` 反向核：diff 里有的文件，矩阵必须有行；反之矩阵不得凭空多行。
4. 禁区零改动：`git status --porcelain locale package.json scripts/check_package.py skills/agent-mission-team/scripts skills/agent-mission-team/references/mission.schema.json .codebuddy-plugin .github` 必须为空。
5. 放行条件四处语义一致：`git-workflow.md:46-53`、`operating-model.md:44`、`playbook.html:249`、`README.md:69` + `README.en.md:71`。
6. 结构完整：`python3 scripts/check_package.py` 末行 `OK`、锚点无死链、`agents/*.md` 仍为 4 个。

## 6. 风险与停止条件

| 风险 | 停止/缓解 |
|---|---|
| 矩阵变填表仪式 | Review 只抽 diff 行不数行数；连续空矩阵时回看触发条件是否过窄，而不是宣布流程有效 |
| 插入位置切断 hiring 段落 | 固定插在 `SKILL.md:50` 之后；`operating-model.md:69-78` 不改一字 |
| 新增第 5 个 agent 文件 | 停止条件：任何 `agents/` 新增文件 → 直接 REJECT（`check_package.py:376-384`） |
| 想给 manifest 加 `doc_sync` 字段 | 停止条件：schema `additionalProperties:false` + `validate_mission.py:85-90` 会拒绝；只能在协议层 |
| 阶段计数漂移 | 停止条件：README:60 / README.en:62 / playbook:51 的「8」任一被改 → REVISE |
| 文档膨胀 | 先改现有锚点；新增页面必须在 MR 写体积影响（`docs/` 全量入包） |
| 合并前才发现要改 FAQ | Dev 第一笔 commit 就贴 diff 清单；跨 3 类以上在 Shape 阶段拉 PM |

## 7. Dogfood：本 Mission 自己的一次记录

- 落盘：`missions/ATO-2026-007/evidence/DOC-SYNC-001.md`（`missions/` 被 gitignore，故 MR/PR 描述另放 5–10 行摘要）。
- 必须至少含这些行：D1 `SKILL.md`（改边界+Workflow）、D2 `README.md`/`README.en.md`（两条→三条）、D3 `playbook.html`（TOC+§15+`:249`+`:162`）、D4 `CHANGELOG.md`（含合并重复 Changed）、D5 known gap（0be8ce4 hiring 文档缺口，owner=ATO-2026-008）、D6 residual（`docs/quickstart.md`、`docs/index.html`、`locale/` 不改，理由=不在 allowed_paths）。
- 签署：PM=DISC-01、DEV=DEV-01、REV=REV-01；REV 抽样至少含 D5 或 D6 一行「不改」。

## 8. 与 VERIFY-PLAN 的对应

本包第 3 节的 19 个文件、第 5 节的 6 条反查规则、第 4 节各文件的「不能破坏」约束，逐条对应 `reviews/VERIFY-PLAN-001.md` 的验收命令与人工项；`Result` 与 `May implementation start` 以该文件为准。
