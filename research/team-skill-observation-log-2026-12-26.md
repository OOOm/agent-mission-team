# Team Skill 真实使用观察日志（2026-12-26）

- 观察对象：`/Volumes/D700/WorkSpace/agent-auto-test` 里的新 DSH 会话
  - session id: `session-fc81759d-a9a7-41bc-a1f7-b5e0260003d4`（`~/.dsh/sessions/--Volumes-D700-WorkSpace-agent-auto-test--/`）
  - 模型：DeepSeek-V4.1-Flash · High · 标准模式 · 完全权限
  - 安装：`dsh-agent-mission-team@0.9.1`（_曾经_ 0.7.0 因 engines 不兼容未加载）
- 任务：先读 test 项目 GitHub Issue 列表最新状态、整理；然后按 v0.9.1 Skill 把有价值的需求挨个做完。
- 记录方式：直接读 `~/.dsh/sessions/.../session.v4.jsonl.zstd`、`missions/ATO-*/LOOP-LOG.md`、git/gh 状态。

## 时间线（CST）

| 时间 | 事件 |
|---|---|
| 13:37 | 主会话开始；读了已安装的 v0.9.1 SKILL.md / loop-delivery.md / issue-memory.md / git-workflow.md / doc-sync.md 等（**注意：不是通过 Skill 自动目录，是自己在 node_modules 里找到读的**） |
| 13:39 | 建 Mission `ATO-2026-023`、GitHub Issue #225、mission.json / DELIVERY_CONTRACT / LOOP-LOG；`validate_mission.py` 通过 |
| ~13:40 | 开 1 个只读复审子代理（REV-23，purpose: review）；这是唯一一个子智能体 |
| 13:45 | 用户插话：先查其他分支有没有半成品。它立即转向：15 个本地分支全部对应已 MERGED MR；远端只有 main + feat/191；16 worktree clean；stash 空；无 dangling commit → 写 BRANCH-SURVEY-001，未发现未合并成品，继续 #191 |
| 13:50 | **Loop 1 + Loop 2 PASS** |
| 13:56 | **Loop 3 + Loop 4 PASS，Mission closed** |
| 13:57 | 自动开下一个需求 #193：Mission `ATO-2026-024`、Issue #226、4 Loop |

## ATO-2026-023（#191 深链上下文 preSteps/storage 收口）——已完成

| Loop | Goal | 结果 | 证据 |
|---|---|---|---|
| 1 | 独立复审 PR #224 @ ae820ea | PASS（1 次） | `reviews/CODE-REVIEW-001.md`：REV-23 **APPROVE**，无 blocker，3 条非阻断；~5m |
| 2 | 本地验收门禁 | PASS（1 次） | check.py **Ran 1272 tests OK** (skipped=8)；check_docs 0；drift OK；labels OK；replay ok=true 5/5；CI 51904862578 SUCCESS 1m34s；~10m（首跑 2 fail 是 Homebrew node 缺 dylib，换 DSH Node 后绿） |
| 3 | DOC-SYNC 与合并 | PASS（1 次） | DOC-SYNC-001 26/26；PR 评论 8085932588；squash `aa98d83`（13:51 CST）；main CI 51905388549 SUCCESS；main check 1272 OK；~5m |
| 4 | 关闭与留证 | PASS（1 次） | #191 评论 8086007585 后 completed 关闭；#225 MISSION-EVIDENCE 评论 8086009992 后关闭；WORK-INDEX 已加；分支/worktree 已删；~4m |

结果：一个真实需求 #191 从执行到 PR #224 合入 main、Issue 关闭，共约 **19 分钟**（13:37→13:56，中间包含用户插话的分支调查）。

### 用量与过程数

- 主会话 session log：约 168 个 step/start、187 个 tool/call：bash 146、write 16、read 8、edit 6、subagent 1、load_workspace_dependencies 1、list_agents 1、wait_agent 1、job_output 6、job_list 1
- UI 在 13:45 左右显示：1 轮 107 步、14.4M tok、缓存命中 99% —— **token/步数偏高**；“更快/更省”没有对照证明
- Loop 1–4 都是 **attempt 1** 就 PASS；没有返工轮
- Issue 评论回写 8 次（gh issue comment）；validate_mission 4 次
- **check_delivery.py 没有被调用**：SKILL.md 的 Scripts 段当时漏了它（要补进 SKILL 再发版）

## ATO-2026-024（#193 do click 空白归一）——进行中

- 13:57 开 Mission，Issue #226，`execution.mode: solo`、timebox 120、max_attempts 3、1 个 review delegation（REV-24）。
- 4 个 Loop：1 复现（新单测在 main aa98d83 上红）→ 2 实现空白宽松兜底 + Chromium 矩阵 + check.py 全绿 → 3 文档 + DOC-SYNC → 4 PR / 复审 / 合并 / 关闭。
- 13:59 观察时：Loop 1 active，2–4 pending。→ 后续见本文件续记。

