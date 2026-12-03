# Team Charter

## Team

- Team: ATO-2026-010 Flow Steward
- Mission: 给 Mission Team 增加常驻流程管家，先查重、再执行、收尾复盘
- Owner-Agent: ORCH-01
- Steward: FLOW-01（常驻，只读，向 Owner-Agent 汇报）
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: 无

## Mission and boundaries

- Mission: ATO-2026-010
- Owned paths: `skills/agent-mission-team/{SKILL.md,references/*,scripts/*,assets/*}`、`agents/`、`scripts/check_package.py`、`README.md`、`README.en.md`、`CONTRIBUTING.md`、`CHANGELOG.md`、`package.json`、`.codebuddy-plugin/`、`docs/{playbook.html,faq.md,quickstart.md,index.html,releasing.md}`、`locale/`
- Shared interfaces: `check_package.py` 的 agent 集合与 README/playbook 字符串校验；`mission.schema.json` 与 validator 的字段契约；init 生成的 Mission 结构
- Out of scope: `bin/`、`cordis.patch.yml`、`paths.cjs`、`icon.svg`、`.github/`、`research/`、历史 Mission 目录
- Stop conditions: 需要运行时调度器、需要流程管家拥有审批/写码权限、需要改历史 Mission 记录、需要 push 才能完成

## Responsibilities

- Discovery output: 角色定位与用户可见表述的取舍（去重 vs 审批、常驻 vs 额外 Agent），`discovery/` 内简报
- Review output: `IMPLEMENTATION-PACKET-001.md`（文件级规格）、`VERIFY-PLAN-001.md`、`REVIEW-001.md`
- Delivery output: 协议、schema/validator、模板、Agent、文档改动，`EVIDENCE-001.md`、`DOC-SYNC-001.md`
- Steward output: `flow/DEDUP-CHECK-001.md`（开工前）、`flow/FLOW-REVIEW-001.md`（收尾）、`missions/WORK-INDEX.md` 的维护约定

## Communication

- Durable bus: 本地 worktree（main 工作区）+ `missions/ATO-2026-010/`（gitignored，不入包）
- Owner-Agent routes cross-team context
- 本 Mission 无 Sub-Agent；DISC/REV/DEV/FLOW 均只向 ORCH-01 汇报
- Escalation target: ORCH-01 → Human Owner

## Quality

- Required review: Packet + VERIFY-PLAN 批准；提交前 diff 与 DOC-SYNC 复核
- Required CI: `python3 scripts/check_package.py`、`test_validate_mission.py`、`npm pack --dry-run`
- Post-merge verification: main 上复跑三条命令；确认 5 个 agent 与 playbook §17 锚点
- WIP limits: Ready ≤3、Delivery ≤2、Review ≤2；同一文件一个写者（本 Mission 写者只有 DEV-01）
- Doc sync owner: DISC-01 出矩阵，DEV-01 签署，REV-01 反查，ORCH-01 记录
- Doc impact matrix: `missions/ATO-2026-010/evidence/DOC-SYNC-001.md`

## Developer Sub-Agents

- Approved roles: 无
- Maximum concurrency: 3（含 Discovery / Review / Steward）
- Maximum recursion depth: 0
- Workspace isolation: 无 Sub-Agent；在主工作区顺序执行
- File ownership rules: DEV-01 独占全部改动；DISC/REV/FLOW 只写 Mission 目录
