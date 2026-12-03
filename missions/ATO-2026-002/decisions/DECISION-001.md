# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-002
Issue: N/A（本地实现 Mission，无远端 Issue）
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 按 Implementation Packet 001 实现可选顶层字段 assignments：7 个文件（schema、validator、example、mission-reference、SKILL.md、ASSIGNMENT 模板、unittest）。validator 要求显式 mode；owner 可省略，出现则校验为 team_manifest 内已批准 ID；不检查 Skill 是否存在。
Why: 用户已批准 `docs/agent-team-os-plan.html` 的协议层切片；Packet 的规则、错误文案、测试矩阵与计划一致。显式 mode 与计划中「缺 mode 判 ERROR」一致，且审计工件不应静默降级。
Alternatives:
1. mode 缺省按 read（更宽松）——与负向矩阵冲突，漏写/拼错会静默通过；不采用。
2. 增加运行时权限执行——超出 A1 与仓库边界；不采用。
3. 暂缓实现——用户已明确要求实现；不采用。
Tradeoffs / risks: assignments 只是声明，不等于授权（Packet R3，高）；schema 的 pattern/maxItems 对 check_package.py 的极简校验器无效，validator 是权威（R4）；owner 非法/空数组/21 任务/显式 null 仅由手动探针覆盖（R5）。
Affected paths: skills/agent-mission-team/references/mission.schema.json；scripts/validate_mission.py；assets/examples/minimal-mission.json；references/mission-reference.md；SKILL.md；assets/templates/ASSIGNMENT.md；scripts/test_validate_mission.py（新增）。
Tests: C1 unittest（Ran 9 tests）；C2 示例校验；C3 旧 Manifest 兼容；C4 check_package.py；C5 owner 探针；C6 集合边界探针；C7 diff 范围。
Target release: 0.4.x（未发布，随下一次打包）。
Owner actions: 用户于 2026-12-02 批准（"可以 实现吧"）；DECISION 由 ORCH-01 记录。
```
