# Delivery Profile

- Repository: OOOm/agent-mission-team
- Recorded by: ORCH-01（Mission ATO-2026-012）
- Last verified: 2026-12-26（v0.8 单 Agent + Loop 交付：SKILL/schema/validator/init/模板/文档重写；check_package、118 单测与 npm pack --dry-run 通过）
- Next review: 触发条件、必需检查、发布步骤或路径过滤变化时

## Facts

| # | 事实 | 值 | 状态 | 证据 |
|---|---|---|---|---|
| 1 | 触发条件 | `pull_request` + `push` 仅 `main`（分支 push 不启动流水线，PR 只由 `pull_request` 触发一次）；另有 nightly 的 `schedule` | verified | `.github/workflows/validate.yml` 的 `on:`；`nightly.yml` |
| 2 | 单次成本 | 一个 `package` job：checkout、Python 3.12、Node 24、`check_package.py`（含 Agent Skills 元数据、evals 结构、schema 校验、示例/init 冒烟、本地 Missions、打包对差）、`unittest discover`（118 个）、`npm pack --dry-run`；本地约 4–5 秒，CI 墙钟未测 | verified（本地）/ unverified（CI 墙钟） | 本地计时；CI run 时长未记录 |
| 3 | 必需检查 | `validate`；是否设为 required check 未读分支保护 | unverified | 未读分支保护设置 |
| 4 | 怎么进主干 | Mission 直接提交本地 `main`（010、011 均如此），push 到远端需 Owner 确认；PR 非强制 | verified | `git log`、`missions/ATO-2026-010/MISSION.md` |
| 5 | 怎么发布 | annotated tag + GitHub Release；tag `v0.6.0` 与 Release 均已存在（2026-12-03T06:17Z，含 tarball + SHA256SUMS）；profile 实际依赖 `github:OOOm/agent-mission-team#v0.6.0`；npm 未发布；v0.5.1 有 tag 无 Release | verified | `docs/releasing.md`；`gh release list`；`git ls-remote --tags origin`；`~/.dsh/profiles/desktop/package.json` |
| 6 | docs 与小改 | `docs/` 不再整目录入包：`package.json` 的 `files` 列 7 个已跟踪的 docs 文件，**新增 docs 文件默认不入包**（需手动加白名单，`check_package.py` 不会报错）；无 `paths` 过滤，docs-only 也跑全量 | verified | `package.json` 的 `files`；`git ls-files docs`；`validate.yml` |
| 7 | Mission 记录 | `missions/` 已纳入版本控制（入库前脱敏本机路径），`git ls-files missions` 非空；`check_missions()` 因此在 CI 里真正执行 | verified | `.gitignore`、`git ls-files missions`、`scripts/check_package.py` 的 `check_missions()` |

## 由画像推出的批量计划

```text
本仓库走「本地 main 直接提交」：一次 push main = 1 次 run。
若改用 PR：预期 1 次 PR run + 1 次 main run（分支 push 不再额外触发 push）；
前提是开 PR 前把 Review 修复攒完。
路径感知：不做。单 job 约 4–5 秒，拆分维护成本高于收益。
```

## 未核实

- 必需检查是否包含 `validate` —— 未读分支保护 / rulesets —— 需要仓库管理员确认。
- CI 墙钟时间 —— 未拉历史 run —— 需要 GitHub Actions 记录。
- Pages 的部署触发方式 —— 本仓库有 `docs/.nojekyll`，但未见 pages workflow —— 需要仓库设置确认。

## 规则

- 本文件是仓库状态，不是 Mission Manifest、不是批准，也不授予任何权限。
- 每个事实都要有证据（路径、命令或 run 链接）；`unverified` 是合法值，猜测不是。
- 触发条件、分支保护、发布步骤或路径过滤一变，就在同一个改动里更新本文件。
- Steward 在 Intake 先读；Owner-Agent 记录；Review 用 FLOW-REVIEW 的 CI 次数与它对照。
