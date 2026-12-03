# PROTOCOL-AUDIT-001 — DOC-SYNC 合并前文档同步闸门 · 协议落点审计

- Mission: ATO-2026-007；基线 `0be8ce4`（含 ATO-2026-005 hiring）；语言 zh-CN；只读。
- Lane/角色: Review（REV-01），第一轮。
- 只写本文件；未改其他文件、未做 git/远程操作（`git status --porcelain` 未执行写操作）。
- 基线实测: `python3 scripts/check_package.py` → 末行 `OK ...`、exit 0、3.0s。
- 口径: 行号基于 0be8ce4；`未验证` = 未实测/无法从仓库内证据确认。

## A. 现有闸门与阶段映射

### A1 四类现存闸门的定义位置

| 闸门 | 权威定义（规范源） | 复述/派生位置 |
|---|---|---|
| DECISION | `SKILL.md:38`（No implementation before a recorded DECISION and VERIFY-PLAN approval）；`assets/templates/DECISION.md:1-17` | `git-workflow.md:33`；`docs/playbook.html:222-235`、`:249`；`README.md:69`；`docs/faq.md:33`；`docs/quickstart.md`「5. 验收第一份工件」（精确行未验证） |
| VERIFY-PLAN | `SKILL.md:38`；`assets/templates/VERIFY_PLAN.md:1-13`（`Result` 在 `:8`，`May implementation start` 在 `:12`） | `git-workflow.md:33`；`docs/playbook.html:236-242`、`:249` |
| hiring 审批 | `SKILL.md:34`（Core model）、`:47-50`（4 条 hire 边界）、`:85`（角色模板入口）、`:92`（validator 范围）；`references/operating-model.md:69-78`；`references/mission-reference.md:141-255`；`mission.schema.json` 的 `hiring_policy`/`hires`；`assets/templates/HIRE.md:1-40`；`assets/roles/{ui,architect,dba}.md` | `operating-model.md:27`（拓扑）、`:38`/`:41`（授权表）、`:101-103`（指标） |
| Sub-Agent 规则 | `SKILL.md:33`、`:40-45`；`references/operating-model.md:57-67`；`references/agent-prompts.md:29-45`；`agents/mission-subagent.md:10-14`；`assets/templates/SUBAGENT_ASSIGNMENT.md:1-21` | `git-workflow.md:25`；`docs/playbook.html:430-543`（§14 全节） |

### A2 Integrate 阶段现在写了什么

- `references/operating-model.md:54` — `7. **Integrate** – merge and verify the target branch.`（一句话，只讲「合并 + 验证目标分支」）。
- `SKILL.md:73-74` — 第 8 步「Merge only within the approved autonomy envelope」+ 第 9 步 post-merge 验证；合并前不含任何文档条件。
- `git-workflow.md:46-53` — merge conditions 共 6 条：scope / Review approved / required checks / 无 blocking comment / 审批信封 / post-merge 命令已定义。**0 条与文档相关**。
- `operating-model.md:44` — 合并前置条件只列「Review 批准 + 必需 CI + manifest 里的 post-merge 条件」。
- 对外复述：`docs/playbook.html:162`（INTEGRATE 步骤卡「在目标主分支做组合回归」）、`:249`（硬门禁只有 Decision/Verify Plan + 合并后回归）、`README.md:69`（硬约束「有两条」）、`README.en.md:71`（两条 hard constraints）。

### A3 缺什么

1. 全仓无 DOC-SYNC/文档影响矩阵概念：`grep -rni "doc-sync\|doc-impact"` 只命中 `missions/ATO-2026-007/` 自身三个文件，协议层零命中。
2. 合并放行条件里没有「文档已同步」这一条，也没有「谁负责发现文档漏项」的角色（Owner-Agent 只做 scope/CI 校验）。
3. 没有文档变更的证据位：`templates/EVIDENCE.md:1-19` 无 doc 字段；`templates/VERIFY_PLAN.md` 无 doc 检查项。

## B. DOC-SYNC 必须落笔的精确位置

级别：**必改** = 不改则闸门不自洽或不可反查；**可选** = 增强可读性，缺失不阻断；**越界** = 需 scope 变更。

