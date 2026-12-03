# Implementation Packet PACKET-001（ATO-2026-015）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=IMPLEMENTATION-PACKET]
Mission: ATO-2026-015
Baseline: 38482da（014 合并后）
Autonomy: A0 —— 只改文档与协议文本，不改任何运行时行为
```

Owner-Agent 已逐条实跑核实下表。**只做表里的事，不要顺手改别的。**

## 分组（两组文件零重叠，可并行）

- **A 组 → DEV-01**：`docs/playbook.html`、`skills/agent-mission-team/SKILL.md`、`skills/agent-mission-team/references/*`
- **B 组 → DEV-01-A**：`README.md`、`README.en.md`、`CHANGELOG.md`、`CONTRIBUTING.md`、`DELIVERY-PROFILE.md`、`docs/faq.md`、`docs/index.html`、`docs/releasing.md`、`.github/ISSUE_TEMPLATE/mission.yml`、`scripts/install_codebuddy.py`

## 硬断言（改完必须仍通过）

```bash
python3 scripts/check_package.py        # exit 0
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'   # 104 OK
```

其中 `check_package.py` 会断言：
- `README.md` 含 `dsh-agent-mission-team-0.6.0.tgz`
- `docs/playbook.html` 是完整 HTML、有 `<title>`、**所有内部锚点 `#x` 都有对应 `id="x"`**
- `agents/` 有 5 个 `mission-*.md`
- `required` 文件齐全

## A 组编辑项

### A1 `docs/playbook.html:663`（表格行，最后一列）

- 旧：`离开 draft 的闸门；validator 只校验路径形态，不读内容`
- 新：`离开 draft 的闸门；validator 要求该文件存在，Mission 离开 draft 后还会读其中的 <code>Verdict:</code> 与 <code>Checked at:</code>`
- 注意：这是 HTML，`<code>` 标签要保留。

### A2 `docs/playbook.html:637`

- 旧：`声明了 steward 的 Mission，离开 <code>draft</code> 前必须有 <code>DEDUP-CHECK</code>；收尾前必须有 <code>FLOW-REVIEW</code>。`
- 新：`声明了 steward 的 Mission，离开 <code>draft</code> 前必须有已落盘、已填 <code>Verdict:</code> 与 <code>Checked at:</code> 的 <code>DEDUP-CHECK</code>（这一条由 <code>validator</code> 机检）；收尾前必须记录 <code>FLOW-REVIEW</code>（协议义务，由 Review 反查，不由 <code>validator</code> 机检）。`

### A3 `docs/playbook.html:462-481` 的 `team_manifest` 示例

现示例用了不存在的字段（`mission`、`discovery_lane`、`review_lane`、`delivery_lane`、`parent_developers`、`merge_authority`、`escalation_target`、`timebox`、`cost_or_token_budget`），照抄必然校验失败。替换为真实字段（对照 `references/mission.schema.json`）：

```text
team_manifest:
  owner_agent: ORCH-01
  steward: FLOW-01
  discovery: DISC-01
  review: REV-01
  parent_developer: DEV-01
  developer_subagents:
    - id: DEV-01-A
      role: implementer
  max_concurrent_agents: 3
  max_recursion_depth: 1
  communication_topology: owner-agent-hub
  git_bus_required: true
  subagents_report_to: parent-developer
  branch_policy: isolated-worktrees
```

并在该 `<div class="protocol">` 之后、原有 `<div class="callout">` 之前加一句说明：**`allowed_paths` / `forbidden_paths` / `non_goals` 属于 `scope`，不在 `team_manifest` 里**。

### A4 `docs/playbook.html:306`

- 旧：`<code>agents/</code> 提供四个角色 Agent`
- 新：`<code>agents/</code> 提供五个角色 Agent`

### A5 `docs/playbook.html:248-251`（结构化事件列表）

现列表缺 `DEDUP-CHECK`、`FLOW-REVIEW`、`MISSION-EVIDENCE`（而 `references/git-workflow.md:69` 已要求）。改为：

```text
ASSIGN · ACK · PRODUCT-BRIEF · DEDUP-CHECK
PACKET-READY · DECISION · VERIFY-PLAN
BLOCKED · IMPLEMENTATION · RESULT
EVIDENCE · MISSION-EVIDENCE · REVIEW
OWNER-APPROVAL · MERGE · DOC-SYNC · FLOW-REVIEW · DONE
```

### A6 `docs/playbook.html:725`

- 旧：`通用规范 · 2026-12-02`
- 新：`通用规范 · 2026-12-03`

### A7 `docs/playbook.html:582-583`（本地检查命令）

把现有「跑 `python3 scripts/check_package.py` + `npm pack --dry-run`」补成三行：`python3 scripts/check_package.py`、`python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'`、`npm pack --dry-run`，并注明前两条可用 `npm test` 一并执行。

### A8 `docs/playbook.html:668`

在「离开 draft 却没有 `flow.dedup_check` 会被拒绝」后补：`；文件不存在，或文件仍是未填 `Verdict:` 的空模板，同样会被拒绝（后者只在离开 draft 后检查）`。

### A9 `skills/agent-mission-team/SKILL.md:99`

把 validator 覆盖范围补上「existing gate files（`flow.dedup_check`、`hires[].brief`、`delivered` 的 `evidence`）与非 draft 的 `Verdict`/`Checked at` 内容」。保持原句其余部分。

### A10 `skills/agent-mission-team/references/operating-model.md:87`

- 旧：`a declared Steward without it blocks Authorize`
- 新：`a declared Steward without it blocks leaving draft`
- 理由：issue #2 P2 #4 —— DEDUP 闸门在 5 份文档里有 5 个位置，只有「离开 draft」被机器执行。本批统一到这一处，其余描述改指这里。

### A11 `skills/agent-mission-team/references/doc-sync.md:116`

- 旧：`and \`agents/*.md\` is still four files`
- 新：`and \`agents/*.md\` is still five files`

### A12 `skills/agent-mission-team/references/doc-sync.md:122`

「Known gap: commit `0be8ce4` added the hire protocol without any reader-facing docs… the follow-up doc-completion Mission (suggested id ATO-2026-008) is not chartered yet」——已过时（008 已完成）。改为：

`Known gap (closed): commit \`0be8ce4\` added the hire protocol without reader-facing docs; ATO-2026-008 closed that gap (README「临时专家」段、playbook §16、FAQ Q12). This line stays as the historical record.`

### A13 `skills/agent-mission-team/references/delivery-loop.md:70`

「Cost per run: one `package` job (checkout, Python, Node, `check_package.py`, `npm pack`)」→ 把步骤补成 `check_package.py`, `unittest discover`, `npm pack`，并把耗时按 `DELIVERY-PROFILE.md` 的实测（约 4–5 秒）对齐。

### A14 `skills/agent-mission-team/references/mission-reference.md:178`

路径规则「no absolute paths, no backslashes, no `..` segments」→ 补 `, no Windows drive letters (`C:` prefix)`。

### A15 `skills/agent-mission-team/references/mission-reference.md:3` + `doc-sync.md:65`

`mission-reference.md:3` 说示例在 `assets/examples/minimal-mission.json`。补一句：该示例是 fixture，声明了 `flow.dedup_check` 但仓库内没有对应 gate 文件，**直接对文件跑 CLI 会报 gate 缺失**；验证示例请跑 `python3 scripts/check_package.py`（它会在临时标准布局里配好 gate）。
`doc-sync.md:65` 的「examples must still pass the validator」同步改为「examples must pass `scripts/check_package.py`」。

### A16 `skills/agent-mission-team/references/git-workflow.md`

检查其关于 DEDUP 闸门位置的表述（`:90` 附近）。若与「离开 draft」不一致，改为指向 `operating-model.md` 的唯一定义；若已一致，**不要改**，在回报里说明。

## B 组编辑项

### B1 `README.md:9`

- 旧：`\`validate_mission.py\` 会拒绝未批准的 manifest。`
- 新：`\`validate_mission.py\` 会拒绝「非 \`draft\` 且未批准」的 manifest（\`draft\` + \`pending\` 只打 NOTE）。`

### B2 `README.md:56`

- 旧：`按顺序扮演 Owner-Agent（编排角色）、Review、Delivery、Developer Sub-Agent 四个角色`
- 新：`按顺序扮演 Owner-Agent（编排角色）、Steward、Review、Delivery、Developer Sub-Agent 五个角色`
- 对齐 `README.en.md:58` 的「five roles — Owner-Agent, Steward, Review, Delivery, Developer Sub-Agent」。

### B3 `README.md:118`

把「`update` 用 `update --latest` 重新解析来源」补成：远端渠道走 `update --latest`；**本地 `link:` 安装加 `--force` 时会改为 `add` 默认源（或 `--source` 指定的源）**。

### B4 `README.en.md:120` —— 同 B3，英文。

### B5 `docs/faq.md:17`

- 旧：`未批准的 Team Manifest 会被 \`validate_mission.py\` 的审批状态校验拒绝`
- 新：`非 \`draft\` 且审批状态不是 \`approved\` 的 Team Manifest 会被 \`validate_mission.py\` 拒绝；\`draft\` + \`pending\` 是合法组合，只打 NOTE`

### B6 `docs/faq.md:21` —— 四个角色 → 五个角色（加 Steward），与 B2 一致。

### B7 `docs/faq.md:38-42`（Q9 的检查命令）—— 补 `npm test`（= `check_package.py` + 单测），并把「两条都通过」改成「三条都通过 / 或 `npm test` 通过」。

### B8 `docs/faq.md:58`（Q13）—— 补「文件不存在或空模板也会被拒」。

### B9 `docs/index.html:89`

- 旧：`\`validate_mission.py\` 会拒绝未批准的 manifest。`
- 新：`\`validate_mission.py\` 会拒绝「非 draft 且未批准」的 manifest。`

### B10 `docs/index.html:143`

- 旧：`<code>/agents</code> 出现 4 个 <code>mission-*</code>`
- 新：`<code>/agents</code> 出现 5 个 <code>mission-*</code>`

### B11 `docs/index.html:168` —— `文档更新日期 2026-12-02` → `2026-12-03`。

### B12 `docs/releasing.md:22`

- 旧：`\`package.json\` 的 \`files\` 含 \`docs/\`，所以整套文档随包分发，新增文档不用改打包白名单。`
- 新：`\`package.json\` 的 \`files\` 逐个列出 7 个已跟踪的 \`docs/\` 文件；**新增 \`docs/\` 文件不会自动入包，必须手动加进 \`files\`**，而 \`check_package.py\` 只断言 \`packed ⊆ tracked\`，不会提醒你漏了。`

### B13 `docs/releasing.md:82`

- 旧：`版本形如 \`0.6.0-nightly.20261203.abc1234\`：patch 号 +1`
- 新：`版本形如 \`0.6.1-nightly.20261203.abc1234\`：patch 号 +1（当前 stable 是 0.6.0，所以下一轮 nightly 是 0.6.1）`

### B14 `docs/releasing.md:94` —— 补「本地 `link:` 安装加 `--force` 时改为 `add` 默认源或 `--source`；`update --latest` 只用于远端渠道」。

### B15 `docs/releasing.md:18-19` —— 发布前校验补 `npm test`。

### B16 `CONTRIBUTING.md:47`

- 旧：`\`docs/\` 全量入包（\`package.json\` 的 \`files\` 含 \`docs/\`）：往 \`docs/\` 加文件就等于给 tarball 加体积…`
- 新：`\`docs/\` 逐个文件入包（\`package.json\` 的 \`files\` 列了 7 个已跟踪文件）：往 \`docs/\` 加文件**默认不进 tarball**，要发布就得手动加进 \`files\`；也因此往 \`docs/\` 放图片、字体或大体积资产前先想清楚要不要发布。`

### B17 `CONTRIBUTING.md:15` —— check_package 覆盖清单补：schema 全关键字 fail-closed、本地 `missions/*/mission.json` 校验、`packed ⊆ git ls-files`、以及「需要 git 工作区」。

### B18 `CONTRIBUTING.md:50` —— 本地检查命令补 `npm test`。

### B19 `CHANGELOG.md`

1. **新增 `## [Unreleased]` 段**（放在最上面、0.6.0 之前），含：
   - `### Fixed`：6 个 P0 的简述（枚举崩溃、`mission_id` 穿越、闸门只校验路径、`update --force` 空操作、安装器自毁、schema 关键字不生效）
   - `### Changed`：闸门现在要求文件存在、非 draft 读 `Verdict`/`Checked at`；`package.json` 的 `files` 由 `docs/` 收窄为 7 个文件；`npm test` 现在跑单测；CI 增加单测步骤。**并注明这几条推翻了 0.6.0 的 Known 条目。**
