# EVIDENCE EVIDENCE-001

```text
[TEAM=ATO-2026-010][TYPE=EVIDENCE]
Mission: ATO-2026-010
Base: 347d67b（v0.5.1）
Head: e12e9af4c61333bb02015e7c66988e49075785b7
Branch: main（本地；未 push）
Files: 31（27 改 + 4 增，+678 / −69）
```

## 1. 交付内容

| 类别 | 文件 | 说明 |
|---|---|---|
| 契约 | `references/mission.schema.json`、`scripts/validate_mission.py`、`scripts/test_validate_mission.py` | `team_manifest.steward` + `flow{dedup_check,work_index,wip}`；离开 draft 的闸门；+10 单测 |
| 生成器 | `scripts/init_mission.py` | 默认声明 steward、生成 `flow/DEDUP-CHECK-001.md` 与 `flow/FLOW_REVIEW-001.md`；`--no-steward` 保留旧形态 |
| 模板 | `assets/templates/{DEDUP_CHECK,FLOW_REVIEW,WORK_INDEX,MISSION,TEAM_CHARTER}.md` | 去重、复盘、索引；Mission/Charter 增 Steward 行 |
| 协议 | `SKILL.md`、`references/{operating-model,agent-prompts,mission-reference,git-workflow}.md` | 角色定义、权限、三向对比、事件与合并条件 |
| 角色 | `agents/mission-steward.md` | 第 5 个 CodeBuddy agent，`disallowedTools: Write, Edit` |
| 包校验 | `scripts/check_package.py` | agent 关闭集合 4→5；init 产物断言 steward/flow |
| 文档 | README(.en)、`docs/{playbook.html,faq.md,quickstart.md,index.html,releasing.md}`、`locale/*.json`、`CHANGELOG.md`、`CONTRIBUTING.md` | 用户侧可发现；playbook §17；FAQ Q13 |
| 版本 | `package.json`、`.codebuddy-plugin/{plugin,marketplace}.json` | 0.6.0 三处同步 |

未改：`bin/`、`cordis.patch.yml`、`paths.cjs`、`icon.svg`、`.github/`、`research/`、`docs/intro.html`、`missions/ATO-2026-001..009/`。

## 2. 验收命令与结果（提交 e12e9af 上重跑）

| # | 命令 | 退出码 | 结果 |
|---|---|---|---|
| 1 | `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | 0 | `OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid` |
| 2 | `python3 skills/agent-mission-team/scripts/test_validate_mission.py` | 0 | `Ran 55 tests ... OK`（含 10 个新用例） |
| 3 | `python3 skills/agent-mission-team/scripts/validate_mission.py missions/ATO-2026-010/mission.json` | 0 | `OK`，Locale and Team Manifest valid |
| 4 | 同上，临时副本删除 `flow` | 1 | `ERROR: team_manifest.steward is declared but flow.dedup_check is missing...`（闸门生效） |
| 5 | 同上，临时副本 `flow.wip.ready=0` | 1 | `ERROR: flow.wip.ready must be an integer between 1 and 9` |
| 6 | 旧 manifest `missions/ATO-2026-001..009/mission.json` | 0 ×9 | 旧记录不回归 |
| 7 | `npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json` | 0 | 58 files（较基线 +4：3 模板 + 1 agent；另含未跟踪 docs 草稿，见残余） |
| 8 | `grep -c 'href="#steward"' docs/playbook.html` / `id="steward"` | — | 1 / 1 |
| 9 | `ls agents/*.md \| wc -l` | — | 5 |
| 10 | `init_mission.py --no-steward` 冒烟 | 0 | 无 `steward`/`flow`，不渲染 flow 模板，manifest 仍合法 |

## 3. 验收清单（对 mission.json acceptance）

1. 角色定义、权限边界、汇报线：SKILL.md:30,52-53；operating-model.md:41,83-96；agent-prompts.md:19-31；mission-reference.md:91-135。与 hire / Sub-Agent 的三向对比在 mission-reference.md:117 与 playbook.html:672。✅
2. `steward`/`flow` 字段与 schema/validator 一致：schema:87,241-265；validator `check_flow`；单测 `FlowStewardValidationTest`。✅
3. 闸门有效且向后兼容：见命令 3–6。✅
4. init 生成 steward/flow 与两份 flow 记录：见命令 10 与 check_package 的 `check_init`。✅
5. 第 5 个 agent 与全部「4 个」表述同步：`check_package` 关闭集合、README:31,148、README.en:33,150、quickstart:76、index:143。✅
6. playbook §17、README 四条硬约束、FAQ Q13、locale、CHANGELOG：见 DOC-SYNC-001 的 D1/D3/D19/D20/D24/D25。✅
7. 本 Mission 自证：`flow/DEDUP-CHECK-001.md`、`flow/FLOW-REVIEW-001.md`、`evidence/DOC-SYNC-001.md`。✅
8. forbidden 路径零改动：`git show --name-status e12e9af` 不含任何 forbidden 路径。✅

## 4. 残余风险

- `flow.dedup_check` 只校验路径形态，不读内容；去重结论的质量仍需 Owner/Review 判断。
- `WORK-INDEX.md` 是仓库级文件，未随包分发（`missions/` 在 `.gitignore` 内）。跨仓库使用时需自行建立；这是文档中已写明的边界。
- `docs/intro.html`（未跟踪草稿）仍写「4 个 mission-*」；本 Mission 未纳入，DOC-SYNC 已记为 not covered。
- 未 push、未打 tag、未发布 npm、未更新本机 profile；已安装的 v0.5.1 不会包含本角色。
- 本 Mission 在单 Agent 宿主中顺序扮演各角色；Steward 记录与 Owner 批准由同一 Agent 落笔，独立性弱于多 Agent 宿主。已在 `FLOW-REVIEW-001.md` 记为局限。

## 5. 证据指针

- 提交：`e12e9af`（`git show --stat e12e9af`）
- 去重：`missions/ATO-2026-010/flow/DEDUP-CHECK-001.md`
- 决策：`missions/ATO-2026-010/decisions/DECISION-001.md`
- 评审：`missions/ATO-2026-010/reviews/{IMPLEMENTATION-PACKET-001,VERIFY-PLAN-001,REVIEW-001}.md`
- 文档矩阵：`missions/ATO-2026-010/evidence/DOC-SYNC-001.md`
- 流程复盘：`missions/ATO-2026-010/flow/FLOW-REVIEW-001.md`