| # | 文件:行 | 现有文字（摘） | 应插入/改写 | 为什么在这里 | 级别 |
|---|---|---|---|---|---|
| 1 | `SKILL.md:36-50` | 「Non-negotiable boundaries」列表，`:38` 是 DECISION 闸门，`:47-50` 是 4 条 hiring | 在 **`:50` 之后**追加一条：合并前必须记录 DOC-SYNC 文档影响矩阵且经 Review 反查；未记录不放行合并 | 这是「硬边界」的唯一权威列表，也是 Agent 真正会读到的约束 | 必改 |
| 2 | `SKILL.md:64-74` | Workflow 9 步；第 7 步「Review the integrated patch」、第 8 步合并 | 在第 7 步内拆为 7a 补丁审查 / 7b DOC-SYNC 矩阵 + 反查，**不新增第 9 阶段** | 阶段总数被 3 处引用（见 G4），加一步会造成计数漂移 | 必改 |
| 3 | `SKILL.md:87` | 「Templates are under `assets/templates/`.」 | 指明新增 `DOC_SYNC.md` 的存在（与 `:85` hiring 模板入口同风格） | 模板目录是 Agent 找模板的唯一入口 | 必改 |
| 4 | `operating-model.md:46-55` | 生命周期第 7 步 Integrate 一句话 | 改为「merge only after Review approved the DOC-SYNC matrix」+ 指向 `references/doc-sync.md` | 生命周期是阶段语义的规范源，playbook/README 都复述它 | 必改 |
| 5 | `operating-model.md:44` | 「merge only after Review approval, required CI, and post-merge conditions」 | 补「…and a recorded DOC-SYNC matrix」 | 这是合并动作的直接授权句，最接近「放行」 | 必改 |
| 6 | `operating-model.md:80-89` | Agile routing 表，`:84` Fast = docs/tests/no-behavior → `MR/PR + CI` | Fast 行补一句「纯文档 Mission 用行内一行矩阵 + 不改理由」（见 G2） | 决定 A0/纯文档是否也要跑 | 必改 |
| 7 | `operating-model.md:91-103` | Metrics 列表（含 `:101-103` hiring 三项） | 追加「merge 前被 Review 反查出的文档漏项数」 | 指标区是同类「可度量但不强制」的既有位置 | 可选 |
| 8 | `git-workflow.md:33` | Types 列表（`ASSIGN` … `DONE`，含 `DECISION`/`VERIFY-PLAN`/`EVIDENCE`） | 追加 `DOC-SYNC`，并保持「same hyphenated spellings」 | 事件词表的单一来源；模板/评论/label 都以它为准 | 必改 |
| 9 | `git-workflow.md:46-53` | merge conditions 6 条 | 追加第 7 条「DOC-SYNC recorded, matrix has no unexplained gap」 | 这是唯一可执行的「合并放行清单」 | 必改 |
| 10 | `git-workflow.md:35-44` | Required links（Mission issue / Decision ID / Packet / MR / CI evidence） | 追加 DOC-SYNC 记录链接 | 链接清单是证据链的检查表 | 必改 |
| 11 | `agent-prompts.md:29-37` | Parent Developer prompt（整合、跑测试、提交一个 MR/PR） | 加「产出文档影响矩阵并与 Discovery 对齐；矩阵缺行不得提交 MR/PR」 | 开发者是被要求「写文档」的人，必须在角色 prompt 里 | 必改 |
| 12 | `agent-prompts.md:19-27` | Review prompt（Packet、diff、负向路径） | 加「独立反查矩阵是否覆盖全部 diff；漏项即 REVISE」 | Review 是闸门的执行者，「谁反查」只能写在这里 | 必改 |
| 13 | `agent-prompts.md:47-67` | 启动前确认清单（Mission/语言/…/Forbidden paths） | 加一行「DOC-SYNC 负责人与矩阵位置」 | 与既有 preflight 字段同构，不引入新机制 | 可选 |
| 14 | `assets/templates/VERIFY_PLAN.md:1-13` | 只有 `Accepted` / `Required changes` / `Acceptance tests` | 在 `:11` 前加 `Doc impact (matrix ref):` + 在 `:12` 的放行判断里含 doc 条件 | 放行判断（yes/no）就在这个模板里，缺它闸门落不了地 | 必改 |
| 15 | `assets/templates/EVIDENCE.md:1-13` | 头部块含 Tests / Artifacts / Scope deviation | 加 `Doc changes:`（矩阵行号或链接） | 证据模板是合并后唯一留痕处 | 必改 |
| 16 | `assets/templates/TEAM_CHARTER.md:32-37` | Quality：Required review / CI / Post-merge / WIP | 加 `Doc sync owner:` + `Doc impact matrix:` | 章程是每 Mission 一次性配置，适合声明责任人 | 必改 |
| 17 | `agents/mission-owner.md:10-19` | Owner 职责（编排、scope、证据） | 加「未记录 DOC-SYNC 不得进入合并；越权缩短视为 scope 变更」 | 4 个 agent 文件是 CodeBuddy/DSH 的真实入口，SKILL 之外的第二权威 | 必改 |
| 18 | `agents/mission-developer.md:9-13` | Parent Developer 职责 | 加矩阵产出与「不改理由」要求 | 同上 | 必改 |
| 19 | `agents/mission-reviewer.md:10-14` | Review 职责 | 加独立反查（不得只复述开发者矩阵） | 同上 | 必改 |
| 20 | `agents/mission-subagent.md:10-14` | Sub-Agent 只向父 Developer 汇报 | 加一句「发现文档影响只上报父 Developer，不自行改文档」 | 防止 Sub-Agent 越权改对外文档 | 必改 |
| 21 | `docs/playbook.html:55-68` | TOC 14 项，最后 `:68` `#subagents` | 加 `<a href="#docsync">15 文档同步闸门</a>`；同时新增 `<section id="docsync">`（`check_playbook` 要求锚点有 id） | TOC 与 section 必须成对，否则 CI 失败 | 必改 |
| 22 | `docs/playbook.html:249` | 「硬门禁：没有 Decision 和 Verify Plan…」 | 补「没有已记录的 DOC-SYNC 矩阵，不合并到主分支」 | 这是对外规范里唯一用「硬门禁」措辞的地方 | 必改 |
| 23 | `docs/playbook.html:162` | INTEGRATE 步骤卡「在目标主分支做组合回归」 | 补「+ 文档影响矩阵复核」 | 阶段卡片是最常被扫读的位置 | 必改 |
| 24 | `docs/playbook.html:353-397` | §11 可复用模板 4 个（Charter/Packet/Evidence/Close） | 加 DOC_SYNC 模板片段 | 模板节是读者抄格式的地方 | 可选 |
| 25 | `README.md:69` | 「硬约束有两条：…DECISION 与 VERIFY-PLAN…；…回归结果…」 | 改为「三条」，插入文档同步一条 | 首屏价值区的硬约束是产品承诺，不能与规范不一致 | 必改 |
| 26 | `README.en.md:71` | 「Two hard constraints: …」 | 同步为三条 | 中英镜像必须一致 | 必改 |
| 27 | `README.md:9-11` / `README.en.md:11-13` | 三条价值 bullet（批准后才动手/评审在前/零运行时） | 可选加「文档不落后」第 4 条 | 会改首屏结构，收益低于成本 | 可选 |
| 28 | `CONTRIBUTING.md:7-8` | 规则 2「Update the Skill, templates, and platform adapters together」 | 扩写为：行为/协议变更必须同时更新矩阵列出的全部位置，并在 PR 里贴矩阵 | 已有最接近的纪律条款，只差可执行清单 | 必改 |
| 29 | `CONTRIBUTING.md:39-48` | 「文档纪律」6 条（`:44` 固化 tarball/两条 npx） | 追加第 7 条：合并前跑 DOC-SYNC 反查 | 文档纪律是贡献者的实际操作清单 | 必改 |
| 30 | `CHANGELOG.md:5-21` | `[Unreleased]` 的 Added/Changed | 加 DOC-SYNC 条目（并在同条目记 0be8ce4 hiring 的补记，见 C2） | 这是「对外可见变更」的唯一清单 | 必改 |
| 31 | `docs/faq.md:31-33` | Q8「它能替代人工评审吗？」 | 新增 Q：文档没跟着改会怎样 / 谁来查 | FAQ 是「闸门被质疑」的第一落点 | 必改 |
| 32 | 新增 `references/doc-sync.md`、`assets/templates/DOC_SYNC.md` | — | 定义矩阵列、反查规则、分档策略 | Objective 已声明这两个新文件 | 必改 |
| 33 | `docs/quickstart.md`、`docs/index.html:85-99` | 三条性质 / 步骤 5 验收 | 可选同步 | **越界**：不在 `mission.json:24-43` allowed_paths，需 scope 变更 | 越界 |
| 34 | `locale/zh.json:4`、`locale/en.json:4` | meta.description 三条工作线 | 不建议动 | **越界**：locale/ 在 forbidden_paths（`mission.json:51`） | 越界 |

