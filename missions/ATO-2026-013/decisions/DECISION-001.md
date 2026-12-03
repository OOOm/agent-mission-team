# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-013
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: `validate.yml` 的 `on.push` 加 `branches: [main]`；`pull_request` 不动；同步 DELIVERY-PROFILE 触发事实与批量计划。
Why: 011 的「分支攒修复」前提是分支 push 不跑 CI；本仓库不满足，画像已记录双跑。收窄后：分支 push 0 次、PR 1 次、合并 main 1 次。
Alternatives:
1. 保持全分支 push：每次 PR push 双跑，正是要消除的成本。
2. 加 paths 过滤：单 job 约 2 秒，收益不足，且会漏掉 docs 校验（docs 也在 check 范围内）。
Tradeoffs: 分支上的「裸 push」不再有 CI 反馈；需要在开 PR 前本地跑 check_package（协议已要求）。
Affected paths: .github/workflows/validate.yml、DELIVERY-PROFILE.md。
Tests: check_package；push 后观察 run 数。
Owner actions: 人类 Owner 在会话内批准「12 都可以」；ORCH-01 记录。
```
