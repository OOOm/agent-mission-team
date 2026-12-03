# DOC-SYNC DOC-SYNC-001（Fast Lane，一行摘要）

```text
[TEAM=ATO-2026-011][TYPE=DOC-SYNC]
Mission: ATO-2026-011
Base -> Head: e12e9af -> 42964b5
Tier: one-line（A0 docs-only；10 文件全部是协议/文档/提示词）
Summary: 「评审请求一次到位」写入 git-workflow 与 Steward 流程守卫，CI 次数进入 FLOW-REVIEW；未改 CI、schema、validator。
```

| Doc | Triggering diff | Action | Evidence |
|---|---|---|---|
| `references/git-workflow.md` | 新增 `## Batching and CI budget`（:102） | added | 同文件 :102-110 |
| `references/operating-model.md` | Flow guard 句 + 指标「CI runs per Mission」 | changed | :88, :121 |
| `references/agent-prompts.md` | Steward 提示词加 batch 句 | changed | :24 |
| `assets/templates/FLOW_REVIEW.md` | 头部 `CI runs (MR/PR / main)` + 规则 | changed | :12, :44 |
| `agents/mission-steward.md` | flow guard 加一条 | changed | :19 |
| `SKILL.md` | Steward 核心模型一句 | changed | :30 |
| `README.md` / `README.en.md` | Steward 段加「评审请求一次到位」 | changed | README:78-84 |
| `docs/playbook.html` | §17.5 | added | :691-706 |
| `CHANGELOG.md` | 0.6.0 Added 一条 | changed | :8 |

```text
Signed (PM / Discovery): 1-line — 2026-12-03
Signed (DEV): 1-line — 2026-12-03
Reviewed (REV): sampled git-workflow:102, playbook:691, FLOW_REVIEW:12 — 2026-12-03
Owner-Agent: recorded — 2026-12-03
```

## Not covered

- `.github/workflows/validate.yml`：本仓库 `check_package` 约 2 秒，路径感知收益接近 0；规则只作为通用建议写入。
- 历史 Mission 的 FLOW-REVIEW：不回填 CI 次数（旧记录不改）。