汇总：必改 17 个既有文件 + 2 个新增文件；可选 4 处；越界 2 类（不得动）。

## C. 与 0be8ce4（hiring 协议）的兼容性

### C1 边界/流程/字段是否冲突

- **不冲突，但插入位置敏感。** `SKILL.md:47-50` 是连续 4 条 hire 规则，`operating-model.md:69-78` 是独立一节。若把 DOC-SYNC 边界插在 `:47` 之前或 `:48` 中间，hiring 的 4 条会被切成两段，读起来像「其中 2 条只约束 DECISION」。裁定：插在 `:50` 之后（列表末尾）。
- **字段层不重叠。** hiring 用 `hiring_policy`/`hires`；DOC-SYNC 不新增 manifest 字段（被 schema 的 `additionalProperties: false` 与 `validate_mission.py:85-90`/`:631-632` 拒绝，见 E）。因此不存在「同一字段两种语义」的冲突。
- **证据落点不同但兼容。** hire 的证据固定在 `hires[].evidence`（`mission-reference.md:217`）；DOC-SYNC 的证据应落在 `EVIDENCE.md` + 矩阵，二者可互相引用，不需要合并。
- **报告链不冲突。** Specialist 只向 Owner-Agent 报告（`SKILL.md:48`）；DOC-SYNC 的责任链是 Developer 产出、Review 反查、Owner-Agent 放行，Specialist 不进入这条链，只需在 `doc-sync.md` 里写一句「hire 的交付物若含对外可见改动，由接收人并入矩阵」。

