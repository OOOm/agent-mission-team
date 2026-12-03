# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-007
Issue: N/A（本地 Mission；人类 Owner 批准直接 push main）
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 按 IMPLEMENTATION-PACKET-001 落地 DOC-SYNC：新增 references/doc-sync.md 与 templates/DOC_SYNC.md；在 SKILL.md（边界 + Workflow 新第 8 步）、operating-model（合并授权句 + Integrate + Fast 分档）、git-workflow（事件词表 + required links + merge conditions 7 条）、agent-prompts（Review/Parent Developer）、4 个 agents、VERIFY_PLAN/EVIDENCE/TEAM_CHARTER 模板、playbook（TOC + §15 + INTEGRATE 卡 + 硬门禁 + 事件词表 + §09 Fast 行）、README/README.en（硬约束两条→三条 + 工作方式段）、CONTRIBUTING（规则 2 + 文档纪律第 7 条）、CHANGELOG（DOC-SYNC、hiring 一行、合并重复 Changed）、docs/faq.md（Q11）落地；本 Mission 自己写 DOC-SYNC-001 作为 dogfood。
Why: DISC-01 简报与 REV-01 协议审计一致；Packet 逐文件给到插入位置与可复制文字；VERIFY-PLAN Result=APPROVE、May implementation start=yes；人类 Owner 已批准范围、纯协议闸门、直接 push。
Alternatives:
1. 加启发式脚本/CI 检查：推断文档影响不可靠，且要动 scripts/ 与 CI；不采用。
2. 加 manifest 字段 docs_sync_required：schema additionalProperties=false 会拒绝，且扩大改动面；不采用。
3. 新增「产品经理」agent 文件：check_package.py 的 agent 名是关闭集合（4 个），CI 直接红；不采用。
4. 本 Mission 顺手补 0be8ce4 的 hiring 对外文档：用户可见缺口应独立立项；本 Mission 只补 CHANGELOG 一行事实并记 known gap（ATO-2026-008）。
Tradeoffs / risks: 纯协议闸门靠 Review 与签署，没有机器强制；矩阵可能形式化（防线：Review 抽 diff 行、不许「无影响」）；A0/小改需分档否则变成填表（已写 Fast 与 ≤2 文件退化）；Specialist 不进签署链，hire 交付物由接收人并入矩阵。
Affected paths: skills/agent-mission-team/SKILL.md；references/{doc-sync,agent-prompts,git-workflow,operating-model}.md；assets/templates/{DOC_SYNC,VERIFY_PLAN,EVIDENCE,TEAM_CHARTER}.md；agents/mission-{owner,developer,reviewer,subagent}.md；docs/playbook.html；docs/faq.md；README.md；README.en.md；CONTRIBUTING.md；CHANGELOG.md。
Tests: VERIFY-PLAN-001 §2 命令 + §3 人工项；dogfood 矩阵 DOC-SYNC-001。
Target release: 0.4.x 协议更新，不改版本号。
Owner actions: 人类 Owner 2026-12-02 批准团队/locale/A1/范围、纯协议闸门、直接 push；DECISION 由 ORCH-01 记录。
```
