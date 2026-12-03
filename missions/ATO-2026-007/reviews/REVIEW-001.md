# REVIEW-001 — DOC-SYNC 反查与最终复核

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-007（DOC-SYNC 合并前文档同步闸门）
Base -> Head: main@0be8ce4 -> mission/ATO-2026-007/doc-sync（工作区未提交，HEAD 仍 0be8ce4）
Change set: 19 文件 = 17 M + 2 ??（git status --porcelain）
Matrix: missions/ATO-2026-007/evidence/DOC-SYNC-001.md（D1–D13，2 unchanged：D5、D6）
Result: APPROVE
Required changes: 0 blocking；5 条非阻断（R1–R5，含具体行号）
Residual risk: 见「Residual risk」节
May push branch: yes —— 限 `mission/ATO-2026-007/doc-sync`；推送前须先 commit（当前未提交）
main 合并: 延后，按 DECISION-002（不推 main，main 保持 0be8ce4）
Date: 2026-12-02（Asia/Shanghai）
```

## 1. Counter-check 6 条（`references/doc-sync.md:107-116`）

| # | 规则 | 结果 | 证据 |
|---|---|---|---|
| 1 | 每行有链接或可证伪理由，无空行 | PASS | 13/13 行有 Evidence 列；无 `无影响`/`下次统一改`；D5 给 `git show --stat 0be8ce4` + `git grep -i hiring`，D6 给 `mission.json:24-43`/`:51` |
| 2 | 抽样 ≥1 unchanged + ≥1 changed/added，当场指 `path:line` | PASS | D1（changed）→ `SKILL.md:51`（硬边界）、`:74`（Workflow 第 8 步）；D5（unchanged）→ 见 §2；D6（unchanged）→ 见 §2 |
| 3 | 对 `git diff --name-status` 反向核对：diff 文件都有行，矩阵不凭空多行 | PASS | 19 个变更文件逐一命中 D1–D4、D7–D13（D5/D6 为 unchanged 行，指向 diff 之外的文件，符合规范）；无凭空 changed 行 |
| 4 | forbidden 路径零改动 | PASS | `git status --porcelain locale package.json cordis.patch.yml paths.cjs .codebuddy-plugin .github icon.svg scripts/check_package.py skills/agent-mission-team/scripts skills/agent-mission-team/references/mission.schema.json` 输出为空 |
| 5 | 四处放行条件语义一致 | PASS（有措辞差异，见 R1/R2） | `git-workflow.md:54`、`operating-model.md:44`、`playbook.html:250`、`README.md:69`+`README.en.md:71`、`SKILL.md:51` 均要求「已记录的 DOC-SYNC 矩阵 + Review 反查」才落地 main |
| 6 | 结构完好 | PASS | `check_package.py` → `OK`/exit 0；`npm pack --dry-run` → 50 files（基线 48，+2 均入包）；`href="#docsync"`/`id="docsync"` 各 1；`agents/*.md` = 4；Unreleased 下 `### Changed` = 1；中英硬约束各 1 |

## 2. 抽样行的当场证据

- **D1（changed）**：`skills/agent-mission-team/SKILL.md:51` = `- No merge or direct push into main before a recorded DOC-SYNC matrix…`；`:74` = `8. Run DOC-SYNC inside Integrate before the merge…`；原 8/9 已顺延为 `:75`/`:76`，hire 4 条仍在 `:47-50` 连续。
- **D5（unchanged）**：`git grep -i hiring 0be8ce4 -- README.md README.en.md docs/ CHANGELOG.md` → 无命中（exit 1）；`git show --stat 0be8ce4` → `10 files changed, 1272 insertions(+), 17 deletions(-)`，与 D5 的理由逐字吻合。known gap 指向 ATO-2026-008（未立项），未在本 Mission 修。
- **D6（unchanged）**：`missions/ATO-2026-007/mission.json:24-43` 的 allowed_paths 不含 `docs/quickstart.md`、`docs/index.html`；`:51` 的 forbidden_paths 含 `locale/`。三处均未出现在 19 文件 diff 中，实测 `git status` 无相关改动。

其余 10 行（D2、D3、D4、D7、D8、D9、D10、D11、D12、D13）的行号引用已逐条复核，全部命中：`README.md:69/71/148`、`README.en.md:71/73/150`、`playbook.html:69/163/249/250/311/546-580`（导语 `:549`、全量行 `:555`）、`CHANGELOG.md:12-13/15/17-20`、`operating-model.md:44/54/84/89/106`、`git-workflow.md:33/45/54`、`agent-prompts.md:26/34`、`doc-sync.md:1-124`（9 个 H2，`:17` direct-push、`:103` public promise、`:121` 字段名、`:122` known gap）、`DOC_SYNC.md:1-27`、`VERIFY_PLAN.md:12-13`、`EVIDENCE.md:11`、`TEAM_CHARTER.md:38-39`、`agents/*`（owner `:21`、developer `:15`、reviewer `:16`、subagent `:14`）、`CONTRIBUTING.md:8/49`、`faq.md:48-50`。

## 3. 字段名与分档自洽（任务 3）

- **字段名一致**：`doc-sync.md:121` 声明的两个记录字段与模板逐字相符 —— `VERIFY_PLAN.md:12` `DOC-SYNC required: yes | no (reason) | n/a`、`:13` `Doc impact matrix (recorded at merge):`；`EVIDENCE.md:11` `Doc sync:`；`TEAM_CHARTER.md:38-39` `Doc sync owner:` / `Doc impact matrix:`。矩阵 8 列在 `doc-sync.md:88` 与 `DOC_SYNC.md:12` 逐字一致；`Action` 取值集合 `changed/unchanged/added/removed` 三处一致；`Tier: full | one-line | reduced` 与 `doc-sync.md:99-101` 三种档位一致。
- **分档优先级自洽**：`doc-sync.md:99-103` 与 `playbook.html:555/557` 同序（全量 → 一行 → 退化），且两处都有同一句覆盖规则「public promise 一律全量，即使只改两个文件」/「只要触及对外承诺，一律走全量矩阵」；`operating-model.md:84/89` 是摘要（A0/Fast 一行、Shaped/Governed 全量），不与三档冲突。唯一未写死的是「A0 且 ≤2 文件」时 one-line 与 reduced 谁优先 —— 两者都满足「有矩阵」，不构成判定歧义。
- **`EVIDENCE.md`/`TEAM_CHARTER.md` 不含字面 token `DOC-SYNC`**（各 0 次）：它们用规范里定义的字段名 `Doc sync:` / `Doc sync owner:`，与 `doc-sync.md:121` 一致，属正确实现。注意：任何「每个必改文件必须含 DOC-SYNC 字样」的 grep 会在这两个文件上误报，验收命令须按文件区分（`VERIFY-PLAN-001.md` 第 4 条已如此）。

## 4. Required changes（非阻断，可随下次提交或后续 Mission 处理）

- **R1** `skills/agent-mission-team/references/git-workflow.md:54`：merge conditions 只写 "DOC-SYNC recorded"，未提 direct push；而 `operating-model.md:44`、`SKILL.md:51`、`README.md:69`、`README.en.md:71` 都写了 merge-or-direct-push。建议改为 `- DOC-SYNC recorded (or a direct push treated as its MR/PR), and every matrix row has a link or a falsifiable reason;`。
- **R2** `docs/playbook.html:250`：硬门禁写「不合并到 main」，未提直接推送。§15 `:549` 已在全局解释「直接 push 的平台把这次 change set 当作 MR/PR」，故非阻断；建议补「或直接推送」四字，与 README 对齐。
- **R3** `skills/agent-mission-team/references/doc-sync.md:113`：「the matrix invents no rows」若被字面执行，会误判 unchanged 行（本 Mission 的 D5/D6 正是 diff 之外的 unchanged 行）。建议改为 `every changed/added/removed row maps to a file in the diff; unchanged rows may point outside it`。
- **R4** `skills/agent-mission-team/assets/templates/DOC_SYNC.md:16`：示例行 D3 的 `Triggering diff` 写 `own change`，不是 `path:line`，与 `doc-sync.md:92`「只写文档名不算」略有张力；示例建议直接给 `path:line`。
- **R5** 工件一致性（非代码 diff）：`evidence/EVIDENCE-001.md:11` 写「PM=DISC-01 待重签」，而 `evidence/DOC-SYNC-001.md:31` 记为已签。两份都是 Mission 工件，请 Owner 统一其一。

## 5. Residual risk

1. **无机器强制**：矩阵缺行只由 Review 与 Owner-Agent 兜底；`check_packed_files` 的 required 集不含 templates，新增 `DOC_SYNC.md` 入包但不会被 CI 断言存在。
2. **未提交即未固化**：当前 19 文件在工作区，`git diff --name-status main...HEAD` 为空，矩阵依据 `git status`；分支 commit 后应以 commit 为基准重跑一次反向核对（§1 第 3 条）。
3. **未做宿主端到端**：未验证 DSH / CodeBuddy 装包后阅读 playbook §15 与 `references/doc-sync.md` 的效果。
4. **known gap 未修**：0be8ce4 的 hiring 用户侧文档缺口（D5）留待 ATO-2026-008（未立项）；`locale/`、quickstart、index（D6）按裁定不动。
5. **分发面**：`missions/` 被 gitignore，矩阵不随包分发；远程只保留 MR/PR 摘要。
6. **DECISION-002 的时效**：main 保持 0be8ce4，origin/main 暂不含 DOC-SYNC；未来 rebase 到含 ATO-2026-008 的新 main 时，D5/D6 需重新判定（届时缺口可能已修）。
7. **措辞分歧**：R1/R2 的两处 direct-push 措辞不一致不影响本次判定，但下一次改这两行时必须同步，否则规则 5 会真的不成立。

## 6. 结论

19 文件、13 行矩阵、6 条 counter-check 全部通过；无 blocking 项。**May push branch: yes**（仅 `mission/ATO-2026-007/doc-sync`，推送前先 commit，commit message 带 Mission ID 与 `DOC-SYNC-001` 引用）。**main 不合并**，按 DECISION-002 延后。