2. **`:25`** 的「未打 tag、未发布 npm」改为与事实一致：`已打 tag v0.6.0 并发布 GitHub Release（含 tarball + SHA256SUMS）；npm 未发布。`
3. **`:10` 与 `:26`** 是 0.6.0 的历史条目，**不要改写**（历史记录应保留）；由上面的 `[Unreleased]` 段注明已被取代。

### B20 `DELIVERY-PROFILE.md:16`（事实 5）

- 旧：`annotated tag + GitHub Release；profile 依赖 \`github:OOOm/agent-mission-team#v0.5.1\`；npm 未发布；0.6.0 未打 tag`
- 新：`annotated tag + GitHub Release；tag \`v0.6.0\` 与 Release 均已存在（2026-12-03T06:17Z，含 tarball + SHA256SUMS）；profile 实际依赖 \`github:OOOm/agent-mission-team#v0.6.0\`；npm 未发布；v0.5.1 有 tag 无 Release`
- 证据列补 `gh release list`、`git ls-remote --tags origin`、`~/.dsh/profiles/desktop/package.json`。

### B21 `.github/ISSUE_TEMPLATE/mission.yml`

- `:56` 的「默认 0」→ `默认 1`
- `:64` 的 `WIP 上限: 2` → `WIP 上限（Ready / Delivery / Review）: 3 / 2 / 2`
- 团队角色清单补上 `Steward`

