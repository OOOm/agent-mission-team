# DOC-SYNC DOC-SYNC-001

```text
[TEAM=ATO-2026-008][TYPE=DOC-SYNC]
Mission: ATO-2026-008（临时专家用户文档补齐）
MR / PR: 无远程 MR/PR；本地 worktree <repo>/.worktrees/ATO-2026-008，分支 mission/ATO-2026-008/hiring-docs
Base -> Head: main@5c3a4be -> 工作区（未提交；HEAD 仍为 5c3a4be）
Tier: full
Files changed: 7（全部为修改，无新增/删除）；另记 2 行 unchanged：docs/index.html、docs/quickstart.md
```

## Doc impact matrix

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
|---|---|---|---|---|---|---|---|
| D1 | 用户入口 | `README.md#临时专家按需雇佣`、`#常见问题` | 新增 §「临时专家（按需雇佣）」+ FAQ 导语补主题词 | changed | `README.md:75-84`（10 行块；首段与 4 条 bullet）、`:159`（FAQ 导语含「临时专家与 Sub-Agent 的区别」）；校验串计数 2/3/1 未变 | PM+DEV | REV |
| D2 | 用户入口 | `README.en.md#temporary-specialists-on-demand`、`#faq` | 同构新节 + FAQ 导语补 `how temporary specialists differ from Sub-Agents` | changed | `README.en.md:77-86`（10 行块）、`:161`（FAQ 导语）；中文为准声明未动，链接仍为相对路径；`temporary specialist` 命中 3 | PM+DEV | REV |
| D3 | 协议与模板 | `docs/playbook.html#hiring`、`#subagents` | TOC 增 §16；§14 增消歧注；§15 后新增 §16 全节 | changed | `docs/playbook.html:70`（TOC「16 临时专家」）、`:536`（§14 命名注意，回链 `#hiring`）、`:585-629`（§16：定义、16.1–16.4、1 表 1 callout）；锚点 `id="hiring"`=1、`href="#hiring"`=2、`href="#subagents"`=3；`hired specialist`=2 | DEV | REV |
| D4 | 使用文档 | `docs/faq.md` Q12 | 文末追加「临时专家（hiring）是什么？和 Developer Sub-Agent 有什么区别？」 | changed | `docs/faq.md:52-54`（Q12，答案 1 段 ≤5 行）；末尾链 `playbook.html#hiring`；Q1–Q11 编号与文字未动 | PM+DEV | REV |
| D5 | 宿主适配 | `locale/zh.json` `meta.description` | description 追加 hiring_policy 短句 | changed | `locale/zh.json:4`（单行合法 JSON）；增量 44 字符（≤45）；`meta.title` 未动；`json.tool` 通过 | DEV | REV |
| D6 | 宿主适配 | `locale/en.json` `meta.description` | description 追加 timeboxed hires 短句（read-only for architect/DBA；UI 仅在 allowlist 内声明写） | changed | `locale/en.json:4`（单行合法 JSON）；`meta.title` 未动；`json.tool` 通过 | DEV | REV |
| D7 | 变更记录 | `CHANGELOG.md` 0.5.0 / Added 第 5 条 | 分号后半句「对应的用户侧文档尚未补齐」→ 指向 README 与 playbook §16 | changed | `CHANGELOG.md:13`（保留 `0be8ce4`；同日版本号与日期未动；无 `[Unreleased]`、未加版本节） | DEV | REV |
| D8 | 用户入口 | `docs/index.html` | 无（不在本轮 diff） | unchanged | 不改：该层由 README 与 playbook §16 承担，index 不承诺 hiring；可证伪：`git diff --name-only` 无此文件，`docs/index.html:110` 已链 `playbook.html`，§16 落地后自动可达 | PM | REV |
| D9 | 使用文档 | `docs/quickstart.md` | 无（不在本轮 diff） | unchanged | 不改：该层由 README 与 playbook §16 承担，quickstart 不承诺 hiring；可证伪：`git diff --name-only` 无此文件，`docs/quickstart.md:89` 已链 `faq.md`，Q12 落地后自动可达 | PM | REV |

```text
Signed (PM / Discovery): DISC-01 — checked 9 rows, including 2 unchanged (docs/index.html, docs/quickstart.md) — 2026-12-02
Signed (DEV / Parent Developer): DEV-01 — checked 9 rows, including 2 unchanged (D8, D9) — 2026-12-02
Reviewed (REV): APPROVE — sampled D1, D8 — 2026-12-02 REV-01（D5 增量口径：净增 43 / 追加句 44，均 ≤45，见 REVIEW-001）
Owner-Agent: 待 ORCH-01 在合并/推送前记录 DOC-SYNC 与 evidence 链接
```

## Not covered

- 未 `git commit` / push，故 `git diff --name-status main...HEAD` 为空；本矩阵的 diff 依据是工作区状态（`git diff --name-only` = 7 文件）。
- MR/PR 描述里的 5–10 行摘要未写（无远程 MR/PR）；`missions/` 被 gitignore，合并时需从本文件粘贴。
- 未做宿主端到端阅读验证（DSH / CodeBuddy 安装本包后阅读 README 与 playbook §16）。
- 事实措辞两处：①按 DECISION-001 把 hire「默认只读」改为「默认不写；ui 只能在 write_allowlist 内声明写」；②REV 终审指出 `read_only_roles` 为可选配置，「恒只读」过强，全文改为「architect/dba 默认只读」，并在 §16.3 补「`read_only_roles` 缺省为 architect、dba，可由已批准的 policy 调整」。D1/D2 仍为 changed，REV 行保持原样。
- 主 checkout 的未跟踪 `docs/intro.html` 未进入本 worktree，也未提交；本次打包 51 文件与基线 51 一致。
