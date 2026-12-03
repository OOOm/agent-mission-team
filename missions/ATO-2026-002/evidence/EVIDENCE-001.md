# Evidence

```text
[TEAM=][TYPE=EVIDENCE]
Mission: ATO-2026-002
Task: 在 Mission Manifest 中声明子任务 Skill 清单
MR / PR: 无（本地 fast-forward 合入 main，未 push）
Commit: 4c171af（main，父提交 cc0738c）
Tests: C1 Ran 9 tests OK；C2 示例 OK；C3 旧 Manifest OK；C4 check_package OK
Artifacts: 7 个文件（6 修改 + 1 新增）；Packet 001；VERIFY-PLAN 001；DECISION 001
Residual risk: assignments 仅为声明，无运行时强制（R3）；schema 的 pattern/maxItems 对 check_package 的极简校验器无效（R4）；不检查 Skill 是否存在（R7）；测试文件随 npm 包发布（R8）
Scope deviation: Packet §3.2 的 mode 判断增加 isinstance 守卫（语义等价，REV-03 增量复审批准）
```

## Commands

```bash
# 实现分支（合并前）
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py' -v
# Ran 9 tests, OK

python3 skills/agent-mission-team/scripts/validate_mission.py \
  skills/agent-mission-team/assets/examples/minimal-mission.json
# OK: skills/agent-mission-team/assets/examples/minimal-mission.json

npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
# OK: package, docs, DSH bundle, npx entry, ... are valid

# 合并
git merge --ff-only mission/ATO-2026-002/skill-assignments
# Updating cc0738c..4c171af

# 合并后 main 复跑
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'
# Ran 9 tests, OK

python3 skills/agent-mission-team/scripts/validate_mission.py \
  skills/agent-mission-team/assets/examples/minimal-mission.json
# OK

npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
# OK
```

## Results

| Gate | 结果 |
|---|---|
| C1 单元测试 | Ran 9 tests, OK（1 正向 + 8 负向） |
| C2 示例 Manifest | OK |
| C3 旧 Manifest 兼容 | OK（无 assignments） |
| C4 全包校验 | OK（schema、示例、npm 打包均通过） |
| C5 owner 探针 | 非法 owner 被拒 |
| C6 集合边界 | 空数组 / null / 21 任务均报错 |
| C7 Diff 范围 | 恰 7 个文件，无越界 |

负向实测：非法 mode（含 list/dict/null）、绝对路径、反斜杠、`..` 段、缺 mode、缺 reason、重复 path、重复 task id、未知字段、11 个 skills、非法 owner、空数组、null、21 任务——均返回带字段路径的 ERROR，无异常崩溃。

## Reviews

- REV-02：Implementation Packet 001，READY FOR IMPLEMENTATION。
- REV-03：首轮 APPROVE；发现 `mode` 不可哈希值会抛 TypeError，要求修复；增量复审 APPROVE。

## Post-merge note

合并后主分支又收到并行会话的 `bafbc74 docs: 补充 Release 固定安装与发版流程`（仅 README）。在最新 main 上复跑 C1/C2/C4 仍全绿。

## Not covered

- 未执行 45s 并行基准（不属于本 Mission）。
- 未验证外部 Skill 是否存在（设计非目标）。
- 未 push 远端，未创建 PR。
- 文档站 `docs/playbook.html` 未同步（不在允许范围）。
