# Verify Plan — VERIFY-PLAN-001

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-010（常驻 Flow Steward）
Issue: 本地 Mission，无远程 Issue（non_goal：不创建远程 Issue）
Decision reviewed: DECISION-001 / reviews/IMPLEMENTATION-PACKET-001.md
Result: APPROVE
Accepted: 见「Accepted」6 条
Required changes: 0 blocking；4 条非阻塞
DOC-SYNC recorded: n/a（Shape 阶段签发；合并前在 missions/ATO-2026-010/evidence/DOC-SYNC-001.md 记录）
Doc impact (matrix ref): missions/ATO-2026-010/evidence/DOC-SYNC-001.md
Acceptance tests: 见「验收命令」6 组 + 「人工项」6 条
May implementation start: yes
```

## Accepted

1. 角色定位与 Owner 裁定一致：常驻、只读、向 Owner-Agent 汇报、四件事（去重 / WIP 与单写者 / 卡点裁剪 / 收尾复盘），不是第 4 条工作线、不是 hire、不是 Sub-Agent。
2. 字段契约明确且向后兼容：`team_manifest.steward` 与 `flow` 均可选；声明 steward 后离开 `draft` 必须有 `flow.dedup_check`；不改 `required` 顶层数组与 `schema_version`。
3. 机器闸门与既有风格一致：只校验结构与路径形态，不校验文件存在；不做语义判断。
4. CodeBuddy 关闭集合 4 → 5 是定向变更，`check_package.py`、README、README.en、quickstart、index 五处必须同时改；已明确禁止「只加文件不改校验」。
5. 三个模板（DEDUP_CHECK / FLOW_REVIEW / WORK_INDEX）与 `flow/` 目录约定可执行；`WORK_INDEX` 是仓库级单写者文件。
6. 反形式主义三条（A0 一行、结论是选项、不催进度）进入 SKILL 与 operating-model，不只写在 README。

## Required changes（非阻塞，实现时逐条落）

1. `mission-reference.md` 的三向对比表必须包含 `hire`、`Developer Sub-Agent`、`Flow Steward` 三列，且 Steward 列写明「无批准权、无写码权、不进 hires 命名空间」。
2. `operating-model.md` 的 Metrics 只加可核对计数，禁止出现小时/天数类节省指标（无时间源）。
3. `docs/playbook.html` 新增 `id="steward"` 时必须同时出现在 TOC，否则 `check_playbook` 失败；§17 编号接在 §16 hiring 之后，不改 §01–§16 编号。
4. `CHANGELOG.md` 的 0.6.0 必须写明：新增字段可选、旧 manifest 不受影响；并把 ATO-2026-007 备选 3 的推翻写进 Changed 或 Known，避免读者以为自相矛盾。

## 验收命令

```bash
# 1 包校验（基线 347d67b：exit 0）
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py

# 2 校验器单测（新增 FlowStewardValidationTest 全绿，旧用例不回归）
python3 skills/agent-mission-team/scripts/test_validate_mission.py

# 3 本 Mission manifest 合法（声明 steward 且已批准 → 必须带 flow.dedup_check）
python3 skills/agent-mission-team/scripts/validate_mission.py missions/ATO-2026-010/mission.json
#    反例：去掉 flow 后必须 exit 1
python3 - <<'PY'
import json, subprocess, tempfile, pathlib
m = json.loads(pathlib.Path("missions/ATO-2026-010/mission.json").read_text())
m.pop("flow")
p = pathlib.Path(tempfile.mkdtemp()) / "m.json"
p.write_text(json.dumps(m))
print(subprocess.run(["python3","skills/agent-mission-team/scripts/validate_mission.py",str(p)]).returncode)
PY

# 4 打包（基线已实测；预期较基线 +5：3 个模板 + agents/mission-steward.md + 1 个 reference 不变）
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json | python3 -c 'import json,sys; print(len(json.load(sys.stdin)[0]["files"]))'

# 5 playbook 锚点成对 + 5 个 agent
grep -c 'href="#steward"' docs/playbook.html   # 期望 1
grep -c 'id="steward"' docs/playbook.html      # 期望 1
ls agents/*.md | wc -l                         # 期望 5

# 6 「4 个 mission-*」不得残留；版本一致
grep -rn "4 个 \`mission-\*\`\|four \`mission-\*\`\|four mission-\*" README.md README.en.md docs/*.md docs/*.html | grep -v intro.html || true   # 期望空
grep -n '"version"' package.json; grep -n '"version"' .codebuddy-plugin/plugin.json
grep -n "0\.6\.0" README.md | head -3

# 7 forbidden 路径零改动（locale/ 与 package.json 在允许范围内，不列）
git status --porcelain cordis.patch.yml paths.cjs .github/ icon.svg research/ docs/intro.html bin/ | wc -l   # 期望 0
```

## 人工项（Review 必须亲眼看）

1. 去重结论是否可核对：`flow/DEDUP-CHECK-001.md` 每行有命令或路径，且至少指出 1 个「同名不同义」（`research/agent-team-os-plan.html:181` 的清单去重）与 1 个被推翻的旧决策（ATO-2026-007 备选 3）。
2. 三向对比：hire / Sub-Agent / Steward 在 `mission-reference.md`、`operating-model.md`、`SKILL.md` 三处描述不冲突。
3. 闸门有效：steward + `status: approved` + 无 flow → validator 报错；steward + draft + 无 flow → 通过。
4. 旧记录不回归：`assets/examples/minimal-mission.json` 更新后仍通过；001–009 未被改动。
5. A0 退化条款：SKILL 与 playbook 都写了「一行结论」，不是仅 README 提一句。
6. 文档矩阵（DOC-SYNC-001）至少 12 行，每行有链接或可证伪理由。

## 停止条件（命中即 REVISE/REJECT）

- 把 Steward 写成第 4 条工作线、9 阶段、或让 8 阶段计数变化 → REJECT。
- Steward 获得批准权、写码权、DOC-SYNC 签署权或合并权 → REJECT。
- `hires[]` / `developer_subagents` 出现 steward → REJECT。
- 只加 `agents/mission-steward.md` 而未更新 `check_package.py` 的关闭集合 → REJECT。
- 新增时间类指标（小时、天数、提速百分比）→ REVISE。
- 001–009 历史 Mission 被改动 → REJECT。

## 备注

`Result: APPROVE` 只表示可以开始实现；提交前仍需 DOC-SYNC 记录、EVIDENCE 与 Owner-Agent 的合并确认。
