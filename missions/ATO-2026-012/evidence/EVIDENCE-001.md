# EVIDENCE EVIDENCE-001

```text
[TEAM=ATO-2026-012][TYPE=EVIDENCE]
Mission: ATO-2026-012
Base: 42964b5 · Head: d04b0309b8d8a7058a9ed9b7453008a296fa5dc7
Files: 13（+183 / −11）
```

## 交付

| 文件 | 变更 |
|---|---|
| `references/delivery-loop.md` | 6 个事实、读取命令、写入位置、失效条件、失败模式、本仓库示例 |
| `assets/templates/DELIVERY_PROFILE.md` | 画像模板：事实表（verified/unverified + 证据）、批量计划、未核实、规则 |
| `SKILL.md` | 预检第 1 条扩成交付回路；workflow 第 1 步先读画像；role routing 加 delivery-loop |
| `references/operating-model.md` | Steward 规则新增 Delivery profile 条 |
| `references/agent-prompts.md`、`agents/mission-steward.md` | Steward 先读画像、缺失即补、未知标 unverified |
| `assets/templates/FLOW_REVIEW.md` | `CI runs (MR/PR / main): expected / actual` |
| `docs/playbook.html` | §17.6（6 事实表 + 写入规则 + 判据） |
| `README.md`、`README.en.md` | Steward 段各一条 |
| `CONTRIBUTING.md` | 改 CI/发布/路径时同步画像 |
| `CHANGELOG.md` | 0.6.0 Added |
| `DELIVERY-PROFILE.md`（根） | 本仓库真实画像（dogfood） |

## 验证（d04b030 上）

| 命令 | 退出码 | 结果 |
|---|---|---|
| `npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py` | 0 | OK |
| `python3 skills/agent-mission-team/scripts/test_validate_mission.py` | 0 | 55 tests OK |
| playbook `#steward` 锚点 | — | 1 对 |
| `npm pack --dry-run --json` 检查 `DELIVERY-PROFILE.md` | — | packed=False（不入包） |

## 本仓库画像的关键发现

`validate.yml` 是 `on: push:`（全部分支）+ `on: pull_request:`：开 PR 后每次 push 会触发 push 与 PR 两次 run。这正是 011 规则的适用前提，但本仓库不满足；画像里如实记录，并列为「未改」。

## 残余

- 本仓库 `push` 触发条件未收窄（属 `.github/`，需单独批准）。
- 必需检查（branch protection）与 CI 墙钟未核实，画像标 `unverified`。
- 画像会过期；靠「同一改动更新 + FLOW-REVIEW 对照」兜底，无机器校验。
