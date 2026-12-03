# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-012
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 新增 `references/delivery-loop.md` 与 `assets/templates/DELIVERY_PROFILE.md`；Steward 在 Intake 先读仓库根 `DELIVERY-PROFILE.md`，缺失即补、未知标 `unverified`；SKILL 预检/workflow、operating-model、Steward 提示词与 agent 文件、FLOW_REVIEW（expected/actual）接线；playbook §17.6、README(.en)、CONTRIBUTING、CHANGELOG 同步；本仓库根写入真实画像作为 dogfood。
Why: 011 的规则默认「分支 push 不烧 CI」，但这次踩坑说明没人知道触发条件；只写规则不提供事实来源，规则换仓库就失效。6 个事实是决策相关的最小集：触发、成本、必需检查、进主干、发布、路径。画像只记一次、仓库级共享、随代码版本化，正好符合「一个文件一个写者」「防止重复摸底」。
Alternatives:
1. 写进 manifest 的 `flow`：每个 Mission 抄一遍，且随 Mission 消失；不采用。
2. 用脚本解析 workflow `on:` 自动生成：YAML 解析无依赖不可靠，且「必需检查/发布方式」仍要人读；规则写成静态读法即可。
3. 只写进 README：执行时 Steward 不会读；不采用。
Tradeoffs: 画像会过期，靠「同一改动更新」与 FLOW-REVIEW 对照兜底；未核实的项标 `unverified`，不假装知道。
Affected paths: delivery-loop.md、DELIVERY_PROFILE.md、SKILL.md、operating-model.md、agent-prompts.md、FLOW_REVIEW.md、mission-steward.md、README(.en)、playbook.html、CONTRIBUTING.md、CHANGELOG.md、根 DELIVERY-PROFILE.md。
Tests: check_package、单测、playbook 锚点。
Target release: 0.6.0（未打 tag）。
Owner actions: 人类 Owner 在会话内同意「可以」；ORCH-01 记录。
```
