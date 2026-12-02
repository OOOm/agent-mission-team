# Changelog

本文件记录对外可见的变更。格式参考 Keep a Changelog 1.1.0 的组织方式，版本号遵循语义化版本；日期为 ISO-8601。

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
