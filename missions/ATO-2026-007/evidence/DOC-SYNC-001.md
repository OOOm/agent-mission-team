# DOC-SYNC DOC-SYNC-001

```text
[TEAM=ATO-2026-007][TYPE=DOC-SYNC]
Mission: ATO-2026-007（DOC-SYNC 合并前文档同步闸门）
MR / PR: 无远程 MR/PR；本地 worktree 分支 mission/ATO-2026-007/doc-sync
Base -> Head: main@0be8ce4 -> 工作区（未提交；HEAD 仍为 0be8ce4）
Tier: full
Files changed: 19（17 改 + 2 新增，见 EVIDENCE-001）
```

## Doc impact matrix

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
|---|---|---|---|---|---|---|---|
| D1 | 协议与模板 | `skills/agent-mission-team/SKILL.md:47-51`、`:64-75` | 新增第 5 条硬边界与 Workflow 第 8 步 | changed | `skills/agent-mission-team/SKILL.md:51`（边界，覆盖 merge 与 direct push）、`:74`（第 8 步）；hire 4 条在 `:47-50` 仍连续 | PM+DEV | REV |
| D2 | 用户入口 | `README.md:69-71`、`:148`；`README.en.md:71-73`、`:150` | 硬约束两条 → 三条（含直接 push）+ DOC-SYNC 段 + FAQ 话题词 | changed | `README.md:69`（「不合并或直接推送到 main」）、`:71`、`:148`；`README.en.md:71`（no merge or direct push）、`:73`、`:150`（`documentation sync gate`，与中文清单同序） | PM+DEV | REV |
| D3 | 宿主适配 | `docs/playbook.html#docsync`（TOC `:69`、§15 `:546-580`） | TOC + 新 §15 + INTEGRATE 卡 + 事件词表 + 硬门禁 + §09 Fast 行 | changed | `docs/playbook.html:69`、`:163`、`:249`、`:250`、`:311`、`:546-580`（导语 `:549` 含「直接 push 的平台把这次 change set 当作 MR/PR」；分档表 `:555` 全量行含「触及对外承诺一律全量」）；锚点成对 1/1 | DEV | REV |
| D4 | 变更记录 | `CHANGELOG.md:7-20` | 合并两个 `### Changed`；Added 补 DOC-SYNC 与 hiring 各一行 | changed | `CHANGELOG.md:15`（Unreleased 下唯一 `### Changed`）、`:17-20`（4 条 bullet 顺序保留）、`:12-13`（新增两条） | DEV | REV |
| D5 | 变更记录 | 0be8ce4 hiring 的用户侧文档（`README*`、`docs/*.md`、`docs/playbook.html`、`CHANGELOG.md`） | 0be8ce4 改了 10 个文件、+1272/−17，用户侧文档 0 文件 | unchanged | 不改：按 Owner 裁定 6 只记 known gap，留待后续文档补齐 Mission（建议 ATO-2026-008，尚未立项）；本 Mission 只补事实行 `CHANGELOG.md:13`。可证伪：`git show --stat 0be8ce4` 的文件清单 + `git grep -i hiring README* docs CHANGELOG.md` 在 0be8ce4 上无命中 | PM | REV |
| D6 | 使用文档 / 打包 | `docs/quickstart.md`、`docs/index.html`、`locale/en.json`、`locale/zh.json` | 无（不在本 Mission 改动面） | unchanged | 不改：`docs/quickstart.md`、`docs/index.html` 不在 `mission.json:24-43` allowed_paths；`locale/` 在 `mission.json:51` forbidden_paths；Owner 裁定 8 记 residual | PM | REV |
| D7 | 协议与模板 | `references/operating-model.md`、`references/git-workflow.md`、`references/agent-prompts.md` | Integrate 语义、合并前置、事件词表、Merge conditions、两个角色 prompt | changed | `operating-model.md:44,54,84,89,106`；`git-workflow.md:33,45,54`（`:54` 含 direct push 括注）；`agent-prompts.md:26,34` | DEV | REV |
| D8 | 协议与模板 | `skills/agent-mission-team/references/doc-sync.md` | 新闸门的规范源（9 个 H2，124 行，英文；含 direct-push 路径、public promise 优先与 known gap 表述） | added | `skills/agent-mission-team/references/doc-sync.md:1-124`（`:17` 直接 push 句、`:103` public promise 全量句、`:121` 字段名与模板逐字一致、`:122` known gap） | DEV | REV |
| D9 | 协议与模板 | `skills/agent-mission-team/assets/templates/DOC_SYNC.md` | 矩阵模板（8 列 + 签署 + 两行示例；D3 示例 Triggering diff 为 `SKILL.md:36-50`） | added | `skills/agent-mission-team/assets/templates/DOC_SYNC.md:1-27`（示例 `:16`） | DEV | REV |
| D10 | 协议与模板 | `assets/templates/VERIFY_PLAN.md`、`EVIDENCE.md`、`TEAM_CHARTER.md` | 放行判断、证据、章程各加字段 | changed | `VERIFY_PLAN.md:12-13`（`DOC-SYNC required: yes \| no (reason) \| n/a`、`Doc impact matrix (recorded at merge):`；`Result:`/`May implementation start:` 字段名未动）、`EVIDENCE.md:11`、`TEAM_CHARTER.md:38-39` | DEV | REV |
| D11 | 示例与 Agent | `agents/mission-owner.md`、`mission-developer.md`、`mission-reviewer.md`、`mission-subagent.md` | 4 个 agent 正文各加一段；frontmatter 不动 | changed | `agents/mission-owner.md:21`、`mission-developer.md:15`、`mission-reviewer.md:16`、`mission-subagent.md:14`；`agents/*.md` 仍为 4 个 | DEV | REV |
| D12 | 协议与模板 | `CONTRIBUTING.md:8`、`:48-49` | 规则 2 扩写 + 文档纪律第 7 条 | changed | `CONTRIBUTING.md:8`、`:49`；既有 1–6 条编号与 tarball/npx 纪律原文未动 | DEV | REV |
| D13 | 使用文档 | `docs/faq.md:48-50`（Q11） | 新增「文档没跟着改会怎样」；Q1–Q10 编号不变 | added | `docs/faq.md:48-50`；`README.md:148` 话题清单已含「文档同步闸门」 | PM+DEV | REV |

