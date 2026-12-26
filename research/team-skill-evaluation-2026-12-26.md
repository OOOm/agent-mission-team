# Team Skill 下午场评估（v0.9.1，2026-12-26）

数据源：`team-skill-observation-log-2026-12-26.md`、`agent-auto-test` 的 `missions/ATO-2026-023..027`、git/PR/CI 状态、session 日志。单日单项目，n=5，非对照实验。

## 结论

**能交付，但可观测性与门禁执行仍有缺口。** 5 个需求（#191/#193/#187/#192/#194）全部按 Delivery Contract + 4 Loop 走完并 merged main；没有回到"角色团队"模式。reviewer 抓到过真实 blocking（如 #187 的 fill/shadow-root 误判，4 次返工），说明 fresh-context review 有价值。

**但**：
- `LOOP-LOG.md` 至少 3 次落后于实际进度（Mission 024/025/026），watcher 因此漏报；长区间里用户只能从 Issue 评论看见进度。
- `check_delivery.py` 整下午 0 次调用：SKILL 的 Scripts 段根本没写它。
- token/步数偏高（Mission 023 约 168 个 step/start、187 次 tool call；单轮 UI 曾显示 ~14.4M token、99% cache hit）；没有对照证明"更快更省"。
- Skill 没进入新会话的 available_skills 自动列表；session 是自己找 node_modules 里的 SKILL.md 读的。这是宿主加载问题，不能当作 Skill 自动触发已成立。
- 没有自动推进到下一需求：Mission 024 收口后 turn 停了，需要用户 14:32 再发指令才继续 #187/#192/#194。

## 做对了什么

1. 真实交付闭环：Delivery Contract → 可见 Loop → PR/Review/CI → main 回归 → Issue 证据 + 关闭 → 清理分支/worktree。
2. 默认单 Agent 生效：只开 1 个只读 reviewer，没有多角色团队和越权写码。
3. 用户中途插话可转向（找其他分支半成品）且不丢当前 Mission。
4. 风险前置：Review 对 #187 报出真实 blocking，不是盖章；#192/#194 的 Loop 2 也在 2 次 attempt 内收敛。
5. 记忆可恢复：Issue 评论 + WORK-INDEX + Mission 文件足以重建进度（只是 LOOP-LOG 追不上）。

## v0.9.2 这一小版只做三件可落地的小改动

1. **把 `check_delivery.py` 写进 SKILL 的 Scripts 段**，并在 Loop delivery / completion 明确：关闭 Mission 前必须跑，非零不关。
2. **同步持久化规则**：每次 Loop 状态变化（start/checkpoint/PASS/FAIL）必须**先写 `LOOP-LOG.md`**（status/attempts/evidence/time），再发 Issue 评论；Issue 评论是镜像，不能代替文件；"最近 5 分钟没有 checkpoint"时也要更新。加入 `loop-delivery.md` 和 `issue-memory.md`。
3. 加一条 **"继续下一个需求需要明确授权边界"**：Loop 4 收口后若用户没有下达下一项授权，先停并给候选清单；若有批准队列，则按队列自动继续并在会话里留一句"下一项：…"（本次 14:26 停下就是缺少这一句）。

## 不改 / 未验证

- 不改发布/合入的 A3 审批边界，不为了提高速度绕 CI/DOC-SYNC。
- 不把"更快/更省"写成已验证：这次没有对照实验；v0.9.2 只修指令与门禁。
- 宿主 Skill 自动加载问题不在 Skill 包内，需另行确认。