## 有效的地方

1. **真的按 v0.9.1 协议走通了真实交付**：Delivery Contract、LOOP-LOG、`memory.backend=github` / issue 225、每 Loop 评论、WORK-INDEX、关闭证据、清理分支——不是首回复“纸上谈兵”。
2. **没有拉角色团队**：只有 1 个只读 review 子代理（与 0.7.0 的 5 个角色 Agent/多个岗位形成对比）；子 Agent 只审 diff，不写码。
3. **可中断、可改向**：用户插话后马上做分支调查（BRANCH-SURVEY-001），确认无遗漏后继续，不重来。
4. **能接着干**：Mission 完成后自动进入 #193（Mission 024 / Issue 226）。

## 问题 / 待修

1. **Skill 自动加载没生效**：新会话的 `available_skills` 列表里没有 `agent-mission-team`——它是自己 `find` 到 `~/.dsh/profiles/desktop/node_modules/dsh-agent-mission-team/.../SKILL.md` 后按 Skill 做的。需要在 DSH 重启后确认技能目录是否出现；如果没有，要查 skill provider 的加载条件。
2. **check_delivery.py 不在执行路径**：session 只调用 validate_mission；SKILL.md 的 Scripts 段漏写 check_delivery → 应补进 SKILL 的 Loop 2/完成条件并再发布。
3. **token/步数偏重**：一个 PR 一轮 100+ 步、UI 显示 14.4M token（缓存命中 99%）；4 个 Loop 约 19 分钟。流程质量 OK，但“提速/省 token”没被证明。
4. 单次真实案例，**不是对照实验**（未在同任务上跑 v0.7/无 Skill）；不能把这个结果当作 Skill 有效的因果证据。

## 当前评分（主观）

- 作为「单 Agent + Loop 的可信交付协议」：**7.5/10**（能跑通、出真实结果）
- 作为「让 Agent 更快更省」：**5/10**（证据不足）
- 下一步优先：补 `check_delivery.py` 进 SKILL.md；重启 DSH 后验证技能目录自动加载；继续记录 #193 的 Loop 结果与用量。

## 续记 14:07

- **实际进度比 `LOOP-LOG.md` 新**：磁盘上的 LOOP-LOG 停留在 13:57（Loop 1 active），但 **Issue #226 评论**已记录：
  - 13:57:45 `[Loop 1/4] PASS` — 新单测在 main aa98d83 上红（AssertionError new RegExp not found）— 用时 2 分钟
  - 13:57:46 `[Loop 2/4]` 开始（预计 15 分钟）
  - 14:07:57 `[Loop 2/4] PASS` — check.py **1279** tests OK（skipped=2，+7）；check_docs 0；check_drift OK；check_labels OK；replay 5/5；真实 Chromium DOM 矩阵 3/3；约 20 分钟
- 已 push 分支 `mission/ATO-2026-024/193-click-whitespace`，**PR #227 已开**（OPEN，mergeState=UNSTABLE）。
- **观察到的偏差**：Loop 播报写在 Issue #226 评论里，但 `LOOP-LOG.md` 没有同步更新 → 我的文件 watcher 过了 10 分钟没触发。以后要看 **Issue 评论 + PR + LOOP-LOG** 三处。下次可以提醒它「把 LOOP-LOG.md 也同步」。

## 续记 ~14:08

- LOOP-LOG.md 已同步：Loop 1/2/3 PASS，Loop 4 active。Loop 3（文档 + DOC-SYNC）约 5 分钟：docs/09:409、docs/13:329-338、CHANGELOG:5-9、bench 备注；DOC-SYNC-001 10/10；check_docs 0。
- PR #227 @6cb8c37 已开，CI 进行中，REV-24 复审中。
- 监视器改为「Issue #226 评论数 + PR #227 状态 + LOOP-LOG hash」三路后，14:08 触发了 Loop 3 PASS 的 LOOP-LOG 同步（评论数未变，说明也需看 LOOP-LOG）。

## 续记 14:09–14:10

- PR #227 的 CI `offline checks` 在 14:09:44 变为 SUCCESS，mergeState CLEAN（head 6cb8c37）；Loop 4 仍 active（还差 REV-24 复审、merge、main CI、关闭 #193）。

## 续记 14:18

- REV-24 复审：初评 APPROVE + 非阻断返修项；14:17:59 推了返修提交 `4c85494`（6 files +30/−16）：首尾空白也允许、docs/02 补 #193 定位、转义/空 want 测试补强；CI 重新排队（head 4c85494），mergeState 暂回 UNSTABLE；Loop 4 仍 active。

## 续记 14:20

