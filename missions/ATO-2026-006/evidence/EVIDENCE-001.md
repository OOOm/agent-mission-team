# Evidence

```text
[TEAM=][TYPE=EVIDENCE]
Mission: ATO-2026-006
Task: UI Specialist dry run（hiring_policy / hires 闭环验证）
MR / PR: 无（玩具仓库，未 push）
Commit: 产品侧 0be8ce4（main，未 push）；玩具仓库基线 d1b04f2
Tests: python3 check.py → OK: 3 cards + grid + save button；manifest 校验 OK
Artifacts: missions/ATO-2026-006/hires/HIRE-001.md；.bench/dryrun/index.html、styles.css
Residual risk: 仅玩具页面；无截图/浏览器验证；未测 DBA/架构师岗位
Scope deviation: 无（仅 .bench/dryrun 与 missions/ATO-2026-006）
```

## Flow

1. Manifest 声明 `hiring_policy`（roles_allowed=`["ui"]`、write_allowlist=`.bench/dryrun/**`、max_active=2）与 `hires[0]`（UI-SPEC-01，active）。
2. `validate_mission.py` 在真实 Manifest 上通过（不是测试 fixture）。
3. UI-SPEC-01 读取 `HIRE-001.md` 与 `assets/roles/ui.md`，只改两个允许文件。
4. 运行 `python3 check.py` 通过；Owner-Agent 人工核对 diff。
5. `hires[0].status` 置为 `delivered`，`evidence` 指向本文件；再次校验通过。

## Result

| 检查 | 结果 |
|---|---|
| HIRE 简报与 policy/hires 字段 | validator OK |
| 只改允许文件 | 2 个（index.html、styles.css） |
| 验收命令 | `OK: 3 cards + grid + save button` |
| 专家越界 | 无（未动 check.py/README/.git） |
| 状态机 | active → delivered，evidence 已记录 |

## Not covered

- 未做浏览器截图或视觉回归；check.py 只验证结构。
- 未试跑 DBA / 架构师岗位（只读类）。
- 未 push；玩具仓库在 `.bench/`（已被 exclude）。
