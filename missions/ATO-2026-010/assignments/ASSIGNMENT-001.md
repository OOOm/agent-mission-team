# Assignment ASSIGNMENT-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=ASSIGN]
Mission: ATO-2026-010
Task: TASK-001
Owner: DEV-01
Skills: skills/agent-mission-team (read)
```

## 目标

按 `reviews/IMPLEMENTATION-PACKET-001.md` 落地常驻 Flow Steward：schema、validator、单测、init、模板、协议文档、CodeBuddy agent、用户文档与版本号。

## 允许写

`mission.json:11-36` allowed_paths 内全部路径；主工作区单写者（DEV-01）。

## 禁止

- 改 `cordis.patch.yml`、`paths.cjs`、`icon.svg`、`.github/`、`research/`、`docs/intro.html`、`bin/`
- 改 ATO-2026-001..009 历史记录
- 发布 npm、push、打 tag（等 Owner 单独确认）
- 把 Steward 写进 `hires[]` / `developer_subagents`

## 完成标准

`VERIFY-PLAN-001.md` 的 7 组命令全绿 + 6 条人工项；产物：`evidence/EVIDENCE-001.md`、`evidence/DOC-SYNC-001.md`、`flow/FLOW-REVIEW-001.md`。

## 停止条件

命中 `IMPLEMENTATION-PACKET-001.md` §5 任一条 → 回报 BLOCKED，不自行放宽契约。
