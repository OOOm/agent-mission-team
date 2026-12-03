# HIRING-DOCS-BRIEF · ATO-2026-008（Discovery / DISC-01）

> 给 DEV-01 落笔、REV-01 反查。事实源：`references/mission-reference.md` §Hiring、`mission.schema.json`、`assets/templates/HIRE.md`、`assets/roles/*`、`SKILL.md` 4 条 hire 边界、`operating-model.md` Specialist 行、release v0.5.0。

## 1. 受众与三个场景

受众是已经在跑 Mission 的人：Human Owner（批策略）、Owner-Agent（执行策略）、Parent Developer（知道自己不该被塞跨学科活）。不是给「还没装包」的人看的首屏内容。

| 场景 | 谁、什么时候 | 为什么不用 Sub-Agent / 自己干 |
|---|---|---|
| 支付页组件视觉回归 | Mission 在改支付契约，UI 只需修 3 个 screen；Parent Developer 正带 Sub-Agent 写接口 | Sub-Agent 是常驻实现人力，为一次像素修正多养一条汇报线不划算；Developer 也不掌握设计 token 与 a11y 细节 |
| 同步调用改事件总线的 ADR | Review 已出 Packet，需要两方案对比、迁移顺序与回滚 | 让执行者写 ADR 等于自证；Sub-Agent 有写代码倾向，容易把「评估」滑成「先改」 |
| 订单表加复合索引 | schema/索引要动，需 staging 的 EXPLAIN、迁移 SQL、回滚和锁时间窗 | Delivery 不该碰生产凭据，也不该边写业务代码边做 DB 预演；人执行迁移，专家只交方案 |

共同点：都是三条工作线覆盖不了的**跨学科窄问题**；都不该由写实现的人自评。

## 2. 定位与对比

**定位句（24 字）：按需雇佣、限时、单交付、只向编排者汇报的临时专家。**（编排者即 Owner-Agent）

| 维度 | 临时专家（Specialist / hire） | Developer Sub-Agent |
|---|---|---|
| 报告线 | `hiring_policy.report_to` 恒为 `owner-agent` | `subagents_report_to` 恒为 `parent-developer` |
| 谁批准 | Human Owner 批 `hiring_policy`；Owner-Agent 在配额内雇 | Human Owner 批 Team Manifest；Parent Developer 在 manifest 内拉起 |
| 生命周期 | 单次 hire；`delivered`/`dismissed` 即终态，ID 不复用 | 服务整个 Mission |
| 典型工作 | UI 刷新、架构 ADR、DB 迁移方案 | 已定子任务的实现与测试（写代码） |
| 能否 push | 否：不 push、不 merge、不开远程 MR/PR | 否：不能建/合远程 MR/PR |
| 写权限 | 默认只读；`architect`/`dba` 恒只读；`ui` 只能声明 `write_allowlist` 覆盖的路径 | 在父 Developer 指定的文件边界内实现，同样受 autonomy/scope/沙箱约束 |

一句话差异：Sub-Agent 是**实现团队内部的分层**，临时专家是**Mission 缺一块能力时的限时补位**；前者写代码，后者交判断、方案和证据。

## 3. 必须说清的边界（十条）

1. 没有已批准的 `hiring_policy` 就没有 hire；加角色、超额、超时都要 Human Owner 重新批准策略——没有运行时开关。
2. 配额是硬上限：`max_active` 与 `max_per_mission` 各 1..20，`active` 数不得超过 `max_per_mission`；角色封闭为 `ui`/`architect`/`dba`。
3. timebox 1..40 小时，角色默认 8 小时；跑超了要记 DECISION，manifest 里没有「延长」字段。
4. `write_allowlist` 只认字面路径或字面 `dir/**` 前缀（`**/ui/**`、`src/*/ui` 不匹配）；空数组 = 整个 Mission 只读。
5. `read_only_roles` 默认 `["architect","dba"]`，这两个角色的 `write` 必须为空，产物由 Owner-Agent 记录。
6. 任何 hire 都不 push、不 merge、不开远程 MR/PR，也不接触生产凭据；凭据不在 manifest 里，policy 也授不了。
7. 结束只有两种：`delivered` 必须带 `evidence`；`dismissed` 必须带 `dismissed_at` 和交接说明（谁接收剩余物、证据在哪）。
8. hire ID 是大写 token、3..32 字符、Mission 内唯一、**永不复用**；换人要新 ID。
9. hire 不写进 `team_manifest`，只向 Owner-Agent 汇报，也不能自己再雇人或拉 Sub-Agent（flat）。
10. 先问现有工作线；小任务不是 hire，跨学科窄问题才雇。

