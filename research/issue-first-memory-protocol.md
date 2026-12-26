# Issue-first 记忆协议（v0.9 设计）

- 日期：2026-12-26
- 目的：解决「GitHub 上做项目不能记忆」——换会话、换模型后，Agent 从一个 Issue 就能接上。
- 默认仍是单 Agent + Loop；本文规定**记忆放在哪**。

## 先探测，再选后端

对「要改的那个项目」（workspace 根，或 workspace 的某个下级目录）跑：

```bash
git -C <project> rev-parse --show-toplevel
git -C <project> remote -v
```

| remote | backend |
|---|---|
| github.com | `github` |
| gitlab.com 或自建 GitLab | `gitlab` |
| 无 git / 无 remote / 只有本地仓库 | `local` |

同一 workspace 有多个项目时，按目标项目自己的 git 根判，不按 workspace 根。

manifest 的可选顶层块：

```json
"memory": {
  "backend": "github",
  "issue": 42
}
```

- `backend` = `github` | `gitlab` | `local`。
- hosted 时 `repository.provider` 必须等于 `backend`；`issue` 是正整数。批准（approved）前允许先没有 issue 号；批准后必须填。
- `local` 时不允许带 `issue`。
- 没有权限发 Issue 时可以降级 `local`，在合同里写明原因。

## hosted 模式：GitHub / GitLab 是主存

| 记忆 | 放在哪 |
|---|---|
| 需求 + 交付合同 | **Issue 正文**（可用 `assets/templates/ISSUE_CONTRACT.md`） |
| 状态 | label 或置顶评论：待批 → 已批 → Loop 1..n → 阻塞 / 完成 |
| Loop 播报（开始 / 检查点 / PASS|FAIL）、Decision、假设 | **Issue 评论** |
| 代码证据 | PR / MR（链接写回 Issue 评论） |
| 验收结果 | CI run 链接 + 实际命令输出 |
| 机器快照（可选） | 仓库内文件，永不作为第二真相 |

**新会话开场**（不依赖上一个模型记得）：读 Issue 正文 + 最新评论 + 关联 PR/MR + CI，先说三行 `现状 / 下一步 / 等你拍板`，然后从最后一个未 PASS 的 Loop 接着做。

**还没有 Issue 时**：把 Issue 标题 + 正文放进交付合同一起给用户批；批准后才创建，再把 `memory.issue` 填进 `mission.json` 并回写合同。远程创建 Issue 是需批准的动作。

**恢复用的读法**（有对应 CLI 时）：
- GitHub：`gh issue view <N> --comments`；`gh pr list --search <issue>`；`gh run list`
- GitLab：`glab issue view <N>`、`glab mr list`（或对应 API）
- 没有 CLI/权限 → 用已提供的网页/API 内容；不要杜撰 issue 号。

## local 模式：同一套字段放本地

没有 remote 的项目：`missions/<id>/` 里的 `DELIVERY_CONTRACT.md`、`LOOP-LOG.md`、`evidence/EVIDENCE-001.md`、`decisions/DECISION-001.md` 就是记忆；`mission.json` 是机器校验入口。字段、Loop、Delegation Gate、validator 完全一样，只换存储。

## 校验

`validate_mission.py` 的 `check_memory`（schema 同步）：backend 枚举；hosted 时 provider 与 backend 一致、approved 后必须有 issue 号；local 不允许带 issue；未知字段拒绝。`check_delivery.py` 仍检查 scope / Loop PASS / 证据。

## 不做的事

- 不复制一份完整体到 `missions/` 做第二真相（hosted 模式下最多机器快照）。
- 不自动创建 Issue（需先批准合同）。
- 不依赖任何单一模型或会话的内部记忆。
