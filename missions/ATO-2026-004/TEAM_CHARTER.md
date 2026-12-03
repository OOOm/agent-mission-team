# Team Charter

## Team

- Team: ATO-2026-004 文档产品化
- Mission: 把仓库文档从安装说明书升级为产品落地页；所有对外主张可指回仓库证据。
- Owner-Agent: ORCH-01
- Review: REV-01
- Parent Developer: DEV-01
- Discovery: DISC-01
- Developer Sub-Agent: DEV-01-SUB-1（DEV-01-A）

## Mission and boundaries

- Mission: ATO-2026-004
- Owned paths: `README.md`、`README.en.md`、`docs/`、`locale/`、`CONTRIBUTING.md`、`SECURITY.md`、`CHANGELOG.md`、`research/`
- Shared interfaces: README 必须保留的 CI 字符串（tarball 名与两条 npx 命令）；`docs/playbook.html` 的锚点 id；`locale/*.json` 的 `meta.title` / `meta.description` 字段
- Out of scope: `skills/`、`agents/`、`bin/`、`scripts/`、`package.json`、`cordis.patch.yml`、`paths.cjs`、`.codebuddy-plugin/`、`.github/`、`missions/`
- Stop conditions: 需要改 `SKILL.md` 语义、validator、版本号或 GitHub 仓库设置以外的权限；或发现必须造假才能成立的文案

## Responsibilities

- Discovery output: `DOCS-BRIEF.md`（定位、受众、信息架构、语气禁区、术语）
- Review output: `FACTS-AUDIT-001.md`（主张-证据表、CI 约束、风险）、`IMPLEMENTATION-PACKET-001.md`（文件级规格）、`VERIFY-PLAN-001.md`（验收命令与人工检查项）
- Delivery output: `README.md`、`README.en.md`、`docs/quickstart.md`、`docs/faq.md`、`docs/index.html`、`docs/assets/*.svg`、`docs/.nojekyll`、`locale/*.json`、`CONTRIBUTING.md`、`SECURITY.md`、`CHANGELOG.md`、`research/` 归位；证据写入 `EVIDENCE-001.md`

## Communication

- Durable bus: Git 分支 `mission/ATO-2026-004-docs` + worktree `.worktrees/ATO-2026-004`，Mission 工件在本地 `missions/ATO-2026-004/`（该目录被 gitignore）
- Owner-Agent routes cross-team context
- Sub-Agents report only to Parent Developer
- Escalation target: ORCH-01 → Human Owner

## Quality

- Required review: Packet 批准（闸门 2）与 push 前 diff 复核
- Required CI: `python3 scripts/check_package.py` + `npm pack --dry-run`
- Post-merge verification: main 上重跑校验；Pages 启用后验证 `docs/index.html` 与 `docs/playbook.html` 在线可访问
- WIP limits: 1 个交付任务；同一文件同一时间只有一个写者

## Developer Sub-Agents

- Approved roles: DEV-01-A（仅 `docs/assets/*.svg`；README.en.md 已改由 DEV-01 负责）
- Maximum concurrency: 3
- Maximum recursion depth: 1
- Workspace isolation: 同一 mission worktree；按文件切分，DEV-01-A 只写 `docs/assets/*.svg`，DEV-01 写其余文档含 `README.en.md`
- File ownership rules: DEV-01-A 只写 `docs/assets/*.svg` 且不改其内容语义以外的文件；DEV-01 不编辑该 SVG；Sub-Agent 不 push、不开 PR
