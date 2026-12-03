# Evidence

```text
[TEAM=][TYPE=EVIDENCE]
Mission: ATO-2026-003
Task: 3 任务串行 vs 并行基准
MR / PR: 无（一次性仓库，未 push）
Commit: 无产品代码改动；实验仓库 .bench/ato-bench 基线 fd30ae1
Tests: 5 轮 × 2 组，合并后全量测试全部 OK；0 冲突
Artifacts: reports/BENCHMARK-001.md；reports/results.csv
Residual risk: n=5；单机；同模型（deepseek-flash）；任务小；token 不可得
Scope deviation: 无；.bench/ 已加入 .git/info/exclude，不入库
```

## Method

- 一次性仓库：`.bench/ato-bench`（3 模块 + 3 测试，基线 3 tests）
- 串行：1 Agent 单 worktree 依次做 3 任务
- 并行：3 Agent 各 1 worktree 做 1 任务，父 Agent 依次 merge
- 计时：worktree 就绪 → 合并 + 全量测试通过；另有 Agent 自记活跃时间
- 预热 1 轮丢弃；正式 5 轮，A/B 交替
- 模型：`deepseek-official/deepseek-flash`，effort=low

## Results

| 指标 | 串行 | 并行 | 加速 |
|---|---|---|---|
| 墙钟中位 | 30.83s | 24.36s | 1.27× |
| 墙钟均值 | 31.78s | 24.56s | 1.29× |
| 配对墙钟中位 | — | — | 1.21×（1.06–1.65×） |
| 活跃时间中位 | 20.97s | 11.18s | 1.88× |
| 活跃时间总和 | 111.90s | 55.98s | 2.00× |

5/5 轮正确，0 次合并冲突。并行固定开销约 13s，串行约 10s。

## Conclusion

- 并行压缩 Agent 执行时间约 2×，但 3 个小任务的墙钟只快 1.27×。
- 3× 是理论上限，4×（180s→45s）在 3 任务设定下不成立。
- 不支持任何固定秒数承诺。

## Not covered

- n=5，无统计显著性检验。
- 未测大任务、强/弱模型分层、真实中型重构。
- token 用量不可得。
- 未 push 报告到远端。