- 返修提交 `4c85494` CI 通过，PR #227 OPEN + CLEAN。Loop 4 仍 active（还差最终复审/merge/main CI/关闭 #193）。
- 14:19 左右 GitHub API 短暂 EOF，watcher 的 digest 退化成仅 hash 误触一次（非状态变化）→ 已重试；watcher 改为 API 失败不触发。

## 续记 14:21

- PR #227 于 14:21:21 合并，merge commit `3feaaca`；Issue #193 已 CLOSED。LOOP-LOG 当时仍写 Loop 4 active，等 main CI / 回归 / Mission 证据 / 关 #226 后同步。

## 续记 14:25 — Mission ATO-2026-024 Done (4/4 PASS)

- Loop 4 PASS：PR #227 CI 51908195940 SUCCESS；REV-24 APPROVE（初评→返修→复验）；squash `3feaaca`；main CI 51908543514 SUCCESS；main check **1280 OK**；#193 + #226 已关闭；WORK-INDEX 加 ATO-2026-024 行；分支/worktree 已删。
- 四 Loop 用时：~2m / ~20m / ~5m / ~10m ≈ 37 分钟（含用户插话分支调查 + REV 返修）。
- 今天共收口 2 个需求：Mission 023（#191）与 Mission 024（#193）。

## 续记 14:32–14:33 — 继续下一个需求 #187

- 14:26 Mission 024 收口后会话 turn 结束并停下（说下一候选 #187 / #194，未开始）。用户问「所有任务完成了吗」→ 14:32 通过 `session_send_message` 发续做指令（#187 → #192 → #194 …；#180/#141/#215 跳过并说明）；14:32:10 turn 2 开始。
- 14:33 新 Mission `ATO-2026-025`：#187 do click/fill 遮挡快速诊断（elementFromPoint 预检 + blockedBy 字段）。A2，timebox 180，max_attempts 3；4 Loop（复现→实现→文档+DOC-SYNC→PR/复审/合并/关闭）。Note：新 Mission 先有 DELIVERY_CONTRACT，再等 mission.json / LOOP-LOG。

## 续记 14:43–14:47 — Mission 025（#187）Loop 1–3 PASS

- Issue #228 评论：14:43:46 Loop 1 PASS（~12m，复现：overlay 下旧路径是 Playwright 1500ms timeout，无 blockedBy 诊断）；14:43:48 Loop 2 PASS（3b83fd2，check.py **1287** tests OK，Chromium 矩阵 6/6）；14:43:49 Loop 3 PASS（DOC-SYNC-001 7/7，check_docs 0，~5m）；Loop 4 开始（PR #229 @3b83fd2，CI SUCCESS，mergeState CLEAN），14:43:53 起 `wait_agent` 等 REV-25 复审。
- **同一个偏差重复**：`missions/ATO-2026-025/LOOP-LOG.md` 自 14:33 起未更新（仍写 Loop1 active），进度只发在 Issue #228 评论。文件 watcher 又漏了 → 14:46 用户问「怎么不报告了」才发现。已把 watcher 换成 Issue 228 评论 + PR 229 + LOOP-LOG 三路。
- 这是 v0.9.1 Skill 执行的一个可复现问题：播报与 LOOP-LOG 不同步（两次 Mission 均出现），后续应强制把 LOOP-LOG 更新列入每 Loop 的完成步骤。

## 续记 14:53–14:57 — Mission 025 REV-25 REVISE → 返修 d1665c6

- REV-25 于 14:53:55 给出 **REVISE**，2 条 blocking：① fill 被误强制 stable（Playwright fill 只要求 visible/enabled/editable），动画输入框会被误判；② open shadow root 下 document.elementFromPoint 返回 host 造成假 blocked。
- 14:54 先补红测复现，14:57:37 修复并全量门禁通过 **1289 tests OK**、docs/drift/labels 绿：fill 不判 stable、`el.getRootNode().elementFromPoint`、visible/enabled 补强（visibility:hidden / fieldset-disabled / aria-disabled）。推 `d1665c6`，CI IN_PROGRESS；等待 REV-25 复验 delta。
- 意义：这是第一次由 fresh-context reviewer 抓到真实的 blocking 缺陷（不是形式审查），证明 Delegation Gate 的 review 用途有实际价值。LOOP-LOG 仍停在 14:33。

## 续记 14:59

- 返修后 PR #229（head d1665c6）CI `offline checks` SUCCESS，mergeState CLEAN；等 REV-25 复验 / merge，Loop 4 仍 active。

## 续记 15:00–15:02 — REV-25 复核：B1/B2 关闭，新 B3 → 4e00b8c

- REV-25 复核确认 B1/B2 关闭，但发现新 blocking B3：shadow root 下钻后 `el.contains(top)` 不跨树 → 直接点 shadow host 被误判 blockedBy。
- 补 host 用例红→修：沿 `parentNode → host` 链上溯判断归属；9 条 DOM 矩阵全绿；README/CHANGELOG 计数 1290；15:02 推 `4e00b8c`，CI QUEUED，等最终门禁 + REV-25 复验。

