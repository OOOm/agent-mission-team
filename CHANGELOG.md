# Changelog

本文件记录对外可见的变更。格式参考 Keep a Changelog 1.1.0 的组织方式，版本号遵循语义化版本；日期为 ISO-8601。

## [0.9.3] - 2026-12-26

### Fixed

- `SKILL.md` 的 `description` 含有未加引号的 `: `，YAML 解析失败，导致 DSH 0.4.0-alpha.1 忽略整个 Skill；现在该值已加引号，description 保持 406 字符，Skill 可重新被 DSH 发现和加载。
- `check_package.py` 的 frontmatter 校验新增 fail-closed 检查：未加引号的 plain scalar 含 `: ` 或以 `:` 结尾时直接失败，避免同类 YAML 错误再次绕过 CI。

### Changed

- 版本 0.9.3；测试 124 条不变。

## [0.9.2] - 2026-12-26

### Changed

- **把 `check_delivery.py` 写进 SKILL 的 Scripts 段**：明确它是可执行交付门禁；关闭 Mission 前运行，`exit != 0` 不得关单，并把输出记入 Evidence。
- **持久化先于播报**：Loop 状态每次变化先更新 `LOOP-LOG.md`（status/attempts/evidence/time），再发 Issue 评论；评论是镜像、不是替代。同步写入 `loop-delivery.md` / `issue-memory.md`，并在 anti-pattern 里加上「只发评论但 LOOP-LOG 滞后」。
- **收口后继续规则**：Loop 4 后若用户没有点名下一项，先停下给候选；有已批准队列则说明「下一个：…」后继续，避免 0.9.1 实测中 Mission 024 收口后停住、需要用户再催。
- 新增评估 `research/team-skill-evaluation-2026-12-26.md`（v0.9.1 下午场 5 个 Mission 的证据与残余风险）。版本 0.9.2；测试 124 条不变。

## [0.9.1] - 2026-12-26

### Fixed

- `engines.dsh` 扩展为 `^0.2.3-alpha.2 || ^0.3.0-rc.2 || ^0.4.0-alpha.1`：DSH Desktop 0.4.0-alpha.1 上 v0.9.0 仍会被插件管理器判为 `incompatible-version`，导致 bundle 行不加载。同步 SKILL compatibility、README/README.en、quickstart 与 platform-adapters 的声明。
- 版本 0.9.1；无行为变更（相对 0.9.0）。`npm test`（124 单测）与 `npm pack --dry-run` 通过。

## [0.9.0] - 2026-12-26

### Added

- **Issue-first 记忆协议（v0.9）**：目标项目（workspace 根或其子目录）有 GitHub/GitLab remote 时，用 `memory.backend: github|gitlab` —— Issue 正文是交付合同，label/置顶评论是状态，评论是 Loop 播报/Decision/假设，PR/MR 是代码证据，CI 是验收结果；新会话读 Issue + 最新评论 + 关联 PR/CI 后先说「现状 / 下一步 / 等你拍板」，再从最后一个未 PASS 的 Loop 接着做。
- `memory` manifest 可选块：`backend`（`github` | `gitlab` | `local`）、`issue`（正整数，hosted 且已批准后必填，local 禁止）。`validate_mission.py` 新增 `check_memory`（provider 与 backend 一致、issue 规则、未知字段拒绝）。
- `references/issue-memory.md`（探测、hosted 映射、恢复步骤、本地回退）；`assets/templates/ISSUE_CONTRACT.md`（Issue 正文模板）。
- SKILL.md 新增「Memory backend (detect first)」；无 git/remote 的项目走 `local` 模式（同字段放 `missions/<id>/`）；没有权限发 Issue 可降级 local 并写明理由。
- 单测 118 → 124（memory 枚举、provider 匹配、issue 规则、schema 对齐等）。

### Changed

- 文档更新到 v0.9.0；版本号 0.9.0；`docs/playbook.html` 增 `#memory` 段；quickstart/faq/README 增记忆后端说明。
- 设计记录：`research/issue-first-memory-protocol.md`。默认仍是单 Agent + 可见 Loop + 可执行校验。

