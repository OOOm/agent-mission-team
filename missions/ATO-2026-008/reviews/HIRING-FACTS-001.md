# HIRING-FACTS-001 · hiring 事实与落点审计（REV-01）

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=REVIEW]
Mission: ATO-2026-008
Base: main@5c3a4be（只读审计；本文件是唯一产出）
Verdict: 事实先钉死，再动笔；写不进 A 表的事实不许进用户文档
```

## A. 事实表（25 条，20 必写 / 3 可选 / 2 不写）

| # | 字段 / 常量 / 生命周期 / 权限 | 精确语义 | 证据 | 用户文档 |
|---|---|---|---|---|
| 1 | `hiring_policy` / `hires` 可选性 | 两个键都可缺省；缺省时旧 manifest 语义不变 | mission-reference.md:143；validate_mission.py:18 | 必写 |
| 2 | `hires` 依赖 policy | 有 `hires` 而无同 manifest 的 `hiring_policy` 是 error；policy 单独存在合法 | mission-reference.md:222；validate_mission.py:443-447 | 必写 |
| 3 | `enabled` 门 | 声明了 `hires` 时 `enabled` 必须为 `true`，没有「临时开启」 | mission-reference.md:194；validate_mission.py:459-463 | 必写 |
| 4 | `report_to` | 恒为 `owner-agent`（const）；专家永不向 Parent Developer / Review / 其他专家 / 用户汇报 | mission-reference.md:195,223；mission.schema.json:158；SKILL.md:48 | 必写 |
| 5 | 角色词表 | 封闭 `ui`/`architect`/`dba`；`roles_allowed` 1..10 且去重；新增角色是审批事件，不是配置项 | mission-reference.md:198,225；validate_mission.py:43,165-205 | 必写 |
| 6 | `read_only_roles` | 可缺省，默认 `["architect","dba"]`；被列入的角色 `write` 必须为空，否则 error | mission-reference.md:199,226；validate_mission.py:44,206-224,358-362 | 必写 |
| 7 | `write_allowlist` | ≤20 条；只匹配 exact 与字面 `dir/**` 前缀；空数组＝本 Mission 全局只读 | mission-reference.md:200,235-244；validate_mission.py:141-155 | 必写 |
| 8 | `write` 覆盖 | 每个 `hires[].write` 路径必须被 allowlist 覆盖，否则 error；validator 不把它与 `scope.allowed_paths` 比对 | mission-reference.md:214,227；validate_mission.py:363-368（scope 仅自校验 :565-570） | 必写（「不比对 scope」不写进文档） |
| 9 | `write` 性质 | 只是声明；真实权限来自 `autonomy`、`scope.allowed_paths`、宿主 sandbox | mission-reference.md:255；SKILL.md:49；HIRE.md:24 | 必写 |
| 10 | 命名空间 | 专家永不写进 `team_manifest`，`team_manifest` 也从不列专家 | mission-reference.md:79-89 | 必写 |
| 11 | 扁平 | `hires[]` 不得带 `hires`/`hiring_policy`/`subagents`/`developer_subagents`/`team_manifest`/`assignments`；不得 spawn | mission-reference.md:232；validate_mission.py:54-57,292-298 | 必写 |
| 12 | 配额 | `max_active`、`max_per_mission` 各 1..20 且 active ≤ per_mission；条目 ≤20，且不能是空数组 | mission-reference.md:196-197,224；validate_mission.py:271-275,421-432 | 必写（具体数值可选） |
| 13 | hire ID | 大写 token 3..32 字符，Mission 内唯一、永不复用、不得等于 team agent ID | mission-reference.md:208,228；validate_mission.py:62-63,303-320 | 必写（正则不写） |
| 14 | `brief` | 必须是 `missions/<mission_id>/hires/HIRE-00x.md`；validator 只校验路径形状，不检查文件存在 | mission-reference.md:210,229；validate_mission.py:327-335 | 可选 |
| 15 | `acceptance` | 必填、非空；可执行命令或可判定判据 | mission-reference.md:211；validate_mission.py:337 | 必写 |
| 16 | `assignment` | 可选；必须引用已声明的 `assignments[].id`，且 `assignments` 得在同一 manifest | mission-reference.md:212；validate_mission.py:408-419 | 必写 |
| 17 | `read`/`write` 形状 | 各 ≤10 条、仓库相对路径、无绝对路径/反斜杠/`..` | mission-reference.md:213-214；validate_mission.py:348-353 | 可选 |
| 18 | 生命周期 | `active→delivered`（需 `evidence`）｜`active→dismissed`（需 `dismissed_at`）；两者皆终态，其它状态不得携带这两个字段 | mission-reference.md:216-218,230,246-251；validate_mission.py:377-406 | 必写 |
| 19 | 时间盒 | `timebox_hours` 必填 1..40；`default_timebox_hours` 1..40；超时＝Owner 例外记 DECISION，manifest 无字段、validator 不拦 | mission-reference.md:201,253；operating-model.md:78 | 必写 |
| 20 | 凭据与合并 | 专家永不含生产凭据，不 push / merge / 开远程 MR-PR | mission-reference.md:231,255；SKILL.md:49 | 必写 |
| 21 | 撤销开关 | `require_owner_for_exceptions` 恒 `true`，协议没有「跳过审批」开关 | mission-reference.md:202；mission.schema.json:184 | 必写 |
| 22 | 角色 brief | 模板为 `assets/roles/{ui,architect,dba}.md`；ui 可写（限 allowlist），architect/dba 只读；默认 8h | roles/ui.md:3-31；architect.md:3,53；dba.md:3,58 | 必写 |
| 23 | schema / validator 分工 | schema 只管形状；`read_only_roles` 子集、`enabled`、allowlist 覆盖由 validator 判 | mission.schema.json:144-238；validate_mission.py:206-224 | 不写（文档也不得声称是 schema 干的） |
| 24 | 内部常量 | `MAX_HIRE_PATHS=10`、`MAX_WRITE_ALLOWLIST_PATHS=20`、ID 正则、`BRIEF_PATH_RE` | validate_mission.py:58-67 | 不写 |
| 25 | 专家与 DOC-SYNC | 专家的读者可见产出由落地者（通常是 Parent Developer）折进矩阵；专家不新开、不签署 DOC-SYNC 行 | doc-sync.md:15 | 可选 |

## B. 必须澄清的 5 个歧义

1. **Specialist vs Sub-Agent（最危险）**：读者会把「专家」读成 subagent → 汇报关系、能否列出、能否再拉人全错。
   `临时专家（Specialist / hire）不是 Sub-Agent：它写在 hires[] 而不是 team_manifest，只向 Owner-Agent 汇报，也不能再去雇人或拉 Agent。`
2. **`write` 是声明不是授权**：容易写成「给了写权限」。
   `hires[].write 只是声明范围，不授予任何写权限；真正能写哪里由 autonomy、scope.allowed_paths 和宿主 sandbox 决定。`
3. **`read_only_roles`**：默认值与「移出名单」的后果都要说，否则读者以为改配置=升权。
   `architect 与 dba 默认只读（read_only_roles 缺省为 ["architect","dba"]），其 write 必须是空数组，交付物由 Owner-Agent 记录；把角色移出 read_only_roles 不会自动得到写权限。`
4. **timebox 超时例外**：既不是硬中断，也不是自动延长。
   `时间盒不是硬中断：超过 timebox_hours 需要 Owner-Agent 以 DECISION 记录例外；manifest 没有「自动延长」字段，validator 也不会因超时拒绝。`
5. **`dismissed` 交接**：schema 只有状态和时间，交接在简报里。
   `hire 以 dismissed 结束时必须同时写 dismissed_at，并在 HIRE 简报里写清剩余工作交给谁、证据在哪；交接内容不是 manifest 字段。`

## C. 命名冲突：§14 的 Test / Docs Specialist

- 冲突点：playbook `§14` 的 team_manifest 示例键 `test_specialist`/`docs_specialist`（playbook.html:468-469）与角色卡 `Test Specialist`（playbook.html:531），和 `hires[].role`（mission-reference.md:198）同名不同物；且 §14 把 `developer_subagents` 画成 mapping，而 schema 要求 `array<{id,role}>`（mission.schema.json:90-101）——既有不一致，本轮不修。
- 建议：**不改名**。改 §14 键名会牵动示例 YAML 与既有 Mission 写法，收益小于风险；改为「§14 加一句消歧注 + §16 首段立定义 + §16 只用全称『临时专家（hire）』，单独出现时不写 Specialist」。
- §14 注的位置：playbook.html:533 之后（角色卡块末尾），一句 + `<a href="#hiring">`；§16 首段回链 `<a href="#subagents">`。
- 可选脚注（由 PM/DEV 定是否越界）：§16 写一句「`developer_subagents` 字段形状以 mission.schema.json 为准（数组，不是映射）」，防读者照抄 §14 示例。

## D. 落点表

| 文件 | 位置 | 预算 | 必写内容 / 约束 |
|---|---|---|---|
| README.md | 在 :73 与 :75 之间插新节 `## 临时专家（按需雇佣，不常驻）` | +12..14 行 | 一句定义 + 4 条 bullet（是什么 / 与 Sub-Agent 区别 / `write` 是声明 / 时间盒与超时记 DECISION）+ 链 playbook §16；不出现 runtime、调度器、自动并行、招聘、凭据 |
| README.en.md | 在 :75 与 :77 之间插 `## Temporary specialists (hired, not standing)` | +12..14 行 | 与中文同构，链 `playbook.html#hiring`；:3 的「中文为准」声明保留 |
| docs/playbook.html | TOC :69 后加 `<a href="#hiring">16 临时专家</a>`；正文插在 §15 `</section>`（:580）与 footer（:582）之间：`<section id="hiring">` + `<h2>16　临时专家：按批准的配额雇佣</h2>` | +60..65 行（602→≈665） | 结构：definition → 与 Sub-Agent 对照表（声明位置 / 汇报对象 / 生命周期 / 谁能雇）→ 4 步用法 → 权限边界 → 时间盒 → 什么时候别雇；首段回链 `#subagents` |
| docs/faq.md | 文末 :50 后追加 Q12 | +10..12 行 | 问法：「临时专家和 Sub-Agent 有什么区别？什么时候该雇？」答案 5 点（不是 Sub-Agent / 谁批准 / write 是声明 / 只读角色默认 / 超时与 dismissed 交接）+ 链 §16 |
| locale/zh.json、locale/en.json | 各改 :4 的 `meta.description` 追加一句 | 各 +1 句、≤60 字符 | 只追加「在批准的 `hiring_policy` 内可按需雇佣临时专家」；单行合法 JSON、非空；`title` 不动 |
| CHANGELOG.md | 改 :13 末句 | 1 行内 | 「对应的用户侧文档尚未补齐。」→ 指向 README 一节 + playbook §16 + FAQ Q12，并注明是 tag 之后随 main 补的；不写「0.5.0 已包含用户文档」 |
| docs/index.html、docs/quickstart.md | 不改 | 0 | MISSION 明确禁止（MISSION.md:47-48）；两者是入口页，index 已链 playbook（index.html:110）、quickstart 已链 FAQ（quickstart.md:89），§16/Q12 落地后自动可达；改首页信息架构超出「只加一节」非目标（MISSION.md:55），记为 residual |

- 可选：README.md:148 的 FAQ 导语补「临时专家」一词（≤1 分句），保持与 Q12 一致。
- 必改口径：新增两处小节都只能写 A 表「必写」条目；「可选」条目只在 §16 出现，避免 README 变长。
- 证据落点：`missions/` 被 gitignore（.gitignore:6），矩阵不能只留在那里；PR 描述必须带 5–10 行 DOC-SYNC 摘要 + 链接（doc-sync.md:95）。

## E. 风险

1. **写成运行时 / 自动并行 / 招聘真人 / 生产权限**：与 SKILL.md:49、README.md:77-79（不会自动创建远程 Issue/MR/PR/Agent）直接冲突，Review 必打回；每句都要能指回 mission-reference.md。
2. **release notes 与文档口径不一致**：`gh release view v0.5.0` 的 body 只有「按需雇佣临时专家」，无文档条目（外部证据，命令可复跑）；CHANGELOG 不得声称 0.5.0 已含用户文档。
3. **locale 改动把 `check_dsh_bundle` 弄红**：`meta.title`/`meta.description` 必须非空字符串（check_package.py:246-256），JSON 必须先过 `json.tool`；追加文本过长是否触发宿主描述长度限制——**未验证**，故限 60 字符内。
4. **playbook 锚点成对失败**：`check_playbook` 只查「href→id」单向（check_package.py:221-223），漏加 TOC 不会红，必须人工核对 TOC 条目数 = section 数（16/16）。
5. **命名混淆复燃**：README 若写「打开一个 Specialist」，读者会按 §14 的 Sub-Agent 理解；统一用「临时专家（hire）」。
6. **假事实**：不得写「validator 会校验 brief 文件存在」「write_allowlist 必须在 scope.allowed_paths 内」——两者都不做（validate_mission.py:327-335,363-368）。
7. **误伤既有校验串**：README 的 tarball 名与两条 npx 命令不能动（check_package.py:179-182,510-513；CONTRIBUTING.md:44）。
8. **FAQ 编号错位**：Q11 已是最后一问（faq.md:48），Q12 只能追加在文末，不可插入中间。
9. **证据不可见**：`missions/` 被 `.gitignore:6` 忽略（`git ls-files missions` 为 0），本文件与 DOC-SYNC 矩阵不会出现在 `git diff` / MR 中；PR 描述必须自带摘要与链接（doc-sync.md:95），否则合并后无迹可查。

## F. 可验证

```bash
cd <repo>
python3 scripts/check_package.py                 # 锚点 :221-223、locale :246-256、tarball :179-182、npx :510-513、打包 :431-474
npm pack --dry-run                               # tarball 名与内容
grep -c 'id="hiring"' docs/playbook.html          # 期望 1（section）
grep -c '<a href="#hiring">' docs/playbook.html   # 期望 1（TOC）
grep -c '<a href="#' docs/playbook.html           # 期望 16
grep -c '<section id=' docs/playbook.html         # 期望 16（两数必须相等）
grep -n 'href="#subagents"' docs/playbook.html    # §16 回链 §14
python3 -m json.tool locale/zh.json >/dev/null && python3 -m json.tool locale/en.json >/dev/null
git diff --name-only main...HEAD                  # 必须 ⊆ 7 个白名单文件 + missions/ATO-2026-008/
git grep -n 'test_specialist' -- docs             # 只应命中 §14 示例与消歧注
grep -c 'dsh-agent-mission-team-0.5.0.tgz' README.md  # 仍为 2（:98、:110 未动）
```

人工检查（README 读者能否回答 4 问）：

1. 「临时专家向谁汇报？」→ Owner-Agent（不是 Parent Developer）。
2. 「在 `hires[].write` 里写了路径，就能改文件吗？」→ 不能，只是声明，实际权限来自 `autonomy`/`scope`/sandbox。
3. 「超过 8 小时会怎样？」→ Owner 记 DECISION 例外，不自动延长、不自动失败。
4. 「architect 能写文件吗？」→ 默认只读，交付物由 Owner-Agent 记录。

附加人工项：README 新节 ≤15 行且不含 runtime / 调度器 / 自动并行 / 招聘 / 凭据；§16 对照表四行与 mission-reference.md:79-89 逐字一致；§16 新内容不出现裸词 `Specialist`。

## G. 结论

最小但完整的文档集＝README/README.en 各一节（≤14 行）+ playbook §16（含 TOC、`id="hiring"`、与 §14 双向互链）+ FAQ Q12 + locale 各一句 + CHANGELOG 一行改写；`docs/index.html` 与 `docs/quickstart.md` 记录为 residual，其余一律不写。