### C2 DOC-SYNC 是否应覆盖 hire 产生的改动：**必须覆盖**

0be8ce4 改了 10 个文件、1272 行，但对外文档零改动。实测缺口（这就是要用闸门拦住的同类漏项）：

| 应改未改 | 证据 |
|---|---|
| `docs/playbook.html` | 全节无 hire/specialist；§14 仍只讲 Sub-Agent，且 `:467-468` 的 `test_specialist`/`docs_specialist` 与 hire 命名撞车 |
| `CHANGELOG.md:5-21` | `[Unreleased]` 无 hiring 条目 |
| `README.md:9-11`、`README.en.md:11-13` | 三条价值/能力未提可雇佣临时专家 |
| `CONTRIBUTING.md:7-13` | 未把 `HIRE.md`/`assets/roles/` 列入「一起改」清单 |
| `docs/faq.md` | 无「能不能雇一个 UI 专家」 |
| `locale/*.json` | 描述仍只有三条工作线 |
| `agents/*.md` | 未新增 specialist agent（与 E 的 CI 关闭集合一致；是有意还是遗漏：**未验证**，建议 Owner 裁定） |

结论：矩阵的第一行必须固定为「协议/契约变更」，并把 0be8ce4 的 10 个文件作为 dry-run 样本 —— 否则 DOC-SYNC 只覆盖「代码 diff」，这次同类漏项会重演。

## D. 术语与命名裁定建议

