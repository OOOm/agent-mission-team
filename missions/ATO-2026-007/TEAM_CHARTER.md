# Team Charter

## Team

- Team: ATO-2026-007 DOC-SYNC
- Mission: 在合并到 main 之前加入「产品经理 + 开发者」文档同步闸门
- Owner-Agent: ORCH-01
- Discovery: DISC-01（产品经理线）
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: 无

## Mission and boundaries

- Mission: ATO-2026-007
- Owned paths: `skills/agent-mission-team/SKILL.md`、`references/{doc-sync,agent-prompts,git-workflow,operating-model,mission-reference}.md`、`assets/templates/{DOC_SYNC,VERIFY_PLAN,EVIDENCE,TEAM_CHARTER}.md`、`agents/`、`docs/{playbook.html,faq.md}`、`README.md`、`README.en.md`、`CONTRIBUTING.md`、`CHANGELOG.md`
- Shared interfaces: `check_package.py` 的 README 字符串校验、playbook 锚点校验、packed 清单；`mission.schema.json` 与 validator（禁改）
- Out of scope: `bin/`、`package.json`、`scripts/`、`.github/`、`locale/`、`mission.schema.json`、`skills/.../scripts/`
- Stop conditions: 需要改 schema/validator、需要新增运行时或 CI 检查、需要新 Team Manifest 角色字段、与 hiring 协议冲突无法兼容

## Responsibilities

- Discovery output: `DOC-SYNC-BRIEF.md`（定位、角色、触发条件、矩阵分类、失败模式、文案草稿）
- Review output: `PROTOCOL-AUDIT-001.md`（落点与约束）、`IMPLEMENTATION-PACKET-001.md`（文件级规格）、`VERIFY-PLAN-001.md`、`REVIEW-001.md`
- Delivery output: 协议与文档改动、`EVIDENCE-001.md`、`DOC-SYNC-001.md`（dogfood）

## Communication

- Durable bus: 分支 `mission/ATO-2026-007/doc-sync` + worktree `.worktrees/ATO-2026-007`；Mission 工件在 `missions/ATO-2026-007/`（gitignored）
- Owner-Agent routes cross-team context
- 本 Mission 无 Sub-Agent；DISC/REV/DEV 均只向 ORCH-01 汇报
- Escalation target: ORCH-01 → Human Owner

## Quality

- Required review: Packet 批准（闸门 2）、push 前 diff 与 DOC-SYNC 复核
- Required CI: `python3 scripts/check_package.py` + `npm pack --dry-run`
- Post-merge verification: main 上复跑校验；检查 README/playbook 渲染与锚点
- WIP limits: 1 个交付任务；同一文件一个写者

## Developer Sub-Agents

- Approved roles: 无
- Maximum concurrency: 3（含 Discovery/Review）
- Maximum recursion depth: 0
- Workspace isolation: 单 mission worktree
- File ownership rules: DEV-01 独占 worktree 内全部改动；Discovery/Review 只写 Mission 目录
