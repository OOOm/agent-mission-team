# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-004
Issue: N/A（本地 Mission，无远端 Issue；人类 Owner 批准直接 push main）
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 按 IMPLEMENTATION-PACKET-001 实现：README 落地页化；新增 docs/index.html、docs/quickstart.md、docs/faq.md、docs/releasing.md、docs/assets/architecture.svg、docs/.nojekyll；playbook 删除 Q05 附录并去掉「任意/平台无关」过度表述；locale 统一三条工作线；CONTRIBUTING/SECURITY/CHANGELOG 补齐；docs/agent-team-os-* 归位 research/；push 后由 Owner 以 main:/docs 启用 Pages。
Why: DISC-01 简报与 REV-01 事实审计口径一致；Packet 每条主张可指回证据；VERIFY-PLAN-001 Result=APPROVE、May implementation start=yes；人类 Owner 已批准团队、locale、A0、D1–D9 与 D10。
Alternatives:
1. 只改 README：playbook 死链与 Q05 仍在，Pages 无首页；不采用。
2. 给 docs/ 加打包白名单：命中 package.json 禁区；不采用。
3. 暂缓实现：用户已明确要求；不采用。
Tradeoffs / risks: README.en.md 被 npm 强制收录（保留文件名，接受随包分发）；CodeBuddy 2.188.1 只有提交 19c8c9b 说明作为证据，本机不可复现；platform-adapters.md 措辞本轮不动，记为残余不一致；Pages 启用是仓库设置变更，人类 Owner 已在本会话批准。
Affected paths: README.md；README.en.md；docs/quickstart.md；docs/faq.md；docs/releasing.md；docs/index.html；docs/assets/architecture.svg；docs/.nojekyll；docs/playbook.html；locale/en.json；locale/zh.json；CONTRIBUTING.md；SECURITY.md；CHANGELOG.md；research/（移动）。
Tests: VERIFY-PLAN-001 §2 自动命令 + §3 人工 M1–M12。
Target release: 0.4.x 文档更新，不改版本号。
Owner actions: 人类 Owner 2026-12-02 批准团队/locale/A0/D1–D9 与 D10、直接 push main；DECISION 由 ORCH-01 记录。
```