## 4. 放置策略与理由

**README（zh/en）**：在 `## 工作方式` 之后、`## 安全边界` 之前新增 `## 临时专家（按需雇佣）`（zh 锚点 `README.md#临时专家按需雇佣`）。理由：①首屏「30 秒差异 / 三种形态 / 5 分钟上手」是安装决策路径，hiring 不是选型理由，插进去会稀释「先批准再写代码」；②不放「它不做什么」，那里写了会被读成「别用」；③放「工作方式」后，读者刚建立三工作线 + Sub-Agent 一层模型，对比才有落点；④放「安全边界」前，报告线/写权限/不 push 属于权限模型，与下一节衔接且不重复。附带改「常见问题」段主题列表，加「临时专家与 Sub-Agent 的区别」，否则该段自述不完整。

**playbook §16**：侧栏 TOC 加 `<a href="#hiring">16 临时专家 hiring</a>`，正文加 `<section id="hiring"><h2>16　临时专家：按需雇佣的 Specialist</h2>`，必须与 §15 之后、footer 之前。
- 导语 3 句（见 §5）；
- `h3 什么时候雇`：先问三条工作线；`hiring_policy`/`hires` 都是可选键，不配的老 manifest 行为不变；
- `h3 与 Developer Sub-Agent 的分工`：放 §2 的 6 行对比表；开头一句指向 §14；
- `h3 一次 hire 的契约与权限`：HIRE.md 的 brief/acceptance/read/write/timebox/stop，配额与封闭角色，只读默认，`write_allowlist` 字面前缀，不 push、不碰生产凭据；
- `h3 怎么结束`：`delivered`+evidence / `dismissed`+`dismissed_at`+交接、ID 不复用、超时 DECISION；
- 结尾 callout：「hire 是 manifest 声明 + Owner-Agent 决策，不是运行时调度；没有开关可翻。」
- **与 §14 的分界**：§14 讲实现团队内部分层（Parent Developer 拉 Sub-Agent、写代码、服务整个 Mission）；§16 讲 Mission 缺跨学科能力时的限时补位（Owner-Agent 雇、只向 Owner-Agent 汇报、默认只读、终态解散）。§16 不复述 §14 的团队配置与分支策略，只在对比表里引用。

**FAQ**：在 Q11 之后加 Q12「临时专家（hiring）是什么？和 Developer Sub-Agent 有什么区别？」。Q11 是文档流程，Q12 是能力边界，位置不打断安装/升级类问题。

**locale**：`meta.title` 不动，只在 `description` 末尾加分句，zh ≤45 字增量，en 同理；不引入新名词。

**CHANGELOG**：只改 0.5.0 Added 里那条「……（0be8ce4）；对应的用户侧文档尚未补齐。」，把分号后替换为「用户侧说明见 README「临时专家（按需雇佣）」与 playbook §16。」；不加 `[Unreleased]`、不改版本号和日期。

**不放 `docs/index.html` 与 `docs/quickstart.md`**：index 是安装落地页（三条性质/安装自检/架构图/三种形态），不承诺 hiring，本轮 MISSION 也列为 forbidden；quickstart 承诺的是「装好 → 触发 → 第一份工件」的 5 分钟路径，而 hire 需要已批准 policy 的进行中 Mission，塞进去会破坏时间预算。DOC-SYNC 的「不改」理由写可反查的「该层由 README 与 playbook §16 承担，index/quickstart 不承诺」；若 Review 坚持要 index 同步，属 scope 变更，回 ORCH-01，不在文档里偷加。同时不新增 `docs/hiring.md` 页面（non-goal：不新增页面）。

