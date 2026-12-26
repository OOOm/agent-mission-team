# 内部分析（不对外）

本目录是内部研究与规划材料，**不进 npm 包、不被 GitHub Pages 托管、不被 README 或 docs/ 对外链接**；内容可能含未验证假设，请勿作为产品承诺引用。

- `agent-team-os-assessment.md`：对一套外部工作模型的借鉴评估与取舍记录。
- `agent-team-os-plan.html`：基于该评估的落地规划草案。
- `mission-team-single-agent-optimization.md`：2026-12-26 的单 Agent 化优化方案草案（默认单主循环 + 只按上下文隔离开子 Agent，评测驱动迁移）。
- `v0.8-implementation-plan.md`：待评审的 v0.8 实施计划（单 Agent + Loop 交付：交付合同、Loop 播报、Delegation Gate、模板/校验器/文档拆解）。
- `learning-path-agent-skills.md`：Agent Skill 开发学习路线（一手资料 + 自测方法）。

两份文件保留原始文件名与内部互引，内容不随对外文档口径变化而调整。对外表述以 `README.md`、`docs/playbook.html` 与 `docs/` 站点为准；若某一结论后来被采纳为对外事实，应先补证据，再写进 `docs/`，不要直接引用本目录。
- `p7-pilot-results.md`：P7 小样本试点（3 用例 × v0.8 / v0.7 / 无 Skill 的首回复对照，n=1）。
- `p7-full-results.md`：P7 全量首回复对照（10 用例 × v0.8 / v0.7 / 无 Skill，每组 n=1）。
- `issue-first-memory-protocol.md`：v0.9 Issue-first 记忆协议设计（GitHub/GitLab Issue 作主存；本地回退）。
- `team-skill-observation-log-2026-12-26.md`：v0.9.1 Team Skill 在 agent-auto-test 的真实使用观察（Mission 023 全流程 + 问题清单；续记 Mission 024）。
- `loop-expected-minutes-plan.md`：小计划——每个 Loop 的预期执行时间做成可设置项，默认 5 分钟（execution.default_loop_minutes + LOOP-LOG 预计列）。
- `team-skill-evaluation-2026-12-26.md`：v0.9.1 下午场实测评估（5 个 Mission；发现 LOOP-LOG 滞后、check_delivery 未执行等；v0.9.2 优化依据）。
