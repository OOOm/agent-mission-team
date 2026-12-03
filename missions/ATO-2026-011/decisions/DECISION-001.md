# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-011
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 在 git-workflow 增加「Batching and CI budget」；Steward 的 flow guard、提示词与 agent 文件加「分支攒修复、PR 只开一次」；FLOW_REVIEW 增 `CI runs (MR/PR / main)`；playbook §17.5、README(.en)、CHANGELOG 同步。
Why: 用户复盘出的真实成本：PR 早开 + 每修一个 finding 推一次 = 每次都跑全量 CI；concurrency 只取消旧 run，不阻止新 run。这是流程顺序问题，不是 CI 配置问题；放在 Steward 的 flow guard 里最省，因为它本来就在管「一次评审请求值多少流水线」。
Alternatives:
1. 直接改 CI 为路径感知：对那个仓库有价值；本仓库 check_package 约 2 秒，收益接近 0，且会多一套维护面。不做，写成通用建议。
2. 新增 manifest 字段 `ci_budget`：无法事后校验，只会变成填表；不做。
3. 只写进 README：执行时看不到，且 Steward 提示词缺这条；不做。
Tradeoffs: 规则靠 Steward 与 Review 自觉执行；未记录 CI 次数时无机器告警。
Affected paths: git-workflow.md、operating-model.md、agent-prompts.md、FLOW_REVIEW.md、mission-steward.md、SKILL.md、README(.en)、playbook.html、CHANGELOG.md。
Tests: check_package + test_validate_mission + playbook 锚点。
Target release: 0.6.0（未打 tag，直接并入）。
Owner actions: 人类 Owner 在会话内给出复盘并要求「完善」；ORCH-01 记录。
```