| 候选 | 裁定 | 理由 |
|---|---|---|
| `DOC-SYNC` | **采用**，作为事件类型与闸门名（全大写连字符） | `git-workflow.md:33` 明确要求「same hyphenated spellings」，且现有 token 是 `VERIFY-PLAN`/`OWNER-APPROVAL` 风格 |
| `DOC-IMPACT` | 采用，但**只作矩阵标题**，不注册为第二个事件类型 | 两个 token 会稀释检索；一个事件 + 一个工件名足够 |
| label `doc-sync` | 不写进协议强制项，只写「若平台用 label，用 `doc-sync`」 | `git-workflow.md:9`/`:33` 只有 scoped labels 与事件类型，没有小写 label 词表；平台侧是否已有同名 label：**未验证**。避免引入未验证的硬依赖 |
| 产品经理 = Discovery | 写成「产品经理（由 Discovery 工作线承担）」，**不得写成新角色/新 agent** | `check_package.py:376-384` 的 agent 名是关闭集合（4 个），`check_files:134-137` 也只列 4 个；与 `mission.json:66` 的 non_goals 一致 |
| 文件命名 | `references/doc-sync.md`（连字符，同 `git-workflow.md`）、`assets/templates/DOC_SYNC.md`（下划线，同 `VERIFY_PLAN.md`/`TEAM_CHARTER.md`） | 沿用现有两套命名惯例 |

## E. CI/打包硬约束（改这些文件时不能破坏什么）

1. **不得新增 `agents/*.md`**：`check_package.py:376-384` 用 `found_agents != expected_agents` 判定，第 5 个文件直接 fail；`scripts/install_codebuddy.py:21` 的记忆块写死 4 个角色名，`:69` 用 `glob("*.md")` 会把它复制进目标目录。
2. **playbook 锚点成对**：`check_package.py:211-223` 收集所有 `href="#x"` 与 `id=`，任何无目标锚点即 fail；新增 §15 必须同时改 TOC（`:55-68`）与 `<section id>`。
3. **README 两处字符串不能动**：`check_version_docs:171-182` 要求含 `dsh-agent-mission-team-0.4.0.tgz`；`check_cli:502-513` 要求含 `npx -y github:OOOm/agent-mission-team install` 与 `… update`。`CONTRIBUTING.md:44` 已把这条固化为纪律。
4. **打包清单**：`package.json:38-42` 的 `files` 含 `references/`、`assets/`、`docs/`，所以新增 `doc-sync.md`/`DOC_SYNC.md` 自动入包（不需要改白名单），当前 `npm pack` 44 files → 预期 46。`check_packed_files:445-474` 的 required 集不含模板，**新增模板不会被 CI 强制**（缺口，靠 F 的人工/反查补）。
5. **`check_files:124-149` 不含模板**，`check_init:641-650` 只校验 6 个渲染产物 → 新模板不需要改 `init_mission.py`（也改不了，`skills/agent-mission-team/scripts/` 是 forbidden）。
6. **locale 不必动且不能动**：`check_dsh_bundle:246-255` 只校验 `meta.title/description` 非空；DOC-SYNC 不改插件描述。
7. **manifest 字段被封死**：`mission.schema.json` 的 `quality_gates` 是 `additionalProperties: false`（仅 review/ci/post_merge/commands），`validate_mission.py:85-90` + `:631-632` 会拒绝未知字段 → `doc_sync_required` 之类字段**不可加**。这恰好与 `mission.json:65` 的 non_goals 一致：闸门只能是协议文本 + 模板。

## F. 可验证方式（不新增脚本）

```bash
# 1 基线包校验（已实测 0be8ce4: exit 0, 3.0s）
python3 scripts/check_package.py
# 2 打包与文件数（预期 44 + 2 个新文件）
npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run
# 3 新锚点成对（check_playbook 已覆盖全员，这里只确认新增那条）
grep -n 'href="#docsync"\|id="docsync"' docs/playbook.html
# 4 token 覆盖：每个必改文件至少命中一次（期望输出每文件 ≥1）
grep -rc "DOC-SYNC" README.md README.en.md CONTRIBUTING.md CHANGELOG.md docs/faq.md \
  docs/playbook.html skills/agent-mission-team/SKILL.md \
  skills/agent-mission-team/references/{operating-model,git-workflow,agent-prompts,doc-sync}.md
# 5 中英一致：两处都非 0，且硬约束条数一致
grep -c "DOC-SYNC" README.md README.en.md
grep -n "硬约束" README.md; grep -n "hard constraints" README.en.md
# 6 负向：agent 数必须仍是 4；forbidden 路径零改动
ls agents/*.md | wc -l
git status --porcelain locale package.json scripts/check_package.py \
  skills/agent-mission-team/scripts skills/agent-mission-team/references/mission.schema.json
# 7 playbook 编号 01..15 连续无重复
grep -o '<a href="#[a-z]*">[0-9][0-9]' docs/playbook.html | grep -o '[0-9][0-9]$' | tr '\n' ' '
```

