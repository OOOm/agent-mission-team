# IMPLEMENTATION-PACKET-001 · ATO-2026-008（REV-01）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=IMPLEMENTATION-PACKET]
Mission: ATO-2026-008
Base: main@5c3a4be
Inputs: HIRING-DOCS-BRIEF.md（DISC-01）、HIRING-FACTS-001.md（REV-01）、Owner 裁定 1–8、release v0.5.0 notes
```

## 1. 目标 / 非目标

**目标**：把已发布的「临时专家协议」写到用户能看到的地方——README 中英文各一节、playbook §16（含 TOC、`id="hiring"`、与 §14 双向互链与消歧注）、FAQ Q12、locale 两句、CHANGELOG 0.5.0 那条改写；DOC-SYNC 记为 7 changed + 2 unchanged。

**非目标**：不改 `skills/`、schema、validator、agents、scripts、`package.json`、版本号；不新增 `docs/*.md` 页面；不改 `docs/index.html`、`docs/quickstart.md`；不写 DOC-SYNC-001 矩阵本体（另出）；不写实现代码；不承诺 runtime / 调度 / 并行 / 真人招聘 / 生产凭据 / 效率数字。

**与 v0.5.0 release notes 对齐**：机制叫「临时专家协议」，角色叫「临时专家（hire）」；沿用 `hiring_policy`、`hires`、`HIRE.md`、`write_allowlist`、`delivered`、`dismissed` 原 token；不引入「专家池 / 人才库 / 外聘团队」。

## 2. 全局约束（违反任一即停）

1. 只允许改这 7 个文件：`README.md`、`README.en.md`、`docs/playbook.html`、`docs/faq.md`、`locale/zh.json`、`locale/en.json`、`CHANGELOG.md`。
2. README 的 tarball 串必须保持 2 处（:98、:110），`npx -y github:OOOm/agent-mission-team install` 保持 3 处（:14、:30、:41），`… update` 保持 1 处（:90）。不许换行、改空格或大小写。
3. playbook 每个 `href="#x"` 必须有同 id 目标；`id="hiring"` 恰好 1 个。
4. locale 保持单行合法 JSON，只改 `meta.description`，`meta.title` 不动。
5. CHANGELOG 只替换 :13 分号后的半句，保留 `0be8ce4`，不加 `[Unreleased]`、不改版本号与日期。
6. 用户文档只写协议要求，不写校验器实现细节（不得出现「validator 会校验/不会校验…」）。
7. 禁词（正面使用即停止）：运行时调度、自动并行、自动招聘、招聘真人、人才市场、专家池、无限雇佣、生产权限、省 X% 时间。允许且必须的否定句：「不是运行时调度」「不接触生产凭据」。

## 3. 逐文件规格

### 3.1 README.md

**插入位置**：在 :73（`完整规范见[在线规范](https://ooom.github.io/agent-mission-team/playbook.html)。`）之后、:75（`## 安全边界`）之前；新节前后各 1 个空行。块内共 10 行（≤14 行预算）。

**目标文字（整块复制）**：

```md
## 临时专家（按需雇佣）

Mission 缺一项跨学科的窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。一个 hire 只做一件事，默认只读，到期交付或解散；它不写进 Team Manifest。先问三条工作线能否覆盖——小任务不是 hire。

- **报告线不同**：临时专家只向 Owner-Agent 汇报；Developer Sub-Agent 只向 Parent Developer 汇报。
- **批准不同**：`hiring_policy` 由 Human Owner 批准，Owner-Agent 只在配额（`max_active`/`max_per_mission`）内雇；Sub-Agent 由 Parent Developer 在已批准的 Team Manifest 内拉起。
- **写权限不同**：`architect`、`dba` 默认只读，`ui` 也只能声明 `write_allowlist` 覆盖的路径；`write` 是声明，真实权限仍来自 `autonomy`、`scope.allowed_paths` 和宿主沙箱。
- **边界一样**：hire 不 push、不合并、不开远程 MR/PR，不接触生产凭据；超时、超额、加角色都要 Owner 重新批准策略。

结束只有两种：`delivered` 附证据，或 `dismissed` 附 `dismissed_at` 与交接；ID 不复用。契约见 playbook §16，字段以 `references/mission-reference.md` 为准，模板见 `HIRE.md` 和 `assets/roles/{ui,architect,dba}.md`。
```

**附带改动**：:148 的 FAQ 导语，在「文档同步闸门」后加「、临时专家与 Sub-Agent 的区别」，即 `…版本兼容与升级、文档同步闸门、临时专家与 Sub-Agent 的区别。逐条写在[常见问题](docs/faq.md)。`

**不能破坏**：不碰 :77-80「安全边界」四条；不加新二级标题以外的结构；新节不放「它不做什么」（会被读成「别用」）。

### 3.2 README.en.md

**插入位置**：在 :75（`The full specification is the [online playbook](…)。`）之后、:77（`## Security boundaries`）之前；块内 10 行。

**目标文字（整块复制）**：

```md
## Temporary specialists (on demand)

When a Mission lacks a narrow cross-discipline capability (a UI pass, an architecture ADR, a DB migration plan), the Owner-Agent can bring in a temporary specialist (`hires[]`) inside an approved `hiring_policy`. One hire does one thing, is read-only by default, and ends on delivery or dismissal; it is never written into the Team Manifest. Ask first whether the three lanes already cover the work — a small task is not a hire.

- **Different reporting line**: a specialist reports only to the Owner-Agent; a Developer Sub-Agent reports only to the Parent Developer.
- **Different approval**: the Human Owner approves `hiring_policy`, and the Owner-Agent hires only within its quotas (`max_active` / `max_per_mission`); the Parent Developer raises Sub-Agents inside an approved Team Manifest.
- **Different write scope**: `architect` and `dba` are read-only, and even `ui` may only declare paths covered by `write_allowlist`. `write` is a declaration; real permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox.
- **Same hard limits**: no hire pushes, merges, or opens a remote MR/PR, and none holds production credentials. Overshooting a quota, a role, or a timebox needs the Owner to re-approve the policy.

A hire ends in exactly one of two ways: `delivered` with evidence, or `dismissed` with `dismissed_at` and a handover. IDs are never reused. The contract is playbook §16, the fields are in `references/mission-reference.md`, and the templates are `HIRE.md` plus `assets/roles/{ui,architect,dba}.md`.
```

**附带改动**：:150 FAQ 导语，把 `and the documentation sync gate.` 改为 `the documentation sync gate, and how temporary specialists differ from Sub-Agents.`

**不能破坏**：:3 的「中文为准」声明不动；链接保持相对路径风格；不碰 `## Security boundaries` 四条。

### 3.3 docs/playbook.html — TOC

在 :69（`<a href="#docsync">15 DOC-SYNC 文档同步</a>`）之后插入一行：

```html
      <a href="#hiring">16 临时专家</a>
```

### 3.4 docs/playbook.html — §14 消歧注

在 :533（`.lanes` 的 `</div>`）之后、:535（`<h3>为什么这样能降低 Developer 成本</h3>`）之前插入：

```html
      <p><strong>命名注意：</strong>这里的 Test Specialist / Docs Specialist 是团队内 Sub-Agent 的角色标签，不是 <a href="#hiring">第 16 节</a> 的 hired specialist（临时专家）；后者写在 <code>hires[]</code>、只向 Owner-Agent 汇报。</p>
```

**不能破坏**：§14 其余文字、角色卡、示例 YAML 一字不动；`developer_subagents` 与 schema 的既有不一致不在本轮修复、也不写进用户文档。

### 3.5 docs/playbook.html — §16 全节

**位置**：:580（§15 的 `</section>`）之后、:582（`<footer`）之前。全节含 1 张表、1 个 callout，≤70 行；首段先立「hire ≠ Sub-Agent」，并回链 `#subagents`。

```html
    <section id="hiring">
      <h2>16　临时专家：按需雇佣的限时角色</h2>
      <div class="definition">临时专家（hire，即 hired specialist）不是 Sub-Agent，也不是第四种团队形态：它是 Mission 缺一项跨学科窄能力时的限时补位——由 Owner-Agent 在已批准的 hiring_policy 内雇一个人，只做一件事。</div>
      <p>它写在 <code>hires[]</code> 里，不写进 Team Manifest，只向 Owner-Agent 汇报；默认只读，写路径只能是 <code>write_allowlist</code> 覆盖的字面前缀，产物由 Owner-Agent 记录。它是 Mission 的能力补位，和实现团队内部的分层（<a href="#subagents">第 14 节</a>）不是一个命名空间。</p>
      <p>到期只有两种结局：<code>delivered</code> 附证据，或 <code>dismissed</code> 附 <code>dismissed_at</code> 与交接；ID 不复用，超时或超额要 Owner 重新批准策略。</p>

      <h3>16.1 什么时候雇</h3>
      <ul>
        <li>先问 Discover、Review、Delivery 三条工作线能否覆盖；小任务不是 hire。</li>
        <li>只有跨学科的窄能力缺口才雇：UI 复核、架构 ADR、DB 迁移方案。</li>
        <li><code>hiring_policy</code> 与 <code>hires</code> 都是可选键，不配置的旧 Manifest 行为不变；没有已批准的 policy 就没有 hire。</li>
      </ul>

      <h3>16.2 与 Developer Sub-Agent 的分工</h3>
      <p>Sub-Agent 是实现团队内部的分层（见 <a href="#subagents">第 14 节</a>）；hire 是 Mission 缺一块能力时的限时补位。两者对照：</p>
      <div class="table-wrap"><table>
        <thead><tr><th>维度</th><th>临时专家（hire）</th><th>Developer Sub-Agent</th></tr></thead>
        <tbody>
          <tr><td>报告线</td><td><code>report_to</code> 恒为 <code>owner-agent</code></td><td>只向 Parent Developer 汇报</td></tr>
          <tr><td>谁批准</td><td>Human Owner 批 <code>hiring_policy</code>，Owner-Agent 在配额内雇</td><td>Human Owner 批 Team Manifest，Parent Developer 在 manifest 内拉起</td></tr>
          <tr><td>生命周期</td><td>单次 hire；<code>delivered</code>/<code>dismissed</code> 即终态，ID 不复用</td><td>服务整个 Mission</td></tr>
          <tr><td>典型工作</td><td>UI 刷新、架构 ADR、DB 迁移方案</td><td>已定子任务的实现与测试</td></tr>
          <tr><td>能否 push</td><td>否：不 push、不 merge、不开远程 MR/PR</td><td>否：不建、不合远程 MR/PR</td></tr>
          <tr><td>写权限</td><td>默认只读；<code>architect</code>/<code>dba</code> 恒只读；<code>ui</code> 只能声明 <code>write_allowlist</code> 覆盖的路径</td><td>在父 Developer 指定的文件边界内实现，同样受 autonomy/scope/沙箱约束</td></tr>
        </tbody>
      </table></div>

      <h3>16.3 一次 hire 的契约与权限</h3>
      <ul>
        <li>契约写进 <code>missions/&lt;mission_id&gt;/hires/HIRE-00x.md</code>：brief、acceptance、read/write、timebox、stop conditions（模板 <code>HIRE.md</code>）。</li>
        <li>配额是硬上限：<code>max_active</code>、<code>max_per_mission</code> 各 1..20，<code>active</code> 数不得超过 <code>max_per_mission</code>；角色封闭为 <code>ui</code>/<code>architect</code>/<code>dba</code>。</li>
        <li><code>read_only_roles</code> 缺省为 <code>["architect","dba"]</code>，这两个角色的 <code>write</code> 必须为空；<code>ui</code> 的 <code>write</code> 也只是声明。</li>
        <li><code>write_allowlist</code> 只认字面路径或字面 <code>dir/**</code> 前缀（<code>**/ui/**</code>、<code>src/*/ui</code> 不匹配）；空数组＝整个 Mission 只读。</li>
        <li>真实权限仍来自 <code>autonomy</code>、<code>scope.allowed_paths</code> 与宿主沙箱；任何 hire 都不 push、不合并、不开远程 MR/PR，也不接触生产凭据。</li>
      </ul>

      <h3>16.4 怎么结束</h3>
      <ul>
        <li><code>delivered</code> 必须附 <code>evidence</code>；<code>dismissed</code> 必须附 <code>dismissed_at</code> 与交接说明（谁接收剩余物、证据在哪）。</li>
        <li>timebox 1..40 小时，角色模板默认 8 小时；跑超了记 DECISION——Manifest 里没有「延长」字段。</li>
        <li>hire ID 是 3..32 字符的大写 token，Mission 内唯一、永不复用；换人要新 ID。</li>
      </ul>

      <div class="callout"><strong>关键边界：</strong>hire 是 Manifest 声明 + Owner-Agent 决策，不是运行时调度；没有开关可翻。加角色、超额、超时都必须重新批准策略。</div>
    </section>
