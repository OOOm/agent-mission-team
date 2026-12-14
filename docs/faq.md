# 常见问题

## 1. 需要哪个 DSH 版本？

`^0.2.3-alpha.2 || ^0.3.0-rc.2`，写在 `package.json` 的 `engines.dsh` 里。已实测 0.2.3-alpha.4 与 0.3.0-rc.2；没有逐版本矩阵，不要假定兼容所有 0.2.x / 0.3.x。

## 2. 发布到 npm 了吗？

没有。`dsh-agent-mission-team` 在 npm registry 上查不到，当前只从 GitHub 源安装：`npx -y github:OOOm/agent-mission-team install`。发布之后才可以用 `npx -y dsh-agent-mission-team@latest install`，截至 0.7.0 这条路不通。

## 3. 它会自动创建远程 Issue、MR/PR 吗？

不会。脚本只在本地生成 Mission 草案和校验结果；Git 平台写入、公开发布、凭据操作和不可逆动作都需要你在当前环境里明确授权，边界见 `SECURITY.md`。

## 4. 能不能跳过批准，直接让它写代码？

协议不允许。非 `draft` 且审批状态不是 `approved` 的 Team Manifest 会被 `validate_mission.py` 拒绝；`draft` + `pending` 是合法组合，只打 NOTE。未确认 locale 也不进入实现。只想先看效果，就装到一次性 profile，用完删掉。

## 5. 宿主没有 subagent 怎么办？

按顺序扮演五个角色：Owner-Agent、Steward、Review、Delivery、Developer Sub-Agent（`skills/agent-mission-team/SKILL.md`）。这是降级路径，不是假装拉起了一个团队——`SKILL.md` 明确要求不得声称已 spawn。

## 6. GitLab 上怎么用？

协议层不绑平台：Issue、MR、CI 与权限模型按 playbook 第 08 节映射到 GitLab。仓库里只有这张映射表，没有逐平台实测记录；映射成立不等于平台行为得到验证。

## 7. 它和 multi-agent 编排框架有什么区别？

编排框架解决「怎么让多个 Agent 同时跑」；这里解决「跑之前谁批准、跑的时候边界在哪、跑完证据在哪」。本包不含调度器，不自动建 worktree，也不抢占聊天窗口；WIP 建议值是 Ready ≤3、Delivery ≤2。

## 8. 它能替代人工评审吗？

不能。Review 工作线产出 Implementation Packet、测试矩阵和验收命令，合并仍由 Human Owner 与 Review 闸门决定；没有合并后主分支的回归结果，Mission 不算关闭。

## 9. 本地怎么校验？

```bash
python3 scripts/check_package.py
python3 -m unittest discover -s skills/agent-mission-team/scripts -p 'test_*.py'
npm pack --dry-run
```

第一条覆盖包结构、Agent Skills 元数据（含 500 字符描述上限与 `license`/`compatibility`）、eval 夹具、DSH 与 CodeBuddy 元数据、playbook 锚点和打包清单；第二条跑 104 个单测；第三条确认 tarball 名字与内容。前两条可用 `npm test` 一并执行；三条都通过才适合提 PR。

## 10. 版本兼容与升级怎么处理？

三种形态共用一个版本号，`package.json` 是版本源。跟进最新提交用 `npx -y github:OOOm/agent-mission-team update --profile <名字>`；要固定版本就用 Release 或 tarball，步骤见[发版与维护](releasing.md)。版本号没变不保证行为没变，升级后按[5 分钟上手](quickstart.md)第 3 步复核 `--dump-config`。

## 11. 文档没跟着改会怎样？

合并前有一道 DOC-SYNC：产品经理（Discovery）与开发者对照同一份 diff 逐份判定，Review 反查。矩阵每行要么有更新链接，要么有不改的理由；缺行或理由不可证伪就不合并。它不替代 CI，也不替代人工评审。

## 12. 临时专家（hiring）是什么？和 Developer Sub-Agent 有什么区别？

Mission 缺一项跨学科窄能力（UI 复核、架构 ADR、DB 迁移方案）时，Owner-Agent 可在已批准的 `hiring_policy` 内雇一名临时专家（`hires[]`）。两者不是一层：临时专家只向 Owner-Agent 汇报、由 Owner-Agent 在配额内雇，一次 hire 以 `delivered` 或 `dismissed` 终止且 ID 不复用；Sub-Agent 只向 Parent Developer 汇报、由 Parent Developer 在已批准的 Team Manifest 内拉起，服务整个 Mission。权限上，临时专家默认不写（`architect`、`dba` 默认只读，`ui` 只能在 `write_allowlist` 内声明写），`write` 只是 `write_allowlist` 内的声明，不是授权；两者都不 push、不合并、不开远程 MR/PR，也不接触生产凭据。先问三条工作线能否覆盖——小任务不是 hire。契约与边界见[规范第 16 节](playbook.html#hiring)。

## 13. 流程管家会不会又多一个 Agent、把流程拖慢？

不会。它是常驻角色，不是额外的并行 worker：只读、只向 Owner-Agent 汇报，不写文件；流程记录只返回给 Owner-Agent 落盘。它不批准、不写代码、不填 DOC-SYNC。只有四个动作：开工前查重（`DEDUP-CHECK`，结论 `new`/`reuse`/`extend`/`merge`/`drop`）、执行期守 WIP 与单一写者、卡点给「继续 / 拆 / 砍 / 合并」的选项、收尾复盘（`FLOW-REVIEW`）。A0 或 Fast Lane 只写一行结论。声明了 steward 的 Mission，没有 `flow.dedup_check` 不能离开 `draft`；文件不存在，或仍是未填 `Verdict:` / `Checked at:` 的空模板，同样会被拒（后者只在离开 `draft` 后检查）。不声明 steward 的旧 Manifest 一切照旧。字段与闸门见[规范第 17 节](playbook.html#steward)。
