# Evidence

```text
[TEAM=][TYPE=EVIDENCE]
Mission: ATO-2026-005
Task: 临时专家雇佣协议（hiring_policy / hires）
MR / PR: 无（本地 fast-forward 合入 main，未 push）
Commit: 0be8ce4（main，父提交 ffd0e48；原分支已 rebase）
Tests: C1 Ran 42 tests OK；C2/C3 Manifest OK；C4 schema JSON OK；C5 check_package OK
Artifacts: 10 个文件（6 改 + 4 新）；Packet 001；VERIFY-PLAN 001；DECISION 001
Residual risk: write 仅为声明（R1）；brief/evidence 不校验存在性（R2）；allowlist 覆盖保守（R3）；timebox 例外无字段留痕（R4）；read 不受限（R7）；schema/validator 仍有少量非安全型差异
Scope deviation: Packet §5.2 的 id/allowlist/配额上限按 VERIFY-PLAN A3 补齐；错误文案未改
```

## Commands

```bash
# worktree
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v
# Ran 42 tests, OK (9 old + 33 new)

python3 skills/agent-mission-team/scripts/validate_mission.py \
  <repo>/missions/ATO-2026-005/mission.json
# OK

npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
# OK: ... are valid

# rebase + merge
git rebase main
git merge --ff-only mission/ATO-2026-005/specialist-hiring
# Updating ffd0e48..0be8ce4

# post-merge on main
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'
# Ran 42 tests, OK
python3 skills/agent-mission-team/scripts/validate_mission.py missions/ATO-2026-005/mission.json
# OK
```

## Results

| Gate | 结果 |
|---|---|
| C1 42 tests | OK（9 既有 assignment + 33 hiring） |
| C2 旧 Manifest 兼容 | OK（本 Mission 无 hiring 字段） |
| C3 示例 Manifest | OK |
| C4 schema JSON | OK |
| C5 包级校验 | OK（新模板/角色目录进入 npm pack） |
| C6 diff 范围 | 10 路径，无越界 |
| C7 CLI 负例 | 有 hires 无 policy → exit 1 |
| C8 文档 grep | 全部符合 |

## Reviews

- REV-05：Implementation Packet 001，10 文件、42 测试、P/H 规则。
- REV-06：首轮 APPROVE（3 处 schema↔validator 漂移非阻塞）；A3 修正后增量 APPROVE。
- A3 修正：`enabled` 必须布尔、hire id 长度 3–32、allowlist ≤20、配额上限 20；测试方法数仍 42。

## Not covered

- 未实际雇佣一个 UI/架构/DBA 专家（协议与模板已落地，dry run 未做）。
- 未 push 远端，未创建 PR。
- 未修改 `docs/playbook.html` 与 `minimal-mission.json`（按 P1）。
- `missions/` 被 `.gitignore` 忽略，Mission 工件仅本地。