## 5. 可直接用的文案

**README.md（新增节，10 行）**

```md
## 临时专家（按需雇佣）

Mission 缺一项跨学科的窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。一个 hire 只做一件事，默认只读，到期交付或解散；它不写进 Team Manifest。先问三条工作线能否覆盖——小任务不是 hire。

- **报告线不同**：临时专家只向 Owner-Agent 汇报；Developer Sub-Agent 只向 Parent Developer 汇报。
- **批准不同**：`hiring_policy` 由 Human Owner 批准，Owner-Agent 只在配额（`max_active`/`max_per_mission`）内雇；Sub-Agent 由 Parent Developer 在已批准的 Team Manifest 内拉起。
- **写权限不同**：`architect`、`dba` 默认只读，`ui` 也只能声明 `write_allowlist` 覆盖的路径；`write` 是声明，真实权限仍来自 `autonomy`、`scope.allowed_paths` 和宿主沙箱。
- **边界一样**：hire 不 push、不合并、不开远程 MR/PR，不接触生产凭据；超时、超额、加角色都要 Owner 重新批准策略。

结束只有两种：`delivered` 附证据，或 `dismissed` 附 `dismissed_at` 与交接；ID 不复用。契约见 playbook §16，字段以 `references/mission-reference.md` 为准，模板见 `HIRE.md` 和 `assets/roles/{ui,architect,dba}.md`。
```

**README.en.md（同位置，10 行）**

```md
## Temporary specialists (on demand)

When a Mission lacks a narrow cross-discipline capability (a UI pass, an architecture ADR, a DB migration plan), the Owner-Agent can bring in a temporary specialist (`hires[]`) inside an approved `hiring_policy`. One hire does one thing, is read-only by default, and ends on delivery or dismissal; it is never written into the Team Manifest. Ask first whether the three lanes already cover the work — a small task is not a hire.

- **Different reporting line**: a specialist reports only to the Owner-Agent; a Developer Sub-Agent reports only to the Parent Developer.
- **Different approval**: the Human Owner approves `hiring_policy`, and the Owner-Agent hires only within its quotas (`max_active` / `max_per_mission`); the Parent Developer raises Sub-Agents inside an approved Team Manifest.
- **Different write scope**: `architect` and `dba` are read-only, and even `ui` may only declare paths covered by `write_allowlist`. `write` is a declaration; real permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox.
- **Same hard limits**: no hire pushes, merges, or opens a remote MR/PR, and none holds production credentials. Overshooting a quota, a role, or a timebox needs the Owner to re-approve the policy.

A hire ends in exactly one of two ways: `delivered` with evidence, or `dismissed` with `dismissed_at` and a handover. IDs are never reused. The contract is playbook §16, the fields are in `references/mission-reference.md`, and the templates are `HIRE.md` plus `assets/roles/{ui,architect,dba}.md`.
```

**playbook §16 导语（3 句）**

```text
临时专家不是第四种团队形态，也不是 Sub-Agent 的一层：它是 Mission 缺一项跨学科窄能力时的限时补位——由 Owner-Agent 在已批准的 hiring_policy 内雇一个人，只做一件事。
它只向 Owner-Agent 汇报，默认只读，写路径只能是 write_allowlist 覆盖的字面前缀，产物由 Owner-Agent 记录。
到期只有两种结局：delivered 附证据，或 dismissed 附 dismissed_at 与交接；ID 不复用，超时或超额要 Owner 重新批准策略。
```

**FAQ Q12**

