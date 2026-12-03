# DOC-SYNC DOC-SYNC-001

```text
[TEAM=ATO-2026-010][TYPE=DOC-SYNC]
Mission: ATO-2026-010
MR / PR: 本地主干提交（无远程 MR；non_goal 不建远程 PR）
Base -> Head: 347d67b -> HEAD（提交待记录，见 evidence/EVIDENCE-001.md）
Tier: full
Files changed: 27 modified + 4 added（见 git diff --name-status）
```

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
|---|---|---|---|---|---|---|---|
| D1 | User entry | README.md 硬约束段 | README.md:69 | changed | 「硬约束有四条」新增去重一条 | PM+DEV | REV |
| D2 | User entry | README.md#流程管家（常驻） | README.md:75-83 | added | 角色段与 HK 边界 | PM+DEV | REV |
| D3 | User entry | README.en.md#resident-flow-steward | README.en.md:77-87 | added | 英文对应段；Four hard constraints | PM+DEV | REV |
| D4 | User entry | README.md / README.en.md agents 计数 | README.md:31,148；README.en.md:33,150 | changed | 4 个 mission-* → 5 | DEV | REV |
| D5 | Version | README.md / README.en.md 版本与 tarball 名 | README.md:7,121,133；README.en.md:9,123,135 | changed | 0.6.0；`check_version_docs` 通过 | DEV | REV |
| D6 | Protocol | skills/agent-mission-team/SKILL.md core model / boundaries / workflow | SKILL.md:30,52-53,70,79 | changed | 角色定义 + 去重闸门 + 工作流 | DEV | REV |
| D7 | Protocol | references/operating-model.md 拓扑 / 权限 / 新节 / 指标 | operating-model.md:21,41,83-96 | changed | Steward rules 节 + 指标 5 条 | DEV | REV |
| D8 | Protocol | references/agent-prompts.md#flow-steward | agent-prompts.md:19-31,73 | added | 角色提示词 + preflight 行 | DEV | REV |
| D9 | Protocol | references/mission-reference.md#steward-and-flow | mission-reference.md:23,91-135 | added | 字段表 + 三向对比 + 规则 | DEV | REV |
| D10 | Protocol | references/git-workflow.md 事件与合并条件 | git-workflow.md:69,90,114 | changed | `DEDUP-CHECK`/`FLOW-REVIEW` 事件、Ready 与 merge 条件 | DEV | REV |
| D11 | Schema | references/mission.schema.json | mission.schema.json:87,241-265 | changed | `steward` 属性 + `flow` 对象 | DEV | REV |
| D12 | Template | assets/templates/DEDUP_CHECK.md | 新增 | added | 去重记录模板 | DEV | REV |
| D13 | Template | assets/templates/FLOW_REVIEW.md | 新增 | added | 流程复盘模板 | DEV | REV |
| D14 | Template | assets/templates/WORK_INDEX.md | 新增 | added | 仓库级索引模板与规则 | DEV | REV |
| D15 | Template | assets/templates/{MISSION,TEAM_CHARTER}.md | MISSION.md:42；TEAM_CHARTER.md:8,20,36-37 | changed | Steward 行 | DEV | REV |
| D16 | Example | assets/examples/minimal-mission.json | 第 30、45-52 行附近 | changed | steward + flow 示例 | DEV | REV |
| D17 | Agent | agents/mission-steward.md | agents/mission-steward.md:1-30 | added | 第 5 个 CodeBuddy agent，只读 | DEV | REV |
| D18 | Build | scripts/check_package.py 关闭集合与 init 断言 | check_package.py:135-141,379-386,457,651-665 | changed | agent 集合 4→5、flow 文件断言 | DEV | REV |
| D19 | Docs | docs/playbook.html TOC + §17 | playbook.html:71,142,634-691 | added | 在线规范第 17 节；锚点成对 | PM+DEV | REV |
| D20 | Docs | docs/faq.md Q13 | faq.md:56 | added | 「会不会多一个 Agent、拖慢流程」 | PM+DEV | REV |
| D21 | Docs | docs/quickstart.md 版本与计数 | quickstart.md:23,76 | changed | 0.6.0；5 个 mission-* | DEV | REV |
| D22 | Docs | docs/index.html 版本与计数 | index.html:7,81,143,167 | changed | 0.6.0；5 个 mission-* | DEV | REV |
| D23 | Docs | docs/releasing.md 版本引用 | releasing.md 全文 | changed | 0.5.1 → 0.6.0（未打 tag，流程文本同步） | DEV | REV |
| D24 | Edition | locale/{zh,en}.json | locale/zh.json:3；locale/en.json:3 | changed | 描述补常驻管家 | PM | REV |
| D25 | Release | CHANGELOG.md 0.6.0 | CHANGELOG.md:5-27 | added | Added / Changed / Known | PM+DEV | REV |
| D26 | Process | CONTRIBUTING.md 规则 6 / 文档纪律 2 | CONTRIBUTING.md:12-18,33 | changed | 新角色同步清单；tarball 名 0.6.0 | DEV | REV |
| D27 | Manifest | package.json / .codebuddy-plugin/{plugin,marketplace}.json | package.json:3；plugin.json:3；marketplace.json | changed | 版本 0.6.0 三处同步 | DEV | REV |
| D28 | Internal | missions/ 下的 Mission 工件 | missions/ATO-2026-010/ | added | 不入包、不发布；gitignored | PM+DEV | REV |

```text
Signed (PM / Discovery): checked 28 rows, including D1/D2/D19/D20 changed-or-added — 2026-12-03
Signed (DEV / Parent Developer): checked 28 rows — 2026-12-03
Reviewed (REV): APPROVE — sampled D2, D9, D17, D18 (anchor, three-way table, agent frontmatter, closed-set)
Owner-Agent: recorded — 2026-12-03
```

## Not covered

- `docs/intro.html`、`docs/assets/intro-cover.jpg`、`docs/assets/intro-decision-preview.jpg`、`issue-draft-git-orchestration.md`：工作区未跟踪草稿/素材，不在本 Mission 范围，未被本次 diff 触及。
- `missions/ATO-2026-001..009/`：历史记录，按 manifest non-goal 不改；其 status 陈旧问题记入 `missions/WORK-INDEX.md`。
- `docs/assets/architecture.svg`：图中仍是三工作线（Steward 不是工作线），无需改。
- 本文件与 `flow/`、`evidence/` 均不入包（`missions/` 在 `.gitignore` 与 npm `files` 之外）。