```
**不能破坏**：不搬 §14 的团队配置与分支策略；不新增外部 CSS/JS/字体；编号沿用全角空格 `16　`；`delivered`/`dismissed`/`write_allowlist` 等 token 保持英文；不出现裸词 `Specialist` 指代 hire（`hired specialist` 只在 §14 注与本节定义各一次）。

### 3.6 docs/faq.md — Q12

在文末（:50 之后）追加，答案 ≤5 行：

```md
## 12. 临时专家（hiring）是什么？和 Developer Sub-Agent 有什么区别？

Mission 缺一项跨学科窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。两者不是一层：临时专家只向 Owner-Agent 汇报、由 Owner-Agent 在配额内雇，一次 hire 以 `delivered` 或 `dismissed` 终止且 ID 不复用；Sub-Agent 只向 Parent Developer 汇报、由 Parent Developer 在已批准的 Team Manifest 内拉起，服务整个 Mission。权限上，临时专家默认只读（`architect`、`dba` 恒只读），`write` 只是 `write_allowlist` 内的声明，不是授权；两者都不 push、不合并、不开远程 MR/PR，也不接触生产凭据。先问三条工作线能否覆盖——小任务不是 hire。契约与边界见[规范第 16 节](playbook.html#hiring)。
```

**不能破坏**：Q1–Q11 编号与文字一律不动；只追加在文末。

### 3.7 locale/zh.json、locale/en.json

只改 :4 的 `meta.description`，各追加一句（zh 增量 ≤45 字）：

```json
"description": "Git-Native 的 Mission 团队协作规范：一个需求对应一个 Mission，由 Owner-Agent 编排 Discovery、Review、Delivery 三条工作线，执行前需获得用户明确批准，交接证据沉淀在 Git 中；并可在已批准的 hiring_policy 内按需雇佣临时专家（UI、架构、DBA）。"
```
```json
"description": "Git-native Mission Team workflow: one requirement becomes one Mission, orchestrated by an Owner-Agent across Discovery, Review, and Delivery lanes, with explicit human approval and Git-based handoffs; optional timeboxed hires (UI, architect, DBA) can be added under an approved hiring_policy, read-only by default."
```

**不能破坏**：单行、合法 JSON、`meta.title` 与文件其余内容不动；不新增键；不引入「专家池/人才库」等新名词。

### 3.8 CHANGELOG.md

把 :13 的分号后半句替换（整行目标）：

```md
- 协议支持临时专家（`hiring_policy`/`hires`），新增 `HIRE.md` 以及 UI、架构、DBA 三个角色 brief（0be8ce4）；用户侧说明见 README「临时专家（按需雇佣）」与 playbook 第 16 节。
```

**不能破坏**：保留 `0be8ce4`、版本号与日期；不加 `[Unreleased]`、不新增版本节；不写「0.5.0 已包含用户文档」。

### 3.9 docs/index.html、docs/quickstart.md

不改（MISSION:47-48；入口页已链 playbook:110 与 FAQ:89）。DOC-SYNC 记 `unchanged`，理由：「该层由 README 与 playbook §16 承担，index/quickstart 不承诺 hiring」。

## 4. 读者 4 问验收（README 新增节必须自足）

| 读完必须能答 | 目标文字落点 |
|---|---|
| 什么时候用 | 首段「Mission 缺一项跨学科的窄能力…」+「小任务不是 hire」 |
| 谁批准 | 「批准不同」bullet + §16.2 表「谁批准」行 |
| 能写哪 | 「写权限不同」bullet + §16.3 第 4 条 |
| 怎么结束 | 末段 `delivered`/`dismissed` + ID 不复用 + §16.4 |

## 5. 与 DISC 简报的 4 处微调（已按 Owner 裁定收敛）

1. §16 标题用 `16　临时专家：按需雇佣的限时角色`，不用简报的「…的 Specialist」——避免与 §14 的 Test/Docs Specialist 撞词（裁定 1 同旨）；`hired specialist` 在 §16 内只出现一次，全文共 2 次（含 §14 注）。
2. TOC 文案按裁定 4 用 `16 临时专家`（简报为「16 临时专家 hiring」）。
3. locale zh 增量压到 ≤45 字（简报原句约 55 字），保留 hiring_policy/UI/架构/DBA 四要素。
4. FAQ Q12 末尾补 `[规范第 16 节](playbook.html#hiring)` 一句，否则 §16 无法从 FAQ 直达。

## 6. 风险与停止条件

| 风险 | 防法 / 停止条件 |
|---|---|
| 碰坏 README 校验串（tarball / npx） | 只在新节与 :148 改动；改完 grep 计数必须仍为 2/3/1 |
| playbook 锚点成对失败 | TOC、§14 注、§16 三处一次加齐；`id="hiring"` 恰好 1，`href="#hiring"` 2，`href="#subagents"` 3 |
| locale JSON 变非法或描述超长 | 先 `json.tool`；zh 增量 ≤45 字 |
| `docs/` 全量入包，未跟踪文件污染 tarball | 现存在未跟踪 `docs/intro.html`（61KB，非本轮产物）：先由 Owner 处置；`git status` 干净后再验收 |
| 把协议写成校验器行为 | 出现「validator 会/不会校验」→ 停，改回协议要求 |
| 写进 runtime/并行/真人招聘/生产权限/效率数字 | 禁词表；出现即停 |
| 改到 §14 其他内容或 `developer_subagents` 示例 | 只加一条 `<p>`；示例一字不动 |
| 超出 7 文件 / 新增页面 | `git diff --name-only` 必须恰好 7 个；否则停 |

**停止条件（回 ORCH-01，不在文档里自行决定）**：需要改 `skills/`、schema、validator、`package.json`；需要改 index/quickstart；事实与 `mission-reference.md` 冲突；篇幅超预算（README 段 >14 行、§16 >70 行）。

## 7. 交付顺序

1. 先 `README.md`、`README.en.md`、`docs/faq.md`、`locale/*.json`、`CHANGELOG.md`，跑 `python3 scripts/check_package.py`。
2. 再 `docs/playbook.html`（TOC → §14 注 → §16 三处一次加齐）并跑完整校验；交 VERIFY-PLAN-001；DOC-SYNC-001 由 PM/DEV 出矩阵，PR 描述带 5–10 行摘要（`missions/` gitignored，doc-sync.md:95）。