```md
## 12. 临时专家（hiring）是什么？和 Developer Sub-Agent 有什么区别？

Mission 缺一项跨学科窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。两者不是一层：临时专家只向 Owner-Agent 汇报、由 Owner-Agent 在配额内雇，一次 hire 以 `delivered` 或 `dismissed` 终止且 ID 不复用；Sub-Agent 只向 Parent Developer 汇报、由 Parent Developer 在已批准的 Team Manifest 内拉起，服务整个 Mission。权限上，临时专家默认只读（`architect`、`dba` 恒只读），`write` 只是 `write_allowlist` 内的声明，不是授权；两者都不 push、不合并、不开远程 MR/PR，也不接触生产凭据。先问三条工作线能否覆盖——小任务不是 hire。
```

**locale（description 加分句）**

- zh：「……交接证据沉淀在 Git 中；并可在已批准的 hiring_policy 内按需雇佣 UI、架构、DBA 临时专家，限时、只读优先、到期解散。」
- en: "...with explicit human approval and Git-based handoffs; optional timeboxed hires (UI, architect, DBA) can be added under an approved hiring_policy, read-only by default."

## 6. 不能说什么

- 不写「运行时调度 / 自动并行 / 自动招聘」：hire 是 manifest 声明 + Owner-Agent 决策，本包没有调度器。
- 不写「招聘真人 / 招人 / 团队扩张 / 人才市场」：这是临时 Agent 角色，不是 HR。
- 不写「生产权限 / 能直接改生产库 / staging 过了就能上线」：dba 只碰 staging，迁移由人执行。
- 不写「想雇几个雇几个 / 无限雇佣」：配额与封闭角色是硬上限。
- 不承诺效率（「省 30% 时间」「更快交付」「一个人干三个人的活」）：无证据。
- 不把 `assets/roles/*.md` 说成「新增 3 个 Agent」：它们是角色 brief/模板。
- 不写成「第四种部署形态」或「Sub-Agent 的第二层」。
- 不写「有了 policy 就随便写 / 不需要批准」：`write` 只是声明，越界就是 Owner 升级。

## 7. 篇幅预算与成功信号

预算：README zh ≤15 行、en ≤15 行（实写 10/10）；playbook §16 ≤70 行 HTML、1 张表、1 个 callout；FAQ Q12 答案 ≤5 行；locale 每条增量 ≤45 字；CHANGELOG 只改 1 行、不加版本节；不新增页面。

| 读完必须能答 | 答案位置 |
|---|---|
| 什么时候用 | README 段开头 + FAQ Q12 首句 |
| 谁批准 | README「批准不同」+ 对比表「谁批准」行 |
| 能写哪 | README「写权限不同」+ playbook 16.3 |
| 怎么结束 | README 末段 + playbook「怎么结束」 |

发布前检查：`python3 scripts/check_package.py` 为 OK；TOC `#hiring` 与 `id="hiring"` 成对；`git grep -n '临时专家'` 命中 README/README.en/playbook/FAQ/locale/CHANGELOG；禁词 grep 为空；`npm pack --dry-run` 通过。

DOC-SYNC-00x 走全量矩阵（新增对外承诺）：7 个目标文件各 1 行 `changed`；`docs/index.html` 与 `docs/quickstart.md` 各 1 行 `unchanged`，理由用上文「该层不承诺」，证据给 README/playbook 锚点，不写「以后再补」。

## 8. 与 0.5.0 release notes 对齐

- release 的 headline 是「**临时专家协议**」，条目为 `hiring_policy`/`hires`、`HIRE.md`、UI/架构/DBA 三个角色 brief，「用于按需雇佣临时专家」。文档统一用「临时专家协议」指机制、「临时专家（hire）」指角色；不引入「专家池 / 外聘团队 / Specialist 市场 / 人才库」。
- release 承诺两者是可选字段、旧 Manifest 继续通过校验：文档不得写成必配；playbook 16.1 保留一句「都可选」。
- 三个角色是 brief/模板，不是三个 Agent，措辞不能滑成「新增 3 个 Agent」。
- protocol token 保持英文：`hiring_policy`、`hires`、`HIRE.md`、`write_allowlist`、`delivered`、`dismissed`；CHANGELOG 0.5.0 那条保留原名和 commit `0be8ce4`，只替换「尚未补齐」。
