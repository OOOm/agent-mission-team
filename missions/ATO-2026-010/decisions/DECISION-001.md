# Decision DECISION-001

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-010
Issue: N/A（本地 Mission；人类 Owner 批准实施后直接提交 main）
Decision: ACCEPT
Decision-ID: DECISION-001
Proposed approach: 在 Mission Team 增加常驻角色 Flow Steward（FLOW-01），只做四件事：Intake 去重普查、执行期 WIP/单一写者守卫、卡点与关键路径裁剪、收尾流程复盘；机器侧新增可选 `team_manifest.steward` 与 `flow`（dedup_check/work_index/wip），新增 DEDUP_CHECK / FLOW_REVIEW / WORK_INDEX 三个模板，init 默认生成，validator/schema/单测跟进；CodeBuddy 增加第 5 个 agent `mission-steward.md`；SKILL、operating-model、agent-prompts、mission-reference、playbook §17、README、FAQ、locale、CHANGELOG 同步，版本 0.6.0。
Why: 仓库已有 9 个 Mission，但没有角色负责「这件事是不是已经做过」「是不是有人在重复做」「卡在哪里该砍」。WIP 只是文字建议，DOC-SYNC 只覆盖文档是否跟着 diff 改。Steward 把去重变成 Intake 的一次性检查、把返工变成收尾的一条复盘，是最小改动下唯一能同时覆盖「去重」和「提速」的位置。它是角色不是第 4 条工作线：只读、不批、不写码、不合并。
Alternatives:
1. 把去重并进 Owner-Agent 职责：Owner 同时是「批准者」和「查重者」，自己批自己，且 Owner 已经承担范围与路由；不采用。
2. 把 Steward 做成第 4 条工作线（与 Discovery/Review/Delivery 并列）：会让 8 阶段变 9 阶段、签署链变长，且它没有交付物；不采用。
3. 只写提示词、不加 manifest 字段与模板：无法在 Authorize 前形成可校验的闸门，去重结论容易口头化；不采用。
4. 把 steward 设为 manifest 必填：会让 001–009 的历史 manifest 全部失效，违背 assignments/hiring 已确立的「可选字段、旧记录仍有效」模式；改为可选 + 声明后必须带 flow。
5. 保留 CodeBuddy 4 个 agent、Steward 只存在于 SKILL 提示词：CodeBuddy 用户无法直接调用该角色，`/agents` 里看不到；本 Mission 显式把关闭集合从 4 改为 5，并记录这是对 ATO-2026-007 备选 3 的定向推翻。
Tradeoffs / risks: 角色可能退化成第二种填表——已用三条硬约束对冲（A0/Fast 一行结论；结论 merge/drop 由 Owner 决策；Steward 不产出催进度消息）。去重质量依赖 WORK-INDEX 与 Git 历史，索引过期会漏查——约定收尾必须更新索引，漏更新在 FLOW-REVIEW 里记为缺陷。新增 1 个 agent 文件会改变 CodeBuddy 关闭集合，已同步 check_package 与全部「4 个」表述。机器闸门只校验结构（路径形态），不校验文件是否存在，与既有 validator 一致。
Affected paths: skills/agent-mission-team/{SKILL.md,references/{operating-model,agent-prompts,mission-reference,git-workflow}.md,references/mission.schema.json,scripts/{init_mission,validate_mission,test_validate_mission}.py,assets/templates/*,assets/examples/minimal-mission.json}；agents/mission-steward.md；scripts/check_package.py；README.md；README.en.md；CONTRIBUTING.md；CHANGELOG.md；package.json；.codebuddy-plugin/{plugin,marketplace}.json；docs/{playbook.html,faq.md,quickstart.md,index.html,releasing.md}；locale/{en,zh}.json。
Tests: `python3 scripts/check_package.py`；`python3 skills/agent-mission-team/scripts/test_validate_mission.py`；`npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run`；`python3 skills/agent-mission-team/scripts/validate_mission.py missions/ATO-2026-010/mission.json`。
Target release: 0.6.0（不发布 npm，不 push，除非人类 Owner 另行确认）。
Owner actions: 人类 Owner 2026-12-03 批准团队、locale、A1、范围与「实施后直接提交 main」；DECISION 由 ORCH-01 记录。
```

## 角色契约（本 Mission 的唯一解释源）

| 维度 | Flow Steward |
|---|---|
| 归属 | 每个 Mission 常驻；不是 hire，不进 `hires[]`；不是 Developer Sub-Agent，不占递归预算 |
| 汇报 | 只向 Owner-Agent 汇报（`owner-agent-hub`） |
| 可写 | 无代码、无用户文档；只产出 `flow/` 前缀的流程记录（由 Owner/Developer 落盘） |
| 决策权 | 去重结论（new/reuse/extend/merge/drop）、WIP 与单写者守卫、卡点上报；**没有**批准权 |
| 闸门 | 有 steward 的 Mission，`Authorize` 前必须有 `flow.dedup_check`；Close 前必须有 `FLOW-REVIEW` |
| 明确不做 | 审批 DECISION/VERIFY-PLAN、填 DOC-SYNC 行、改 scope、spawn/hire、合并或 push |
