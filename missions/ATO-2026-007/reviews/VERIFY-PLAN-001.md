# Verify Plan — VERIFY-PLAN-001

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-007（DOC-SYNC 合并前文档同步闸门）
Issue: 本地 Mission，无远程 Issue（non_goal：不创建远程 Issue）
Decision reviewed: DECISION-001 / reviews/IMPLEMENTATION-PACKET-001.md（19 文件规格）
Result: APPROVE
Accepted: 见「Accepted」节 6 条
Required changes: 0 blocking；6 条非阻塞（见「Required changes」）
DOC-SYNC recorded: n/a（本文件签发于 Shape 阶段；合并前必须在 missions/ATO-2026-007/evidence/DOC-SYNC-001.md 记录）
Doc impact (matrix ref): missions/ATO-2026-007/evidence/DOC-SYNC-001.md
Acceptance tests: 见「验收命令」7 条 + 「人工项」6 条
May implementation start: yes
```

## Accepted

1. 落点与 Owner 裁定一致：DOC-SYNC 是 Integrate 子步骤、8 阶段不变、不新增 agent/manifest 字段/脚本/CI；PM = Discovery 工作线（`IMPLEMENTATION-PACKET-001.md` §2）。
2. 变更面 19 个文件（17 改 + 2 新增）均在 `mission.json:24-43` allowed_paths 内，且 `locale/`、`package.json`、`scripts/check_package.py`、`mission.schema.json`、`.codebuddy-plugin/`、`.github/` 零改动。
3. hiring 兼容：插入点固定在 `SKILL.md:50` 之后、`operating-model.md:69-78` 不改一字；hire 不进签署链。
4. 0be8ce4 hiring 文档缺口按裁定只记 known gap（指向 ATO-2026-008）+ CHANGELOG 一行事实，不在本 Mission 展开。
5. 分档（A0/Fast 一行；Shaped/Governed 全量；≤2 文件可退化 2–3 行）已写入 `doc-sync.md` §8 与 playbook §15。
6. `docs/quickstart.md`、`docs/index.html`、`locale/` 记为 residual，不纳入本次实现。

## Required changes（非阻塞，实现时逐条落）

1. `CHANGELOG.md` 合并 `:13` 与 `:18` 两个 `### Changed` 时必须保留 4 条 bullet 的原文与顺序，只合并标题。
2. `docs/faq.md` 新问题追加为 Q11（不重编号 Q9/Q10）；同时把「文档同步闸门」追加进 `README.md:146` 的 FAQ 话题清单。
3. `doc-sync.md` 与 `DOC_SYNC.md` 用英文字段名（与其余 reference/template 一致），矩阵行内容用 Mission 语言。
4. `SKILL.md` Workflow 变 10 项后，不要把任何文档里的「8 个阶段」改成 9/10（`README.md:60`、`README.en.md:62`、`docs/playbook.html:51`）。
5. playbook §15 的 `<section id="docsync">` 必须同时出现在 TOC（`:68` 之后），否则 `check_playbook` 失败。
6. 第 4.10–4.13 节 agent 正文新增句子不得写进 frontmatter。

## 验收命令

```bash
# 1 包校验（基线 0be8ce4 实测 exit 0 / 3.0s；本次实现后必须仍为 OK）
python3 scripts/check_package.py

# 2 打包（基线 44 files → 预期 46 = +references/doc-sync.md +assets/templates/DOC_SYNC.md）
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run

# 3 playbook 锚点（check_playbook 已覆盖全员；这条确认新增那条成对）
grep -c 'href="#docsync"' docs/playbook.html        # 期望 1
grep -c 'id="docsync"' docs/playbook.html           # 期望 1

# 4 DOC-SYNC token 覆盖（每个必改文件 ≥1，且 doc-sync.md/DOC_SYNC.md 存在）
grep -rc "DOC-SYNC" README.md README.en.md CONTRIBUTING.md CHANGELOG.md docs/faq.md \
  docs/playbook.html skills/agent-mission-team/SKILL.md \
  skills/agent-mission-team/references/{operating-model,git-workflow,agent-prompts,doc-sync}.md
ls skills/agent-mission-team/references/doc-sync.md skills/agent-mission-team/assets/templates/DOC_SYNC.md

# 5 中英一致（硬约束表述各 1 处、DOC-SYNC 提及各 ≥1）
grep -n "硬约束有三条" README.md                    # 期望 1 行
grep -n "Three hard constraints" README.en.md       # 期望 1 行
grep -c "DOC-SYNC" README.md README.en.md           # 两者都 ≥1

# 6 agent 数仍为 4（新增第 5 个即失败）
ls agents/*.md | wc -l                              # 期望 4

# 7 forbidden 路径零改动（输出必须为空）
git status --porcelain locale package.json cordis.patch.yml paths.cjs .codebuddy-plugin .github \
  icon.svg scripts/check_package.py skills/agent-mission-team/scripts \
  skills/agent-mission-team/references/mission.schema.json

# 8 CHANGELOG 结构（Unreleased 下 Added/Changed 各 1 次）
awk '/## \[Unreleased\]/,/## \[0.4.0\]/' CHANGELOG.md | grep -c '^### Changed'   # 期望 1
```

## 人工项（Review 必须亲眼看）

1. 反查抽样：从 `git diff --name-status main...HEAD` 抽 2 个文件，在 `DOC-SYNC-001.md` 里各有 1 行且能指到 `path:line`；至多 1 行「不改」，其理由可证伪。
2. `SKILL.md:47-50` 4 条 hire 边界仍连续，新边界在 `:50` 之后。
3. `operating-model.md` 生命周期仍是 8 条，第 7 条已含 DOC-SYNC，Specialist lane 段未被改动。
4. `git-workflow.md` Types 行含 `DOC-SYNC`，Merge conditions 由 6 条变 7 条且新条目在 `post-merge` 条之前。
5. 四处放行条件语义一致：`git-workflow.md:46-53`、`operating-model.md:44`、`docs/playbook.html:249`、`README.md:69` + `README.en.md:71`。
6. `docs/playbook.html` 仍自包含（无外部 CSS/JS/字体），§15 编号 15 与 TOC 一致，`<b>8</b><span>交付阶段</span>` 未被改。

## 停止条件（命中即 REVISE/REJECT）

- `agents/` 出现第 5 个 `.md`，或任何 agent frontmatter 新增字段 → REJECT。
- `mission.schema.json`、`validate_mission.py`、`scripts/check_package.py`、`locale/` 被改 → REJECT。
- 阶段计数「8」被改成 9/10，或 `README.md` 的 tarball 名 / 两条 npx 命令被改动 → REVISE。
- `CHANGELOG.md` 仍留两个 `### Changed` → REVISE。
- 矩阵出现空行、`无影响`、`下次统一改` → REVISE（`doc-sync.md` §6）。

## 备注

- `Result: APPROVE` 仅表示「实现可以开始」，不代表合并放行；合并前仍需 `evidence/DOC-SYNC-001.md` 的完整记录与 Owner-Agent 的 `DOC-SYNC` 标记。
- 本文件与 `IMPLEMENTATION-PACKET-001.md` 由同一位 Review 产出，合并批准权在 Owner-Agent，符合「不批准自己写的实现」边界。