```text
Signed (PM / Discovery): checked 13 rows, including 2 unchanged (D5, D6) — 2026-12-02
Signed (DEV / Parent Developer): checked 13 rows, including 2 unchanged (D5, D6) — 2026-12-02
Reviewed (REV): APPROVE — sampled D1, D5, D6
Owner-Agent: 待记录（无远程 MR/PR；合并前由 ORCH-01 记录 DOC-SYNC 与 evidence 链接）
```

## Not covered

- 未 `git commit` / push，故 `git diff --name-status main...HEAD` 为空；本矩阵的 diff 依据是工作区状态（`git status --porcelain` 17 M + 2 ??，`git diff --stat` 17 files +85/−20）。
- MR/PR 描述里的 5–10 行摘要未写（无远程 MR/PR）；`missions/` 被 gitignore，合并时需从本文件粘贴摘要。
- 未做宿主端到端验证（DSH / CodeBuddy 安装本包后阅读 playbook §15）。
- 0be8ce4 的 hiring 用户侧文档缺口未修（D5，留待后续文档补齐 Mission，建议 ATO-2026-008，尚未立项）；`locale/`、quickstart、index 未动（D6）。
- 复核提示：`missions/ATO-2026-007/decisions/DECISION-001.md`、`reviews/IMPLEMENTATION-PACKET-001.md`、`reviews/VERIFY-PLAN-001.md` 仍按裁定原文写「ATO-2026-008」，属 Review/Owner 工作线的既有工件，本 lane 未改；对外文档统一为「后续文档补齐 Mission（建议 ATO-2026-008，尚未立项）」。
