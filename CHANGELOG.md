# Changelog

本文件记录对外可见的变更。格式参考 Keep a Changelog 1.1.0 的组织方式，版本号遵循语义化版本；日期为 ISO-8601。

## [Unreleased]

### Fixed

- 枚举类型崩溃：枚举字段收到非字符串（如数组）时，`validate_mission.py` 现在报可读的类型错误而不是崩溃。
- `mission_id` 路径穿越：含 `..`、路径分隔符或盘符的 ID 可把文件写出 Mission 目录；现在限定 `^[A-Za-z0-9][A-Za-z0-9_-]*$`、3–64 字符，`init_mission.py` 落盘前先自检。
- 闸门文件只校验路径：`flow.dedup_check`、`hires[].brief`、`delivered` 的 `evidence` 现在要求文件存在；Mission 离开 `draft` 后还会读取 `DEDUP-CHECK` 里的 `Verdict:` 与 `Checked at:`。
- `update --force` 空操作：本地 `link:` 安装加 `--force` 时会真正改为 `add` 默认源（或 `--source` 指定的源）。
- CodeBuddy 安装器自毁：`--target` 指向仓库根时直接拒绝，文件替换改用 staging 目录，不再先删后拷。
- schema 关键字不生效：`check_package.py` 现在实现 schema 用到的全部关键字，对未实现的关键字 fail-closed，不再静默放过。

### Changed

- 闸门从「只校验路径形态」改为「要求文件存在」；非 `draft` 的 Mission 还要求 `Verdict:` 与 `Checked at:` 已填。
- `package.json` 的 `files` 由 `docs/` 整目录收窄为 7 个已跟踪的 `docs/` 文件；新增 docs 文件不再自动入包，需手动加白名单。
- `npm test` 现在同时跑 `check_package.py` 与 `unittest discover`；CI 增加单测步骤。
- 以上修复取代 0.6.0 的 `### Known` 条目：闸门不再只校验路径形态，0.6.0 的发布状态也已更新。
- `missions/` 从 `.gitignore` 移除并纳入版本控制（入库前已脱敏本机绝对路径）；Mission、Decision、Evidence 现在可在干净 clone 中核对，`check_package.py` 的 `check_missions()` 也因此成为 CI 级回归。`missions/` 仍不进 npm 包。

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