### B22 `scripts/install_codebuddy.py` 的 `MEMORY_BLOCK`

- 旧：`` - Role agents: `mission-owner`, `mission-reviewer`, `mission-developer`, `mission-subagent` ``
- 新：`` - Role agents: `mission-owner`, `mission-steward`, `mission-reviewer`, `mission-developer`, `mission-subagent` ``
- **只改这一行字符串**；`check_package.py` 里有对 MEMORY_BLOCK 的断言（标记块必须各出现一次），改完必须仍通过。

## 明确不要改

| 文件 / 行 | 理由 |
|---|---|
| `references/mission-reference.md:183` | 「validator does not check whether a Skill directory exists」**仍为真** |
| `docs/quickstart.md` | 不描述 validator 行为、打包白名单或 `update` 语义 |
| `agents/mission-*.md`（5 个） | 没有相关断言 |
| `.github/PULL_REQUEST_TEMPLATE.md` | 通用要求，无具体命令 |
| `CHANGELOG.md:10/:26` | 0.6.0 历史条目，不改写 |
| `docs/intro.html` | 未跟踪草稿，不入包、不进 git |
| `skills/agent-mission-team/scripts/*`、`bin/*`、`package.json`、`scripts/check_package.py` | 本 Mission 禁止改代码 |

## 交付要求

1. 每条改动报告 `文件:行` + 改前/改后。
2. 跑 `python3 scripts/check_package.py`（本机需 `npm_config_cache` / `npm_config_logs_dir` 指向 mktemp）与 104 单测，贴结果。
3. 找不到某条目的确切原文时**停下说明**，不要猜着改。
4. 不 commit、不 push。
