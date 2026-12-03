# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-008
Issue: N/A
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 按 IMPLEMENTATION-PACKET-001 补 hiring 用户文档：README/README.en 各一节；playbook TOC + §14 消歧注 + §16（id=hiring，含对照表与边界）；FAQ Q12；locale 两句；CHANGELOG 0.5.0 一句改写；index/quickstart 不改并记 residual。另按事实修正一处措辞：hire 不是「默认只读」，而是「默认不写；architect/dba 恒只读，ui 只能在 write_allowlist 内声明写」。
Why: 0.5.0 已把 hiring 作为 headline 发布，但用户文档零命中（README/FAQ/index 均无）；DISC 简报与 REV 事实审计一致；VERIFY-PLAN-001 Result=APPROVE、May implementation start=yes；人类 Owner 批准完整范围。
Alternatives:
1. 只写 README + FAQ：playbook 仍无契约与对照，用户无法判断与 Sub-Agent 的区别；不采用。
2. 改 docs/index.html 加卡片：入口页结构改动大、收益低于 README/playbook；本轮不改。
3. 改 §14 的 developer_subagents 示例：属于 schema 与既有文档不一致，超出本轮范围；只加消歧注。
Tradeoffs / risks: 纯文档改动，无行为变更；主要风险是「hire 默认只读」被写成事实（ui 可声明写），已在实现指令中纠正；docs/ 全量入包，main 下未跟踪的 docs/intro.html 不得提交；missions/ 被 gitignore，DOC-SYNC 摘要需进推送说明。
Affected paths: README.md；README.en.md；docs/playbook.html；docs/faq.md；locale/en.json；locale/zh.json；CHANGELOG.md。
Tests: VERIFY-PLAN-001 命令 + 人工 4 问；DOC-SYNC-001 三方签署。
Target release: 0.5.x 文档更新，不改版本号。
Owner actions: 人类 Owner 2026-12-02 批准「按完整范围补」；DECISION 由 ORCH-01 记录。
```
