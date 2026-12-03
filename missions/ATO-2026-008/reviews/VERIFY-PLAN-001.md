# Verify Plan

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=VERIFY-PLAN]
Mission: ATO-2026-008
Issue: n/a（本地 Mission；落地后以 GitHub PR 提交，PR 描述带 DOC-SYNC 摘要）
Decision reviewed: DECISION-001（Owner 裁定 1–8）+ HIRING-FACTS-001 + HIRING-DOCS-BRIEF
Result: APPROVE
Accepted: IMPLEMENTATION-PACKET-001 §3.1–§3.8 的目标文字、插入位置与 §5 的 4 处微调
Required changes: 无；实施时不得改写目标文字、不得扩大文件集，超出即回 REVISE
Acceptance tests: 见 §1 命令（逐条含期望值）与 §2 人工项
DOC-SYNC required: yes（全量矩阵：7 changed + 2 unchanged；本轮新增对外承诺）
Doc impact matrix (recorded at merge): missions/ATO-2026-008/evidence/DOC-SYNC-001.md；PR 描述带 5–10 行摘要（missions/ gitignored，见 doc-sync.md:95）
May implementation start: yes
```

## 1. 验收命令（仓库根目录，逐条期望）

```bash
python3 scripts/check_package.py        # 必须输出 OK: … are valid（含锚点、locale、tarball、npx、打包清单）
npm pack --dry-run                      # 必须通过；packed 文件数 = 改动前基线（本轮干净基线 51，见 §4）
awk '/<nav class="toc">/,/<\/nav>/' docs/playbook.html | grep -c 'href="#'   # 期望 16（TOC 条目，含新增 §16）
grep -c '<section id=' docs/playbook.html      # 期望 16（须与 TOC 条目数相等）
grep -c 'id="hiring"' docs/playbook.html       # 期望 1
grep -c 'href="#hiring"' docs/playbook.html    # 期望 2（TOC + §14 消歧注）
grep -c 'href="#subagents"' docs/playbook.html # 期望 3（TOC + §16 首段 + §16.2）
python3 -m json.tool locale/zh.json >/dev/null && python3 -m json.tool locale/en.json >/dev/null   # 无输出即通过
grep -c 'dsh-agent-mission-team-0.5.0.tgz' README.md                            # 期望 2（:98、:110）
grep -c 'npx -y github:OOOm/agent-mission-team install' README.md               # 期望 3（:14、:30、:41）
grep -c 'npx -y github:OOOm/agent-mission-team update' README.md                # 期望 1（:90）
git diff --name-only main...HEAD        # 恰好 7 个：README.md README.en.md docs/playbook.html docs/faq.md locale/zh.json locale/en.json CHANGELOG.md
grep -c '临时专家' README.md docs/playbook.html docs/faq.md CHANGELOG.md   # 每文件 ≥1；README.en 用下一行
grep -ci 'temporary specialist' README.en.md                                # ≥1
grep -c 'hired specialist' docs/playbook.html   # 期望 2（§14 注 + §16 定义各一次）
grep -nE '自动并行|自动招聘|人才市场|专家池|无限雇|省 ?[0-9]+%' README.md README.en.md docs/playbook.html docs/faq.md   # 期望 0 行
```

篇幅两项（人工数行，或 `awk`）：

```bash
awk '/^## 临时专家（按需雇佣）$/,/^## 安全边界$/' README.md | wc -l        # 期望 12（10 行块 + 空行 + 下一节标题）
awk '/<section id="hiring">/,/<\/section>/' docs/playbook.html | wc -l      # ≤70
```

## 2. 人工项

1. **4 问自足**：只读 README 新节，能答出——什么时候用（首段「窄能力/小任务不是 hire」）、谁批准（`hiring_policy` 由 Human Owner 批 + Owner-Agent 配额内雇）、能写哪（`architect`/`dba` 只读，`ui` 只声明 `write_allowlist` 覆盖路径，`write` 非授权）、怎么结束（`delivered`+证据 / `dismissed`+`dismissed_at`+交接，ID 不复用）。
2. **§16 首段**：第一句就否掉「Sub-Agent / 第四种形态」，并有回链 `#subagents`；与 §14 互链成立（§14 注 → `#hiring`）。
3. **命名**：§16 不出现裸词 `Specialist` 指 hire；`hired specialist` 仅 2 次；§14 其余文字与 `developer_subagents` 示例一字未动。
4. **禁词语义核对**：允许的否定句只有「不是运行时调度」「不接触生产凭据」；不得出现「能直接改生产库 / 自动并行 / 招真人 / 想雇几个雇几个 / 省 X%」。
5. **角色措辞**：`assets/roles/*` 写成 brief/模板，不得写成「新增 3 个 Agent」。
6. **release notes 口径**：机制名「临时专家协议」、token `hiring_policy`/`hires`；不出现「专家池/人才库/外聘团队」。
7. **CHANGELOG**：只 :13 一行变化，保留 `0be8ce4`，无 `[Unreleased]`、版本号与日期未动。
8. **范围**：`docs/index.html`、`docs/quickstart.md` 不在 diff 内；`skills/`、schema、scripts、`package.json` 未动。
9. **TOC 完整性**：check 只查 href→id 单向，漏加 TOC 不会红；人工确认 16 个 TOC 条目与 16 个 section 一一对应。

## 3. 实施期停止条件

- 需要改 `skills/`、schema、validator、`package.json`、`docs/index.html`、`docs/quickstart.md` → 停，回 ORCH-01。
- 目标文字与 `mission-reference.md` / `HIRE.md` / `roles/*` 冲突 → 停，回 REV-01 改 Packet。
- README 新节 >14 行、§16 >70 行、FAQ 答案 >5 行、locale zh 增量 >45 字 → 停，先删减。
- 任一验收命令与期望值不符且原因不是环境（见 §4）→ 停，不得放宽期望值。

## 4. 环境基线（本轮实测，main@5c3a4be）

- `python3 scripts/check_package.py`：**OK**（本机需带 `npm_config_cache=/tmp/npm-cache-ato`，因 `~/.npm` 缓存为 root 拥有，裸 `npm pack` 报 EPERM；不得用 sudo 改权限）。
- `npm pack --dry-run`：干净树 **51 个文件 / 85162 bytes**；`docs/` 全量入包，因此任何 `docs/` 下新增文件都会改变该数字。
- **前置清理**：当前存在未跟踪文件 `docs/intro.html`（61KB，非本 Mission 产物，不在 allowed paths）。它会被打进 tarball（+1 文件）；验收前须由 Owner 处置，`git status --short` 应只剩 7 个目标文件的修改。
- playbook 现状：TOC 15 条、section 15 个、`id="hiring"` 0 个、`href="#subagents"` 1 个。
- 若 DEV 机实测 packed 数与 51 不同，以「改动前 = 改动后」为准，并在 PR 记录两次命令输出。
