# DOC-SYNC DOC-SYNC-001

```text
[TEAM=ORCH-01 / DISC-01 / DEV-01 / REV-01][TYPE=DOC-SYNC]
Mission: ATO-2026-014
MR / PR: 无（本地 main 交付；未 push）
Base -> Head: 9ffb421 -> 工作区未提交（9 文件，+约 1100/−99）
Tier: full
Files changed: .github/workflows/validate.yml, bin/dsh-agent-mission-team.mjs, package.json,
               scripts/check_package.py, scripts/install_codebuddy.py,
               skills/agent-mission-team/references/mission.schema.json,
               skills/agent-mission-team/scripts/init_mission.py,
               skills/agent-mission-team/scripts/test_validate_mission.py,
               skills/agent-mission-team/scripts/validate_mission.py
```

**判读来源**：`DISC-01`（Discovery 半边）与 `DEV-01`（Parent Developer 半边）独立判读同一份 diff；`REV-01` 反查。两份判读在 8 处硬失真上一致，DEV-01 另补了 4 类「不完整」与 5 个需 Owner 裁决项。

**结论**：本批 diff 造成 **17 处读者可见陈述失真或过时**，其中 **8 处是「说反话」**。严格按「本批修 = ≤2 行事实修正 **且** 文件在 `scope.allowed_paths` 内」的规则，**0 处可在本批修**——因为所有受影响文档都在 allowed_paths 之外（`docs/` 还是 forbidden）。

## 矩阵

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
|---|---|---|---|---|---|---|---|
| D1 | Protocol | `skills/agent-mission-team/references/mission-reference.md:129` | `validate_mission.py` `check_flow`/`check_dedup_record` | changed | 原文「does not read the check's content」；现在非 draft 会读 `Verdict`/`Checked at` | PM+DEV | REV |
| D2 | Protocol | `references/mission-reference.md:273` | `validate_mission.py` `check_gate_file`（brief） | changed | 原文「does not check that the file exists」；现在检查 | PM+DEV | REV |
| D3 | Protocol | `references/mission-reference.md:111` | 同上 | changed | `flow.dedup_check` 约束列只写路径，缺「文件必须存在 + 非 draft 需已填 verdict」 | DEV | REV |
| D4 | Protocol | `references/mission-reference.md:3` + `references/doc-sync.md:65` | `check_example()` 临时 root fixture | changed | 「示例可被 validator 验证」仅在 fixture root 下成立；单独跑 CLI 现走 P1-E 跳过分支 | DEV | REV |
| D5 | Spec site | `docs/playbook.html:663` | `validate_mission.py` | changed | 「validator 只校验路径形态，不读内容」 | PM+DEV | REV |
| D6 | Changelog | `CHANGELOG.md:10` | `validate_mission.py` | changed | 「结构校验（路径形态，不读内容）」 | DEV | REV |
| D7 | Changelog | `CHANGELOG.md:26` | `validate_mission.py` | changed | Known 段「只校验路径形态，不检查文件是否已落盘」 | DEV | REV |
| D8 | Release | `docs/releasing.md:22` | `package.json` `files` 收窄 | changed | 「`files` 含 `docs/`，新增文档不用改白名单」；现在新增 docs 文件**静默不入包** | PM+DEV | REV |
| D9 | Contributing | `CONTRIBUTING.md:47` | `package.json` `files` 收窄 | changed | 「`docs/` 全量入包…往 docs 加文件给 tarball 加体积」；机制已反转 | DEV | REV |
| D10 | Delivery loop | `DELIVERY-PROFILE.md:13` | `.github/workflows/validate.yml` 新增 unittest 步骤 | changed | 单次成本只列 check_package + npm pack；违反 `CONTRIBUTING.md:7`「改 CI required checks 同一改动更新 profile」 | DEV | REV |
| D11 | Delivery loop | `DELIVERY-PROFILE.md:17` | `package.json` `files` | changed | 「`docs/` 随包分发（`files` 含 `docs/`）」已假 | DEV | REV |
| D12 | Delivery loop | `DELIVERY-PROFILE.md:5` | 同上 | changed | 「Last verified」需随触发/检查/打包变化更新 | DEV | REV |
| D13 | Usage | `README.md:118` / `README.en.md:120` | `bin/dsh-agent-mission-team.mjs` `update()` | changed | 「`update` 用 `update --latest` 重新解析来源」；本地 link + `--force` 现走 `add` | PM+DEV | REV |
| D14 | Release | `docs/releasing.md:94` | 同上 | changed | 同上，未覆盖本地 + force 的 `add` 路径 | PM+DEV | REV |
| D15 | Contributing | `CONTRIBUTING.md:15` | `check_package.py` `check_missions`/`tracked_files`/unittest | changed | 校验清单未提本地 Missions、单测、git 工作区依赖 | DEV | REV |
| D16 | Protocol | `skills/agent-mission-team/SKILL.md:99` | `validate_mission.py` | changed | 「validates … the optional steward/flow dedup gate」未说明会读文件与 verdict | DEV | REV |
| D17 | FAQ | `docs/faq.md:58` | `validate_mission.py` | changed | 「没有 `flow.dedup_check` 不能离开 draft」仍真，但未提空模板/无 verdict 同样被拒 | PM | REV |
| D18 | Internal | `references/delivery-loop.md:70` | `validate.yml` | changed | 「Cost per run: one job (… check_package, npm pack)」漏 unitteste 步骤 | DEV | REV |
| D19 | Package docs | `docs/faq.md:38-42`、`docs/playbook.html:582-583`、`CONTRIBUTING.md:50`、`docs/releasing.md:18-19` | `validate.yml` + `npm test` | changed | 本地检查命令清单仍只有 check_package + npm pack；现应含 `npm test` / unittest | PM+DEV | REV |
| D20 | Scope | `references/mission-reference.md:178` | `check_skill_path` 加盘符拒绝 | changed | 路径规则只列「no absolute paths, no backslashes, no `..`」，缺「no Windows drive letters」 | DEV | REV |
| D21 | Package docs | `docs/faq.md` / `CONTRIBUTING.md` | `tracked_files()` 依赖 git | changed | 从 npm tarball 或 `git archive` 目录里跑 `check_package.py` 现会红，文档未注明「需在 git 工作区内运行」 | DEV | REV |