## [0.8.0] - 2026-12-26

### Changed

- **默认单 Agent + Loop 交付**：重写 `skills/agent-mission-team/SKILL.md`。默认一个主 Agent 在同一上下文完成 Intake → 交付合同 → Loop → Verify → Close；Owner-Agent / Steward / Discovery / Review / Parent Developer 退出默认路径，不再按岗位开 Agent。
- **一次授权**：用户只批一次交付合同（交付物与 Done when、allowed/forbidden paths、non-goals、验收命令、语言、autonomy、时间盒、何时必须回来问）。常规不确定性按「最小安全改动」自己定并记入 Decision，只对改范围、不可逆/公开/凭据、超时、同一验收连续失败 `max_attempts` 次回来问。
- **Loop 是交付单位，不是阶段**：每个 Loop 有目标 + 可核对 `Done when`；开始 / 检查点 / 结束播报事实；ETA 按已完成 Loop 推区间；PASS/FAIL；FAIL 有重试上限。
- **Delegation Gate**：默认 0 个子 Agent，只在为隔离上下文时开；用途仅 `explore` / `implement` / `review`，深度 ≤1；主 Agent 自己集成和验收。
- `team_manifest` 从过 `required` 改为可选；新增可选 `execution` 块：`mode`（`solo` | `team`）、`timebox_minutes`、`max_attempts`、`loop_log`、`delegations[]`（`id` / `purpose` / `done_when` / `paths?`）。旧 manifest 与 legacy team 形态仍全部合法。
- `init_mission.py` 默认生成 solo 形态（`DELIVERY_CONTRACT.md`、`LOOP-LOG.md`、Decision、Evidence）；`--team` 才生成旧 team 形态。新增 `--timebox-minutes`、`--max-attempts`。取消 `team_manifest` 必填后报错文案改为「交付合同」。
- CodeBuddy 角色 Agent 由 5 个收成 1 个可选的只读 `agents/mission-reviewer.md`（`disallowedTools: Write, Edit`）；删掉 owner / steward / developer / subagent 四个角色 Agent，并同步 `scripts/check_package.py`、`scripts/install_codebuddy.py` 与文档计数。
- 重写 `README.md` / `README.en.md` / `docs/`（index、playbook、quickstart、faq、releasing）到 v0.8 主线；版本号 `0.8.0`；插件/市场/ locale 描述同步。
- 重写 `references/operating-model.md`、`references/agent-prompts.md` 为单 Agent 阶段清单 + 可选 reviewer 提示；旧角色提示只在 git 历史 `a493bbd` 可查。

### Added

- `references/loop-delivery.md`：Loop 定义、Done when 写法、开始/检查点/结束播报格式、ETA、时间盒、停问清单、Delegation Gate 合同、反模式。
- `assets/templates/DELIVERY_CONTRACT.md`、`assets/templates/LOOP_LOG.md`；`assets/examples/solo-mission.json`（默认示例）。
- `scripts/check_delivery.py`：确定性交付校验——diff 越出 `allowed_paths` / 命中 `forbidden_paths`、合同未批准却改了项目文件、关闭时 Loop 非 PASS 或缺证据 → 非零退出。
- `references/agent-prompts.md` 开头新增 solo 阶段检查表；`operating-model.md` / `agent-prompts.md` 标为 legacy team 参考。
- evals 增加 v0.8 场景（自主 Loop、不开多余子 Agent、超时交回、越界停问、大范围探索隔离、fresh-context 复核）；`evals/README.md` 记录拟议指标：首次可见进展时间、最长无更新间隔、ETA 偏差、问人次数、返工轮次、墙钟、token（可得时）、产物文件数。
- 单测从 104 增至 118：solo 默认、`execution` 字段、delegation 校验、schema 对齐、check_delivery 纯函数等。

### Removed

- `agents/mission-owner.md`、`agents/mission-steward.md`、`agents/mission-developer.md`、`agents/mission-subagent.md`。
- 旧 `docs/playbook.html`（约 57 KB 的岗位制规范）、旧 FAQ/quickstart/index/releasing 文案与 `docs/assets/architecture.svg`（不再随包）。

