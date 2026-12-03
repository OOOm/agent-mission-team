# EVIDENCE EVIDENCE-001

```text
[TEAM=ATO-2026-013][TYPE=EVIDENCE]
Mission: ATO-2026-013
Commit: 9ffb421（push 9ffb421，origin/main）
Tag: v0.6.0 → 9ffb421（annotated，已 push）
Files: 2（.github/workflows/validate.yml、DELIVERY-PROFILE.md）
```

## 交付

| 文件 | 变更 |
|---|---|
| `.github/workflows/validate.yml` | `on.push` 增加 `branches: [main]`；`pull_request` 不变 |
| `DELIVERY-PROFILE.md` | 事实 1 改为「PR + push(main)」；批量计划改为「分支 push 0 次、PR 1 次、main 1 次」 |

## 验证

| 项 | 结果 |
|---|---|
| `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | exit 0，OK |
| CI run（push main） | [47048500181](https://github.com/OOOm/agent-mission-team/actions/runs/47048500181) — success |
| 本次 push 的 validate run 数 | 1（收窄生效：只有 push main 一次） |
| tag | `v0.6.0` → `9ffb421`，已 push |

## 发布与安装

| 项 | 结果 |
|---|---|
| origin/main | `347d67b..9ffb421`（含 e12e9af / 42964b5 / d04b030 / 9ffb421） |
| profile `~/.dsh/profiles/desktop` | `dsh-agent-mission-team` 0.5.1 → 0.6.0，依赖 `github:OOOm/agent-mission-team#v0.6.0` |
| 安装内容核对 | `agents/` 含 `mission-steward.md`；`references/` 含 `delivery-loop.md` |
| 生效条件 | 需重启 DSH Desktop（CLI 提示），新会话才会加载新 Skill |
| GitHub Release | v0.6.0（2026-12-03），资产 `dsh-agent-mission-team-0.6.0.tgz`（114549 B）+ `SHA256SUMS.txt`；latest，非 draft/prerelease |

## 残余

- Release 资产从 tag 干净构建（`git archive v0.6.0`），不混工作区未跟踪文件；`sha256sum -c SHA256SUMS.txt` 可用。
- 发现历史缺口：`v0.5.1` 有 tag 但没有 Release（`gh release list` 只有 v0.4.0 / v0.5.0 / nightly）。本 Mission 不回填，另行确认。
- 分支上的裸 push 不再有 CI 反馈；开 PR 前必须本地跑 `check_package`（协议已要求，且画像的批量计划写明）。
- `dsh --profile desktop --dump-config` 在本机无输出，未作为验证依据；以 profile 依赖与安装文件核对为准。