反查规则（Review 执行，命中即 blocking）：

1. 对 `git diff --name-only 0be8ce4..HEAD` 的每个文件，在矩阵里必须找到一行；找不到 → REVISE。
2. 矩阵每行必须给「已更新链接」或「不改理由」；两者皆空 → REVISE。
3. 抽 3 个 diff hunk 反查矩阵是否提到对应文档位置（防止矩阵写得很全但内容空转）。
4. 第 6 条负向检查非空 → 直接 REJECT（越界改 forbidden 路径）。
5. 复述一致性：`docs/playbook.html:249`、`README.md:69`、`README.en.md:71`、`git-workflow.md:46-53` 四处的放行条件必须语义一致。

## G. 风险与反对意见

1. **弱强制，靠自觉**：不新增脚本 ⇒ 没有任何机器检查能发现「矩阵没写」。缓解：把「矩阵行缺失」写成 `git-workflow.md:46-53` merge conditions 的一条（比写在 SKILL 边界更贴近「放行」这个动作），并让 Review 的反查结论直接进 `VERIFY_PLAN.md` 的 yes/no（`:12`）。
2. **A0/纯文档 Mission 是否也要跑**：要跑，但分档。A0/Fast Lane 允许「一行矩阵 + 不改理由」（对应 `operating-model.md:84` 的 Fast 行），Shaped/Governed 跑全量。否则会出现「改了 README 还要写矩阵说明自己改了 README」的空转。
3. **小改动过度**：一行 bugfix 也要矩阵 ⇒ 变成填表仪式，最终全员绕过。缓解：以 diff 文件数分档 —— ≤2 文件且无对外可见行为时，矩阵可退化为一行结论 + Review 抽查，并在 `doc-sync.md` 里写明退化条件。
4. **阶段计数漂移**：若新增第 9 阶段，`README.md:60`、`README.en.md:62`、`docs/playbook.html:51` 三处「8」会不一致，而这三处都不在本轮 allowed_paths 的必改清单里。缓解：DOC-SYNC 定位为 Integrate(7) 的子步骤，阶段总数不变。
5. **hiring 段落被切断 / 命名撞车**：`SKILL.md:47-50` 的连续 4 条与 `playbook.html:467-468` 的 `test_specialist`/`docs_specialist` 都容易被新内容挤压或混读。缓解：插入点固定在 `:50` 之后；DOC-SYNC 全篇不引入 `specialist` 一词，只用「Discovery / Parent Developer / Review / Owner-Agent」四个既有称谓。
6. **闸门变成文档团队的自我装饰**：矩阵由开发者填写、开发者自评「无影响」，Review 只看格式。缓解：反查必须从 diff 出发（随机 3 个 hunk），而不是从矩阵出发。

## H. 一句话结论

最小可行落点 = **不动阶段总数、不加 manifest 字段、不新增 agent 文件**：新增 `references/doc-sync.md` + `assets/templates/DOC_SYNC.md`，在 `SKILL.md:50` 后加一条边界、`operating-model.md:44/54` 与 `git-workflow.md:33/46-53` 各补一句合并前置，`VERIFY_PLAN`/`EVIDENCE`/`TEAM_CHARTER` 各加一个字段，`agents/*.md` 四个文件文本增补，playbook 加 §15 + TOC + `:249` 硬门禁、README/README.en 两条改三条、CONTRIBUTING/CHANGELOG/FAQ 各一条。