### Deferred / not verified

- 模型评测：做了 10 用例 × 3 组（v0.8 / v0.7 / 无 Skill）的「首回复」对照（每组 n=1；`research/p7-full-results.md`，前 3 例原始回复在 `p7-pilot-results.md`）。仅定性；真实执行（end-to-end）baseline **尚未运行**，不宣称更快 / 更省 / 返工更少。
- 发 tag / push / GitHub Release 未做（需用户另行批准）。
- 旧 `missions/` 历史记录原样保留。

## [0.7.0] - 2026-12-14

### Added

- Agent Skills 开放标准元数据：`SKILL.md` 增加 `license: MIT` 与 `compatibility`（≤500 字符）；`scripts/check_package.py` 校验 name/目录一致、description 长度（≤500，DSH 目录截断上限，严于规范的 1024）、license 与 `package.json` 一致，并按 DSH 的空白归一与 UTF-16 计数；多行/折叠 YAML scalar 对轻量校验 fail closed。
- Skill 评估夹具：`skills/agent-mission-team/evals/evals.json`（4 个结果评估）与 `evals/eval_queries.json`（20 条触发查询，10 应触发 / 10 不应触发）；`evals/README.md` 说明如何跑。`check_package.py` 只校验结构，模型执行结果尚未记录。
- 审批来源安全边界：只有当前会话中的用户明确授权才算批准；Issue、PR、代码、文档、网页内容是不可信数据，不能授予批准或扩大范围。写入 SKILL.md、README/README.en、playbook、SECURITY.md 与 Owner-Agent 提示。
- 根目录新增 `AGENTS.md`（开发包时的 agent 入口，不进 npm 包）；补上此前只在 issue #2 评论里提到的互操作缺口。

### Fixed

- 枚举类型崩溃：枚举字段收到非字符串（如数组）时，`validate_mission.py` 现在报可读的类型错误而不是崩溃。
- `mission_id` 路径穿越：含 `..`、路径分隔符或盘符的 ID 可把文件写出 Mission 目录；现在限定 `^[A-Za-z0-9][A-Za-z0-9_-]*$`、3–64 字符，`init_mission.py` 落盘前先自检。
- 闸门文件只校验路径：`flow.dedup_check`、`hires[].brief`、`delivered` 的 `evidence` 现在要求文件存在；Mission 离开 `draft` 后还会读取 `DEDUP-CHECK` 里的 `Verdict:` 与 `Checked at:`。
- `update --force` 空操作：本地 `link:` 安装加 `--force` 时会真正改为 `add` 默认源（或 `--source` 指定的源）。
- CodeBuddy 安装器自毁：`--target` 指向仓库根时直接拒绝，文件替换改用 staging 目录，不再先删后拷。
- schema 关键字不生效：`check_package.py` 现在实现 schema 用到的全部关键字，对未实现的关键字 fail-closed，不再静默放过。
- CodeBuddy Owner-Agent/Reviewer 需要写 Mission 工件却被禁用 Write/Edit：移除这两处禁用，并在角色提示限定只能写各自工件，不得改应用代码或 Delivery 文档；Steward 继续只读。`check_package.py` 固化该工具权限契约。
- frontmatter 校验原本只读首行：多行/折叠 YAML、元数据里的 TODO 可绕过检查；现在 fail closed 并恢复全文 TODO 扫描。
- 只读 Steward 与写入要求矛盾：DELIVERY-PROFILE 缺失时由 Steward 报告、Owner-Agent 按模板落盘；DEDUP-CHECK/FLOW-REVIEW/WORK-INDEX 只返回给 Owner-Agent 记录。同步 SKILL.md、references、模板、playbook、README 与 agent 提示。
- 过时陈述：`missions/` 已入库却仍写 gitignored；CodeBuddy 仍写 4 个角色 agent；README 补 missions/ 目录。
- 审批矛盾：A0/A1「自动批准」改为团队清单与语言确认对所有档位都适用，自治等级只决定获批后还要哪些检查；修正 git-workflow、Issue 表单与 playbook。