## 续记 15:04

- `4e00b8c` CI SUCCESS，PR #229 OPEN + CLEAN；等 REV-25 最终复验 / merge。

## 续记 15:04–15:08 — REV-25 B4 → 1e5dc8e

- REV-25 第三轮：B3 已关闭，但抓到同类残余 B4：`owner.host` 上溯遇 shadow 内 `<a href="https://…">`（HTMLAnchorElement 也有字符串 host 属性）提前终止 → 误判 blocked。
- 用例改成全 URL href 复现 B4；修：仅 `owner.nodeType === 11`（ShadowRoot）才走 owner.host；DOM 矩阵 10/10；全量 1291 tests OK；15:08 推 `1e5dc8e`，CI QUEUED，等 REV-25 复验。

## 续记 15:10

- `1e5dc8e` CI SUCCESS，PR #229 OPEN + CLEAN；等 REV-25 复验 / merge。

## 续记 15:10

- PR #229 于 15:10:34 合并（merge commit `afbcfd6`）；Issue #187 CLOSED；Mission 025 仍 in-progress，等 main CI/回归/证据/关 #228。

## 续记 15:13 — Mission ATO-2026-025 Done (4/4 PASS)

- Loop 4 PASS：PR #229 CI 51913417223 SUCCESS；REV-25 APPROVE；squash `afbcfd6`；main CI 51913674291 SUCCESS；main check 1291 OK；#187 + #228 关闭；WORK-INDEX 已加；分支/worktree 已删。
- Loop 2 经 REV-25 4 轮返修 B1–B4 才过（fill 不强制 stable / shadow root 归属链 / nodeType===11 守卫）；DOM 矩阵 10/10；attempts=4。
- Loop2 ~30m，Loop3 ~6m，Loop4 ~10m。今日收口 3 个需求：#191 #193 #187；open issue 8。

## 续记 15:14 — Mission ATO-2026-026 开始（#192）

- #192 plan click 的 force 稳定性逃生口（有限范围，不提供 waitStable）。A1，timebox 120，max_attempts 3；4 Loop：复现 → 实现 lint + 两栈渲染（steps[].force boolean，仅 click，默认 false）→ 文档 + DOC-SYNC → PR/复审/合并/关闭。#194/#186/#180/#141 non-goals。

## 续记 15:36 — Mission ATO-2026-026 Done (4/4 PASS)

- Loop 1 PASS ~8m；Loop 2 PASS ~25m（attempts 2，013ddd1；REV-26 B1/B2 关闭；check.py 1303 tests OK +12；waitStable 拒绝并指引 force）；Loop 3 PASS ~6m（DOC-SYNC 14/14）；Loop 4 PASS ~10m（PR #231 CI 51915856520 SUCCESS；REV-26 APPROVE；squash 3777c2b；main CI 51916115814 SUCCESS；main check 1303 OK；#192/#230 关闭；WORK-INDEX 已加；分支/worktree 删）。
- LOOP-LOG 第三次不同步：直到 15:36 才从旧状态一次性刷到 4/4，watcher 没捕捉到中间节点。
- 今日完成 4 项：#191 / #193 / #187 / #192；open issue 7 个（#223、#215、#214、#194、#186、#180、#141）。

## 续记 15:37 — Mission ATO-2026-027 开始（#194）

- #194 recon facts matchCount（dedupe 前同 locator 候选数；>1 指引用 steps[].nth；不改 anchor.id/anchorDigest/lock）。A1，timebox 120，max_attempts 3；4 Loop：复现→实现→文档+DOC-SYNC→PR/复审/合并/关闭。

## 续记 15:51 — Mission ATO-2026-027 Done (4/4 PASS)，今日 5 项收口

- Loop 1 PASS ~5m；Loop 2 PASS ~18m（attempts 2，5e80d0a；check.py 1308 tests OK +5）；Loop 3 PASS ~5m（DOC-SYNC 7/7）；Loop 4 PASS ~10m（PR #233 CI 51917443991 SUCCESS；REV-27 APPROVE；squash 1aa8b3a；main CI 51917661791 SUCCESS；main check 1308 OK；#194/#232 关闭；WORK-INDEX 已加；分支/worktree 删）。
- 今日全部可自主需求：#191、#193、#187、#192、#194。剩余 OPEN 6：#223（ADR）、#215（Windows UAT）、#214（索引）、#186（新 surface/冻结）、#180/#141（decision needed）。
- 评估：单日 5 个需求均按 Solo+Loop 走完，评审发现过真实 blocking；LOOP-LOG 每 Mission 都有滞后/末次集中刷新的问题（至少 3 次），是一个明确的工具/流程缺陷。
