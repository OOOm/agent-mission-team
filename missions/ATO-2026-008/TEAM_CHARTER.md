# Team Charter

## Team

- Team: ATO-2026-008 hiring 用户文档
- Mission: 0.5.0 已发布 hiring，补齐对外文档并用 DOC-SYNC 留证
- Owner-Agent: ORCH-01
- Discovery: DISC-01（产品经理线）
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: 无

## Mission and boundaries

- Mission: ATO-2026-008
- Owned paths: `README.md`、`README.en.md`、`docs/playbook.html`、`docs/faq.md`、`locale/en.json`、`locale/zh.json`、`CHANGELOG.md`
- Shared interfaces: playbook TOC 与 `#hiring` 锚点成对；README tarball 名与两条 npx 字符串；locale `meta.title/description` 非空
- Out of scope: `skills/`、`agents/`、`scripts/`、`package.json`、`.github/`、`docs/index.html`、`docs/quickstart.md`
- Stop conditions: 需要改 hiring 协议/schema、需要新增页面、需要改版本号

## Responsibilities

- Discovery output: `HIRING-DOCS-BRIEF.md`
- Review output: `HIRING-FACTS-001.md`、`IMPLEMENTATION-PACKET-001.md`、`VERIFY-PLAN-001.md`、`REVIEW-001.md`
- Delivery output: 文档改动、`EVIDENCE-001.md`、`DOC-SYNC-001.md`

## Communication

- Durable bus: 分支 `mission/ATO-2026-008/hiring-docs` + worktree `.worktrees/ATO-2026-008`
- 无 Sub-Agent；所有角色只向 ORCH-01 汇报
- Escalation: ORCH-01 → Human Owner

## Quality

- Required review: Packet 批准、push 前 diff 与 DOC-SYNC 复核
- Required CI: `check_package.py` + `npm pack --dry-run`
- Post-merge: main 复跑校验；Pages 重建后检查 §16 在线可访问
- WIP: 1 个交付任务；单文件单写者

## Developer Sub-Agents

- Approved roles: 无
- Maximum concurrency: 3
- Maximum recursion depth: 0
- Workspace isolation: 单 mission worktree
- File ownership: DEV-01 独占 worktree 改动
