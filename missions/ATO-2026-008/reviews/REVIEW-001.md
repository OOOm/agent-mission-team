# Review REVIEW-001 · ATO-2026-008（REV-01，push main 前）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-008
Branch / Worktree: mission/ATO-2026-008/hiring-docs @ <repo>/.worktrees/ATO-2026-008
Base: main@5c3a4be（HEAD 未移动，改动在未提交工作区）
Reviewed: 工作区 7 文件 diff、DOC-SYNC-001.md、EVIDENCE-001.md、DECISION-001.md
Result: APPROVE
Required changes: 无阻塞项（2 处可选润色见 §6；不改不影响推送）
Residual risk: 见 §7（恒只读口径、无远程评审、missions/ 不入 Git、主 checkout 有未跟踪 docs/intro.html）
May push main: yes
```

## 1. 抽样当场指认（D1 改 / D8 不改）

- **D1（changed）**：`README.md:75-84` 为新增节（75 标题、77 首段、79-82 四条 bullet、84 结束语），`README.md:159` 为 FAQ 导语新增「临时专家与 Sub-Agent 的区别」。已在 worktree 实读，与矩阵一致。
- **D8（unchanged）**：`docs/index.html:110` 仍为 `<a href="playbook.html">规范全文</a>`；该文件不在 diff 中（`git diff --name-status` 无此文件），§16 落地后入口自动可达——理由可证伪，成立。
- 另核 D9：`docs/quickstart.md:89` 仍链 `faq.md`，同样不在 diff。

## 2. 六条反查

| # | 检查项 | 结果 |
|---|---|---|
| 1 | 每行有链接或可证伪理由 | 通过：D1–D7 均给 `path:line` 证据；D8/D9 给「diff 无此文件 + 既有链接行」两条可证伪依据 |
| 2 | 抽 1 改 + 1 不改当场指认 | 通过：D1 = `README.md:75-84,159`；D8 = `docs/index.html:110`（见 §1） |
| 3 | 7 文件都有行 | 通过：`git diff --name-status` = 7 个（全部 M），与 D1–D7 一一对应；`git diff --name-status 5c3a4be...HEAD` 为空因 HEAD 未动，矩阵已在「Not covered」披露，非漏记 |
| 4 | forbidden 路径零改动 | 通过：无 `skills/ agents/ bin/ scripts/ package.json .codebuddy-plugin/ .github/ docs/index.html docs/quickstart.md`；worktree 无未跟踪文件 |
| 5 | 事实不得写反 | 通过：见 §3，7 条逐条对照 |
| 6 | 结构与校验串 | 通过：见 §4 |

## 3. 事实方向逐条核对（不得写反）

| 事实 | 文档落点 | 结论 |
|---|---|---|
| `write` 只是声明，不是授权 | `README.md:81`、`docs/faq.md:54`、`docs/playbook.html:608,616` | 一致 |
| `architect`/`dba` 恒只读 | `README.md:77,81`、`docs/faq.md:54`、`docs/playbook.html:588,608,616` | 一致 |
| `ui` 只能在 `write_allowlist` 内声明写 | `README.md:77,81`、`docs/playbook.html:588,608`、`locale/en.json:4` | 一致 |
| 超时记 DECISION（非自动延长/非硬中断） | `docs/playbook.html:624`、`README.md:82`（Owner 重新批准策略） | 一致 |
| `dismissed` 需 `dismissed_at` + 交接 | `README.md:84`、`docs/playbook.html:589,623`（FAQ 只写「以 dismissed 终止」，未展开交接细节） | 一致 |
| ID 不复用 | `README.md:84`、`docs/faq.md:54`、`docs/playbook.html:589,605,625` | 一致 |
| 不写「validator 检查 brief 存在」 | 新增文本 0 处 `validator`；既有命中仅 `README.md:9`、`docs/faq.md:17`（未改动，且不涉及 brief） | 一致 |

## 4. 结构与校验串（worktree 实测）

- `python3 scripts/check_package.py` → `OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid`（exit 0）。
- `npm pack --dry-run --json` → **51 文件 / 88463 B**，`docs/intro.html` 不在包内；与基线 51 一致。
- TOC 16 / `<section id=` 16（一一对应）；`id="hiring"`=1；`href="#hiring"`=2（:70 TOC、:536 §14 注）；`href="#subagents"`=3（:68、:588、:599）；`hired specialist`=2；`temporary specialist`(en)=3。
- README 校验串：tarball=2、`install`=3、`update`=1，未换行改字。
- locale：`json.tool` 两文件通过；只改 `meta.description`；`meta.title` 未动。
- 禁词 grep（自动并行/自动招聘/人才市场/专家池/无限雇/省 N%/真人/生产权限/生产库）0 行；「运行时」仅既有文案与 `docs/playbook.html:628` 的否定句「不是运行时调度」。
- 篇幅：README 新节 10 行块；§16 45 行（≤70）；FAQ Q12 答案 1 段（≤5 行）。
- 中英同事实：README.en 与 README.md 的「只做一件事 / 报告线 / 批准 / 写权限 / 硬边界 / 两种结束 / ID 不复用 / §16 与模板指向」逐项对应，无新增或遗漏事实。

## 5. 小账核对（zh 增量）

- 实测：旧 description 121 字符、新 164 字符 → **净增 43**；追加句「；并可在已批准的 hiring_policy 内按需雇佣临时专家（UI、架构、DBA）。」为 **44 字符**。
- 因此 `DOC-SYNC-001.md:20`（D5）与 `EVIDENCE-001.md:55` 的「增量 44」是「追加句长度」口径，不是净增；两种口径都 ≤45，结论不变。
- 若要对齐，改为「净增 43 / 追加句 44」即可，位置：`missions/ATO-2026-008/evidence/DOC-SYNC-001.md:20`、`missions/ATO-2026-008/evidence/EVIDENCE-001.md:55`（REV 未擅自改 PM/DEV 行）。

## 6. 可选润色（不阻塞推送）

1. `README.md:77` 把「只做一件事」「只读规则」「终止方式」挤在一句，可读性一般；拆句更清楚。
2. `docs/faq.md:54` 同一段两次说「只能在 write_allowlist 内声明写 / 只是 write_allowlist 内的声明」，可合并一次。

## 7. Residual risk

1. **`恒只读` 口径**：按 DECISION-001 写「architect/dba 恒只读」。协议原文 `mission-reference.md:199,226`、`operating-model.md:76` 是「默认只读（read-only by default）」；若未来 policy 覆盖 `read_only_roles`，文档的「恒」会偏绝对。本轮不改协议，已记录。
2. **无远程评审**：A0 直接 push，主分支无 PR 预演与独立 CI 门；回滚只能 revert。
3. **`missions/` 被 gitignore**：DOC-SYNC 与 EVIDENCE 不随提交进 Git，推送/提交说明必须带 5–10 行摘要与证据链接（doc-sync.md:95），否则合并后无迹可查。
4. **主 checkout 有未跟踪 `docs/intro.html`**（61KB，非本 Mission）：推送时不得 `git add -A`；本次提交只应含 7 个文件。
5. **§14 `developer_subagents` 示例与 schema 的既有不一致**：按裁定本轮不修、不写进用户文档，留待后续 Mission。
6. **未做宿主端到端阅读验证**：未在安装本包后的 DSH / CodeBuddy 里实读 README 与 §16。

## 8. 推送前建议命令（只读复核，不代替 CI）

```bash
cd <repo>/.worktrees/ATO-2026-008
git status --short                      # 只应 7 个 M，无未跟踪
git diff --name-status                  # 与 DOC-SYNC D1–D7 对齐
python3 scripts/check_package.py        # 期望 OK
npm pack --dry-run                      # 期望 51 files
```

Delta after approval — 2026-12-02（REV-01）：「恒只读」→「默认只读」5 处（README.md:77,81；docs/playbook.html:588,608；docs/faq.md:54；README.en.md:79,83；locale/en.json:4），§16.3(:616) 补「read_only_roles 缺省 architect/dba，可由已批准的 policy 调整」——与 mission-reference.md:199,226 一致，无新增主张。
复测：pack 51、check_package OK、TOC/section 16/16、id/href 1/2/3、README 串 2/3/1、禁词 0；未改动其它文件。
结论：Delta after approval — APPROVE（May push main 仍为 yes）。