## 未失真、明确不要动的（防过度修正）

| 文件 | 理由 |
|---|---|
| `docs/quickstart.md` | 不描述 validator 行为、打包白名单或 `update` 语义 |
| `agents/mission-steward.md`、`mission-owner.md`、`mission-reviewer.md`、`mission-developer.md` | 四个 prompt 都没有「validator 只校验路径／不读文件」类断言；steward 讲的是产出职责，与新实现一致 |
| `.github/ISSUE_TEMPLATE/{mission,task,decision,hire}.yml` | 验收示例（`check_package.py` 退出码 0）仍有效；brief/evidence 字段仍准确 |
| `.github/PULL_REQUEST_TEMPLATE.md` | 通用要求，无具体命令或 validator 断言 |
| `references/mission-reference.md:183` | 「validator does not check whether a Skill directory exists」**仍为真** |
| `missions/ATO-2026-014/flow/DEDUP-CHECK-001.md` | 其中「只校验路径字符串，不查文件存在」是**修复前的观测证据**，属历史记录，不得改写 |

## 需要 Owner 决策的三项

### O1 · 是否扩 `allowed_paths` 以修 D1/D2（`references/mission-reference.md` 两行）

该文件随 npm 包发布、是 Agent 直接照抄的字段契约。不修的后果：Agent 按「不用填内容」操作，然后被 validator 拒绝并归因为「工具坏了」。

建议：扩 1 个路径，只改两行。

### O2 · 是否扩 `allowed_paths` 以修 D10/D11/D12（`DELIVERY-PROFILE.md`）

这不是措辞问题：`CONTRIBUTING.md:7` 要求「改 CI required checks 时同一改动更新 profile」，本 diff 加了 CI 步骤却没更新，**违反仓库自己的贡献规则**。该文件的价值就是「每个事实都有证据」。

建议：扩 1 个路径，改 3 行（事实 2 的步骤、事实 6 的 `files`、Last verified）。

### O3 · 其余 15 处

建议**全部留后续文档 Mission**（A0）。理由：`docs/`、`README*`、`CHANGELOG.md`、`CONTRIBUTING.md`、`references/*.md` 全部在 allowed_paths 之外，本批扩到 17 处等于把 bugfix 变成文档 sweep，且会让逐行复核失效。合并不该因为文档而无限延期，但**必须在合并前建好后续 Issue**。

## 与 issue #2 的关系

- **issue #2 的 12 条 P2：0 条被修、0 条因本 diff 新失效、0 条加重。**
- 本批新增的失真**不在** P2 清单内，是 P0-3 / P1-7 / P1-8 / P0-4 的副作用。
- pre-existing 且与 issue #2 同源的失真（`README.md:9`「会拒绝未批准的 manifest」、`CHANGELOG.md:25`/`DELIVERY-PROFILE.md:16` 发布状态、`scripts/install_codebuddy.py:21` 的 4→5 agent）本批未碰，仍待后续。

## 未覆盖

- `docs/intro.html` 与两张 JPG 是未跟踪草稿，不入 git、不入包、不被 Pages 托管，不计入读者可见矩阵。
- `research/*` 明确定位「不对外、不入包」，优先级最低。
- GitHub Release 的 tarball 由 `git archive` 生成，不读 `package.json` 的 `files`，故 D8–D11 不影响已发布产物，只影响「本地 `npm pack` 与贡献者预期」。

## 处置结果（DECISION-004）

| 决策 | 范围 | 结果 |
|---|---|---|
| **O1** | D1、D2（`references/mission-reference.md:129`、`:273`） | **已修**（人类 Owner 批准扩 1 文件）。改了 2 行：`validator … requires the referenced file to exist … reads the recorded Verdict:/Checked at:`；`brief … The validator also requires that file to exist, and requires evidence to exist once the hire is delivered` |
| **O2** | D10、D11、D12（`DELIVERY-PROFILE.md:5`、`:13`、`:17`） | **已修**（批准扩 1 文件）。改了 3 行：Last verified、事实 2 的 CI 步骤与实测 4–5 秒、事实 6 的 docs 白名单反转 |
| **O3** | D3、D4、D5–D9、D13–D21（其余 15 处） | **留后续 A0 文档 Mission**。合并后在 issue #2 留评论登记 |

`references/mission-reference.md:183`（「The validator does not check whether a Skill directory exists.」）**仍为真，未改**。

## 签署

```text
Signed (PM / Discovery): DISC-01 — checked 21 rows, including 5 explicitly unaffected — 2026-12-03
Signed (DEV / Parent Developer): DEV-01 — checked 21 rows — 2026-12-03
Reviewed (REV): REV-01 — per REVIEW-002, APPROVE 附两条前置；前置 1 由 DECISION-003 处置、前置 2 由本文件 + DECISION-004 处置
Owner-Agent: recorded — ORCH-01, 2026-12-03T15:50+08:00（DECISION-004）
```

规则提醒：本文件不算批准；`merge` 是 Owner 决策。DOC-SYNC 闸门已满足：O1/O2 已落地，O3 已登记并记录后果（随包发布的 `CHANGELOG.md` 与 `docs/` 会与代码矛盾一个版本）。
