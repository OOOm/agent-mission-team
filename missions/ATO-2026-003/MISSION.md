# Mission ATO-2026-003

## Objective

在一次性仓库中执行 3 个独立任务的串行与并行对照实验，产出 5 轮有效数据、中位加速比与方法说明；不改产品代码。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: research
- Risk: low
- Autonomy: A0

## Language and time

- User language: zh-CN
- Git artifact language: zh-CN
- Code comments: match-file
- Protocol tokens: en
- Timezone: Asia/Shanghai
- Date format: ISO-8601

## Scope

### Allowed paths

- .bench/
- missions/ATO-2026-003/

### Forbidden paths and actions

- skills/
- docs/
- bin/
- package.json
- README.md
- .github/

### Non-goals

- 不改本仓库产品代码或文档
- 不对外承诺 45s 或固定加速倍数
- 不测试主强+子快的模型分层（本环境只有 deepseek-flash）
- 不 push 基准产物到远端

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-01
- Review: REV-04
- Parent Developer: DEV-03
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- 5 轮正式数据（另有 1 轮预热丢弃），每轮 A/B 交替
- 每轮 3 个任务全部正确，测试通过；错误轮次不计入中位数
- 产出原始 CSV 与报告，注明模型、effort、环境与局限
- 本仓库 git diff 为空（.bench/ 不入库）

## Approval

Status: pending user confirmation.

Implementation and Agent spawning must not start until the user confirms:

1. the complete team configuration;
2. language preferences and timezone;
3. autonomy and approval boundaries;
4. allowed and forbidden scope.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; `.bench/ato-bench` baseline |
| 2026-12-02 | ORCH-01 | 1 warmup pair discarded; 5 formal pairs completed |
| 2026-12-02 | ORCH-01 | 10/10 runs correct, 0 merge conflicts |
| 2026-12-02 | ORCH-01 | Report `reports/BENCHMARK-001.md`; mission closed |

## Result

- Wall-clock median: serial 30.83s vs parallel 24.36s → 1.27×
- Agent active median: 20.97s vs 11.18s → 1.88×
- Conclusion: parallel compresses agent time, but fixed overhead caps wall-clock gain on small tasks; 4× is impossible with 3 tasks.