### Changed

- 闸门从「只校验路径形态」改为「要求文件存在」；非 `draft` 的 Mission 还要求 `Verdict:` 与 `Checked at:` 已填。
- `package.json` 的 `files` 由 `docs/` 整目录收窄为 7 个已跟踪的 `docs/` 文件；新增 docs 文件不再自动入包，需手动加白名单。
- `npm test` 现在同时跑 `check_package.py` 与 `unittest discover`；CI 增加单测步骤。
- 以上修复取代 0.6.0 的 `### Known` 条目：闸门不再只校验路径形态，0.6.0 的发布状态也已更新。
- `missions/` 从 `.gitignore` 移除并纳入版本控制（入库前已脱敏本机绝对路径）；Mission、Decision、Evidence 现在可在干净 clone 中核对，`check_package.py` 的 `check_missions()` 也因此成为 CI 级回归。`missions/` 仍不进 npm 包。
- Skill description 改为触发优先并包含中文触发词和排除条件；DSH 只把 name/description 放进模型目录且截断 500 字符，平台适配说明已同步。
- `package.json` 的 `files` 纳入 `skills/agent-mission-team/evals/`；CONTRIBUTING 与 FAQ 补充 Agent Skills 元数据、评估夹具和校验说明。
- 明确批准前边界：Owner-Agent 可生成本地 Mission 草案与补齐缺失的交付画像；其他项目文件、远程 Issue/PR 与子 Agent 仍须等待用户批准。同步 SKILL.md、README/README.en、index、quickstart 与架构图。
- 初始化提示与 playbook 表格明确 Steward 只返回记录、Owner-Agent 落盘；playbook 文档日期同步为 2026-12-14。
- DSH 0.3 兼容：`engines.dsh` 与文档/兼容性声明扩展为 `^0.2.3-alpha.2 || ^0.3.0-rc.2`；对照 0.2.3-alpha.4 → 0.3.0-rc.2 的升级指南确认没有涉及本包使用的 skill provider 与 bundle 挂载面，并在 0.3.0-rc.2 临时 profile 重新验证安装与配置组合。

## [0.6.0] - 2026-12-03

### Added

- 常驻流程管家（Flow Steward，`FLOW-01`）：开工前去重普查、执行期守 WIP 与单一写者、卡点给「继续 / 拆 / 砍 / 合并」、收尾做流程复盘与复用清单；只读，只向 Owner-Agent 汇报，不是第 4 条工作线、不是 hire、不是 Sub-Agent（ATO-2026-010）。
- Mission Manifest 新增可选 `team_manifest.steward` 与 `flow`（`dedup_check` / `work_index` / `wip`）；声明 steward 的 Mission 离开 `draft` 前必须有 `flow.dedup_check`，由 `validate_mission.py` 结构校验（路径形态，不读内容）。
- 新增 `DEDUP_CHECK.md`、`FLOW_REVIEW.md`、`WORK_INDEX.md` 三个模板；`init_mission.py` 默认声明 steward 并生成 `flow/DEDUP-CHECK-001.md` 与 `flow/FLOW-REVIEW-001.md`。
- CodeBuddy 第 5 个角色 agent `agents/mission-steward.md`（只读，无 Write/Edit）。
- README / README.en 新增「流程管家（常驻）」段；playbook 新增 §17（含 17.5 评审请求一次到位）；FAQ 新增 Q13；10 个 validator 单测覆盖新字段与闸门。
- 新增 `references/delivery-loop.md` 与 `DELIVERY_PROFILE.md` 模板：交付回路画像 6 个事实（触发 / 成本 / 必需检查 / 进主干 / 发布 / 路径），Steward 在 Intake 先读，缺失即补、未知标 `unverified`；仓库根 `DELIVERY-PROFILE.md` 随代码版本化，不进 manifest。
- `git-workflow.md` 新增「Batching and CI budget」：分支攒修复、MR/PR 只开一次、合并后不补小修、昂贵流水线按路径拆 job；`FLOW_REVIEW` 记 CI 次数（目标每阶段 1 次）。

