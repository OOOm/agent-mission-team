# Evidence

```text
[TEAM=ATO-2026-008][TYPE=EVIDENCE]
Mission: ATO-2026-008（补临时专家用户文档）
Task: 按 IMPLEMENTATION-PACKET-001 §3 实现 7 个文件的 hiring 用户文档
MR / PR: 无远程 MR/PR；本地 worktree <repo>/.worktrees/ATO-2026-008，分支 mission/ATO-2026-008/hiring-docs
Commit: 未提交（按要求不 commit/push）；工作区 7 文件修改，HEAD 仍为 main@5c3a4be
Tests: python3 scripts/check_package.py = OK；npm pack --dry-run = 51 files（同基线 51）
Artifacts: missions/ATO-2026-008/evidence/EVIDENCE-001.md、missions/ATO-2026-008/evidence/DOC-SYNC-001.md
Doc sync: DOC-SYNC-001.md（7 changed + 2 unchanged；PM/DEV 已签，REV 留空）
Residual risk: 未做宿主端到端阅读验证；无远程 MR/PR 故 PR 描述摘要未写；docs/intro.html 只在主 checkout 且未进入本 worktree
Scope deviation: 两处事实措辞修正（其余按 Packet 原文）：①按 DECISION-001 把 hire 的「默认只读」改为「默认不写；ui 只能在 write_allowlist 内声明写」；②REV 终审指出 read_only_roles 是可选配置、「恒只读」过强，全文改为「architect/dba 默认只读」，并在 §16.3 补「read_only_roles 缺省为 architect、dba，可由已批准的 policy 调整」
```

## Commands

```bash
cd <repo>/.worktrees/ATO-2026-008

npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json | python3 -c 'import json,sys; p=json.load(sys.stdin); print("files:", len(p[0]["files"]))'

# 基线对照：HEAD 归档到临时目录后打包（不污染 worktree）
TMP=$(mktemp -d /tmp/ato-base-XXXX)
git archive HEAD | tar -x -C "$TMP"
(cd "$TMP" && npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run --json)
rm -rf "$TMP"

awk '/<nav class="toc">/,/<\/nav>/' docs/playbook.html | grep -c 'href="#'
grep -c '<section id=' docs/playbook.html
grep -c 'id="hiring"' docs/playbook.html
grep -c 'href="#hiring"' docs/playbook.html
grep -c 'href="#subagents"' docs/playbook.html
grep -c 'dsh-agent-mission-team-0.5.0.tgz' README.md
grep -c 'npx -y github:OOOm/agent-mission-team install' README.md
grep -c 'npx -y github:OOOm/agent-mission-team update' README.md
python3 -m json.tool locale/zh.json >/dev/null && python3 -m json.tool locale/en.json >/dev/null
grep -nE '自动并行|自动招聘|人才市场|专家池|无限雇|省 ?[0-9]+%' README.md README.en.md docs/playbook.html docs/faq.md
git diff --name-only
grep -c '临时专家' README.md docs/playbook.html docs/faq.md CHANGELOG.md
grep -ci 'temporary specialist' README.en.md
grep -c 'hired specialist' docs/playbook.html
awk '/^## 临时专家（按需雇佣）$/,/^## 安全边界$/' README.md | wc -l
awk '/<section id="hiring">/,/<\/section>/' docs/playbook.html | wc -l
```

## Results

- `check_package.py`：`OK: package, docs, DSH bundle, npx entry, CodeBuddy plugin/marketplace, skill, example Mission, initializer, and packed files are valid`（exit 0）。
- `npm pack --dry-run`：`dsh-agent-mission-team-0.5.0.tgz`，package size 88.5 kB，unpacked 282.1 kB，**total files: 51**（exit 0）。HEAD 归档基线同为 **51**（改动前 = 改动后）；与 VERIFY-PLAN §4 的 51 一致，接收方预期的「50」按实测基线 51 记录（本 worktree 无 docs/intro.html，未跟踪文件为零）。
- TOC 条目 16 / `<section id=` 16（一一对应）；`id="hiring"` = 1；`href="#hiring"` = 2（TOC :70、§14 注 :536）；`href="#subagents"` = 3（TOC :68、§16 首段 :587、§16.2 :599）。
- README 校验串：`dsh-agent-mission-team-0.5.0.tgz` = 2、`npx -y github:OOOm/agent-mission-team install` = 3、`… update` = 1，原样未换行。
- locale：`json.tool` 两文件均通过；只改 `meta.description`，`meta.title` 未动；zh 增量 44 字符（≤45）。
- 禁词 grep（VERIFY-PLAN 集合）：0 行（exit 1）。「运行时调度」仅出现在 §16 callout 的否定句「不是运行时调度」。
- `git diff --name-only`：恰好 7 个 —— CHANGELOG.md、README.en.md、README.md、docs/faq.md、docs/playbook.html、locale/en.json、locale/zh.json。
- 篇幅：README 新节 12 行（10 行块 + 空行 + 下一节标题，期望 12）；§16 45 行（≤70）；FAQ Q12 追加 4 行、答案 1 段（≤5 行）。
- 术语：`临时专家` README 4 / playbook 5 / faq 2 / CHANGELOG 1；`temporary specialist` README.en 3；`hired specialist` playbook 2（§14 注 + §16 定义各一次）。
- REV 终审措辞修正后复跑（2026-12-02）：`check_package.py` = OK、`npm pack --dry-run` = 51 files、锚点 1/2/3、README 串 2/3/1、`恒只读` 0 命中、禁词 0 命中；`git diff --name-only` 仍为 7 个。

## Not covered

- 未 `git commit` / push（按指令）；因此 `git diff --name-only main...HEAD` 为空，矩阵与证据以工作区 diff 为依据。
- 无远程 MR/PR，DOC-SYNC 的 5–10 行摘要未进入 PR 描述；合并时需从 DOC-SYNC-001.md 粘贴。
- 未做宿主端到端验证（DSH / CodeBuddy 安装后实际阅读 README 与 playbook §16）。
- `docs/index.html`、`docs/quickstart.md` 未改（MISSION 非目标；入口页已链 playbook:110 / FAQ:89），见 DOC-SYNC-001 D8、D9。

## 最终集成（ORCH-01，2026-12-02）

- 提交 `9c420fe` 合入 main 并 push（`5c3a4be..9c420fe`）；origin/main = `9c420fe`。
- CI `validate` success（46835962392）；Pages build success；线上 `playbook.html` 含 `id="hiring"` 与「16 临时专家」，`faq.md` 含 Q12，GitHub README 含「临时专家（按需雇佣）」。
- DOC-SYNC-001 已由 PM/DEV/REV 签署；REVIEW-001 APPROVE（含 delta 复核「默认只读」措辞）。
- 遗留：未跟踪 `docs/intro.html` 未提交（非本 Mission）；index/quickstart 按 DOC-SYNC D8/D9 保持 unchanged。
