# Work Index

仓库级 Mission 索引。Steward 在 Intake 先读这里，Close 时补行。本文件属于仓库状态，不是 Mission 状态，也不是批准。

| Mission | Title | Status | Decisions | Reusable output | Notes |
|---|---|---|---|---|---|
| ATO-2026-001 | Agent Team OS 企划借鉴评估与 MVP 验证方案 | review | DECISION-001 | `research/agent-team-os-*`（评估与计划） | manifest status 停在 `review`，Git 上未见后续合并记录；未核实是否已结项 |
| ATO-2026-002 | Mission Manifest 的 Skill 清单协议 | closed | DECISION-001 | `assignments` 字段契约（`references/mission-reference.md`） | 后续 Mission 直接引用字段表，未重写 |
| ATO-2026-003 | 3 任务串行 vs 并行基准 | closed | DECISION-001 | `.bench/` 测量结果与 `reports/BENCHMARK-001.md` | 结论：不加调度器；不要重跑同一基准来「再确认」 |
| ATO-2026-004 | 文档产品化：让首屏讲清价值 | closed | DECISION-001, DECISION-002 | `docs/index.html`、`docs/intro.html` 草稿、README 落地页结构 | intro.html 未跟踪，未入版本库 |
| ATO-2026-005 | 临时专家雇佣协议（Specialist Hiring） | closed | DECISION-001 | `hiring_policy`/`hires` 契约、`HIRE.md`、`assets/roles/*` | 用户文档缺口由 008 补齐 |
| ATO-2026-006 | UI Specialist dry run | closed | DECISION-001 | `hires[]` 的 dry run 证据 | 只验证流程，不产生产品代码 |
| ATO-2026-007 | DOC-SYNC：合并前文档同步闸门 | approved | DECISION-001–003 | `references/doc-sync.md`、`DOC_SYNC.md`、矩阵格式 | manifest status 停在 `approved`，实际已合并（0.5.0/0.5.1）；status 未回填 |
| ATO-2026-008 | 0.5.0 用户文档补齐：临时专家（hiring） | closed | DECISION-001 | README「临时专家」段、playbook §16、FAQ Q12 | 文档补齐模板：能力 / 区别 / 权限 / 何时别用 |
| ATO-2026-009 | Git 平台团队编排与审计强化 Phase 0/1 | closed | DECISION-001 | `references/git-workflow.md` 增补、4 个 Issue 模板、`labels.yml` | Phase 2（API 自动化）未做，仍待立项 |
| ATO-2026-013 | 收窄 validate 触发：push 仅 main | closed | DECISION-001 | `.github/workflows/validate.yml`、`DELIVERY-PROFILE.md` 事实 1 | A1；提交 9ffb421，已 push；tag 与 Release v0.6.0（tarball + SHA256SUMS） |
| ATO-2026-012 | 交付回路画像：动手前先读触发、成本与门禁 | closed | DECISION-001 | `DELIVERY-PROFILE.md`、`references/delivery-loop.md`、`DELIVERY_PROFILE.md` 模板 | Fast Lane（A0）并入 0.6.0；提交 d04b030，已随 9ffb421 push |
| ATO-2026-011 | 评审请求一次到位：CI 次数纳入流程守卫 | closed | DECISION-001 | `git-workflow.md` §Batching and CI budget、`FLOW_REVIEW` 的 CI 次数行 | Fast Lane（A0）并入 0.6.0；提交 42964b5，已随 9ffb421 push |
| ATO-2026-010 | 常驻流程管家（Flow Steward）：去重与流程优化角色 | closed | DECISION-001 | `team_manifest.steward` / `flow` 契约、`DEDUP_CHECK.md`、`FLOW_REVIEW.md`、`WORK_INDEX.md`、`agents/mission-steward.md` | 提交 e12e9af，已随 9ffb421 push；tag v0.6.0 |
| ATO-2026-014 | v0.6.0 审计 P0 必修：验证器护栏、闸门可机检、安装器与发布工具修复 | closed | DECISION-001–004 | 闸门实现（`check_enum`/`repo_path`/`check_gate_file`/`check_dedup_record`/`detect_root` 布局优先）、全关键字 `schema_errors` + fail-closed、`tracked_files()` + `packed ⊆ tracked`、104 个测试含三类 root/闸门回归、DOC-SYNC 21 行失真矩阵 | issue #2 的 M0+M1；11 文件；push main 后 1 次 CI；剩余 15 处文档失真留后续 A0 Mission |
| ATO-2026-015 | 文档/协议一致性 sweep：让已发布陈述追上 0.6.0 后的代码 | closed | DECISION-001 | 17 文件文档修正；issue #2 的 12 条 P2 处置表（10 修 / 2 不修+理由）；playbook 真实 `team_manifest` 示例；`[Unreleased]` 变更段 | A0；运行时逻辑零改动；`check_package` + 104 单测仍绿 |
| ATO-2026-016 | Mission 记录入库：脱敏本机路径并纳入版本控制 | closed | DECISION-001 | `.gitignore` 去掉 `missions/`；164 文件入库；`check_missions()` 成为 CI 级回归；脱敏 14 处本机路径 | A3（公开不可逆，已获 Owner 确认）；干净 clone 验证通过 |

## 索引本身的两个缺陷（010 的 FLOW-REVIEW 已记）

- 001、007 的 manifest `status` 与实际状态不一致；历史记录按「不改旧 Mission」的 non-goal 不回填，后续 Intake 以本索引为准。
- 014 的 FLOW-REVIEW 判定：001/007 二者状态过期仍影响 WIP 读数（review 计数被 001 占据）。建议 Owner 二选一：补真状态，或在 Notes 标「status 不可信」并从 WIP 计数剔除；不要再留第三种。
- 索引是 0.6.0 才引入的；001–009 没有 `flow.dedup_check`。旧 manifest 不带 steward 仍然合法，不回填。
- 索引自 016 起与 `missions/` 一同入库，可在干净 clone 中读取；但 `init_mission.py` 仍不创建它（issue #2 P2 #8 未修）。