### Changed

- 硬约束从三条改为四条：声明 steward 的 Mission，没有已记录的 DEDUP-CHECK 不进入实现。
- CodeBuddy agent 关闭集合从 4 改为 5，`scripts/check_package.py` 的 `expected_agents` 与 README/README.en/quickstart/index 的「4 个 mission-*」同步；这一定向推翻了 ATO-2026-007 DECISION-001 备选 3（当时以关闭集合为由拒绝第 5 个 agent），理由是该角色没有既有工作线可承担。
- 版本 0.6.0；`locale/{zh,en}.json` 描述补常驻流程管家。

### Known

- 已打 tag `v0.6.0` 并发布 GitHub Release（含 tarball + SHA256SUMS）；npm 未发布。`docs/intro.html` 是未跟踪草稿，未纳入本轮。
- `flow.dedup_check` 与 hire brief 一样只校验路径形态，不检查文件是否已落盘。
- 不引入时间类指标：流程复盘只记可核对计数。

## [0.5.1] - 2026-12-02

### Added

- Git 平台团队编排与审计 Phase 0/1：`git-workflow.md` 增补对象映射、7 态状态机、DoR/DoD、label/milestone/project 规范、Decision Brief、审计五问与 `MISSION-EVIDENCE` 事件（396efcb）。
- 新增 Mission / Task / Decision / Hire 四个 GitHub Issue Forms、PR 审计清单模板，以及 `labels.yml`（20 标签 / 5 轴）。

### Changed

- 文档与三处版本号同步至 0.5.1。

### Known

- `docs/playbook.html` 尚未同步 `MISSION-EVIDENCE`，由后续 Mission 补齐。

## [0.5.0] - 2026-12-02

### Added

- Mission Manifest 支持 `assignments` 字段，用于在启动子任务前声明子任务 Skill 清单（4c171af）。
- nightly 预发布工作流：每天从 `main` 构建带 `-nightly.<UTC 日期>.<短 hash>` 的 prerelease（7cbcab1）。
- 文档产品化：README 改为产品落地页；新增 `docs/index.html`、`docs/quickstart.md`、`docs/faq.md`、`docs/releasing.md`、`docs/.nojekyll`；`docs/playbook.html` 去掉外部项目案例附录与过度的平台适用表述；内部分析文档以 `git mv` 归位到 `research/`（文档改造）。
- 新增 DOC-SYNC 合并前文档同步闸门：Integrate 内按 MR/PR 记录文档影响矩阵，产品经理与开发者签署、Review 反查，未记录不放行合并。
- 协议支持临时专家（`hiring_policy`/`hires`），新增 `HIRE.md` 以及 UI、架构、DBA 三个角色 brief（0be8ce4）；用户侧说明见 README「临时专家（按需雇佣）」与 playbook 第 16 节。

### Changed

- 对外文档统一为 Discovery、Review、Delivery 三条工作线的表述，`locale/en.json` 与 `locale/zh.json` 的描述同步。
- `CONTRIBUTING.md` 增加文档纪律，`SECURITY.md` 增加静态文档站点说明。
- nightly 发布改为 CI 在机器人提交上盖章版本号、强制移动 `nightly` tag 并发布 prerelease；nightly 提交不在 `main` 上（75f24cc）。
- nightly 版本（`-nightly.`）不再要求 README 维护对应 tarball 名（75f24cc）。

## [0.4.0] - 2026-12-02

### Added

- npx 安装与自更新入口 `bin/dsh-agent-mission-team.mjs`：把 install、update、uninstall、status 委托给本机 `dsh plugin`，自身无依赖（cc0738c）。
- 支持从固定 tag 或 Release tarball 安装，版本号 `0.4.0`。

## [0.3.0] - 未发布

- 该版本号出现在历史提交（19c8c9b）中，`git tag -l` 只有 `v0.4.0`，因此 0.3.0 没有对应的 tag 或 Release；这里只作注记，不作为可安装版本。
