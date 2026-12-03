# EVIDENCE EVIDENCE-001

```text
[TEAM=ATO-2026-011][TYPE=EVIDENCE]
Mission: ATO-2026-011
Base: e12e9af · Head: 42964b5f21010e63667883cc93e07320673d382a
Files: 10（+38 / −5）
```

## 交付

| 文件 | 变更 |
|---|---|
| `references/git-workflow.md` | 新增 `## Batching and CI budget`：`concurrency` 只取消不阻止、分支攒修复、MR/PR 只开一次、合并后不补小修、按路径拆 job、FLOW-REVIEW 记 CI 次数 |
| `references/operating-model.md` | Flow guard 增批量评审请求；指标增「CI runs per Mission，每阶段 1 次」 |
| `references/agent-prompts.md`、`agents/mission-steward.md` | Steward 提示词与 agent 文件同步该规则 |
| `assets/templates/FLOW_REVIEW.md` | 头部 `CI runs (MR/PR / main)` + 规则 |
| `SKILL.md` | Steward 核心模型一句 |
| `README.md`、`README.en.md` | Steward 段各加一条 |
| `docs/playbook.html` | §17.5（阶段表 + 记分板） |
| `CHANGELOG.md` | 0.6.0 Added 一条 |

## 验证（在 42964b5 上）

| 命令 | 退出码 | 结果 |
|---|---|---|
| `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | 0 | OK |
| `python3 skills/agent-mission-team/scripts/test_validate_mission.py` | 0 | 55 tests OK |
| `grep -c 'href="#steward"' docs/playbook.html` | — | 1 |
| `grep -n "Batching and CI budget" git-workflow.md` | — | :102 |

## 残余

- 规则无机器校验：CI 次数靠 FLOW-REVIEW 手记；未记录时不会告警。
- 本仓库 CI 未做路径感知（收益接近 0）；该建议适用于全量流水线昂贵的仓库。
