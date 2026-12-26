# 常见问题

## 1. v0.8 还是「多 Agent 团队」吗？

不是默认。默认是**一个主 Agent 在同一个上下文里**跑完：Intake → 交付合同（一次批准）→ Loop → 证据 / Close。`Owner-Agent`、`Steward`、`Discovery`、`Review`、`Parent Developer` 退成阶段检查点。旧 `team_manifest` 形态保留为 `execution.mode: team` 的 legacy，仍可校验。

## 2. 那子 Agent 什么时候用？

只在为了**隔离上下文**时，且 Delegation Gate 三问都过：① 真的需要独立上下文（大范围只读探索、互不重叠的并行实现、fresh-context 只读复核）吗？② 有可核对的 `done_when` 且不共享文件吗？③ 省的时间 > 启动 + 交接 + 合并开销吗？

用途只有 `explore` / `implement` / `review`；默认 0 个，深度 1 层；记在 `execution.delegations[]`。主 Agent 自己集成、自己验收。

## 2.5 我的项目在 GitHub / GitLab 上，记忆怎么留？

`memory.backend: github|gitlab`：Issue 正文 = 交付合同；评论 = Loop 播报、Decision、假设；PR/MR = 代码证据；CI = 验收结果。新会话读 Issue + 最新评论 + 关联 PR/CI 就能接着做。没有 remote → `memory.backend: local`，同样的字段在 `missions/<id>/`。字段与恢复步骤见 `references/issue-memory.md`。

## 3. 为什么一次批准就够？

因为批准的是一张**交付合同**：交付物与 Done when、allowed/forbidden paths、non-goals、验收命令、语言、autonomy、时间盒、何时必须回来问。批完之后常规选择按「最小安全改动」自己定，记进 Decision。**只有**改范围、不可逆/公开动作、凭据、超时、同一验收连续失败 `max_attempts` 次才回来问。

## 4. 我怎么知道它是不是在磨洋工？

每个 Loop 有 `Done when`，开始 / 检查点 / 结束都播报事实（跑了什么、结果、还剩什么）。ETA 按已完成 Loop 的速度给区间；时间盒到就停下来交「已完成 / 卡在哪 / 下一步选项」。记录在 `LOOP-LOG.md`；关单前 `check_delivery.py` 要求每个 Loop 都 PASS 且有证据。

## 5. 它和「再写一份 Markdown 计划」有什么区别？

Markdown 只表达意图。质量靠可执行物：`mission.json` schema + `validate_mission.py`、`check_delivery.py`（diff 越界 / 未批准先改码 / 未 PASS 关单 → 非零退出）、`quality_gates.commands` 和 CI。宿主层的沙箱与审批继续强制；Skill 不假装能替代它们。

## 6. 没有 subagent 的宿主还能用吗？

能。v0.8 默认本来就不用子 Agent；阶段检查点由主 Agent 自己走。不要声称已经 spawn。

## 7. 旧 Mission 还能校验吗？

能。16 个历史 Mission 都在 `missions/`，`check_package.py` 的 `check_missions()` 会跑 schema + validator。`team_manifest` 现在可省略；旧 manifest 仍合法。

## 8. 怎么判断改了 Skill 之后真的更好？

看 `evals/`：那里有触发与输出用例，但**目前没有模型结果**。计划是从真实 Mission 取 10 条，跑「无 Skill / 现版 / 新草案」对照：硬闸门（0 回退）、质量、墙钟、token、问人次数、返工轮次。没跑之前，不要写「更快 / 更省」。

## 9. 有 npm 发布吗？

没有。当前只从 GitHub 源安装：`npx -y github:OOOm/agent-mission-team install`。

## 10. 它不能做什么？

不提供调度器，不自动建 worktree，不做合规认证或审计托管，不替你做产品决定。

## 11. 怎么校验这个包？

```bash
npm test              # check_package.py + unittest discover
npm pack --dry-run
```
