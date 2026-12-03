# Mission ATO-2026-004

## Objective

把仓库文档从安装说明书升级为产品落地页：首屏讲清定位与价值、5 分钟可验证上手、三种分发形态可选、内部分析文档归位，并按批准范围启用 GitHub Pages 产品首页；所有对外主张必须能指回仓库证据。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: feature
- Risk: low
- Autonomy: A0

## Language and time

- User language: zh-CN
- Git artifact language: zh-CN
- Code comments: match-file
- Protocol tokens: en
- Timezone: Asia/Shanghai
- Date format: ISO-8601

## Scope

### Allowed paths

- README.md
- README.en.md
- docs/
- locale/
- CONTRIBUTING.md
- SECURITY.md
- CHANGELOG.md
- research/
- missions/ATO-2026-004/evidence/

### Forbidden paths and actions

- skills/
- agents/
- bin/
- scripts/
- package.json
- cordis.patch.yml
- paths.cjs
- .codebuddy-plugin/
- .github/
- missions/ATO-2026-001/
- missions/ATO-2026-002/
- missions/ATO-2026-003/
- missions/ATO-2026-004/mission.json
- missions/ATO-2026-004/MISSION.md
- missions/ATO-2026-004/TEAM_CHARTER.md
- missions/ATO-2026-004/DOCS-BRIEF.md
- missions/ATO-2026-004/decisions/
- missions/ATO-2026-004/reviews/

### Non-goals

- 不改 SKILL.md 协议语义、validator、init 脚本与 bin/ 入口
- 不新增运行时、CLI 或调度器
- 不做定价、商业化或竞品品牌叙事
- 不伪造截图、用例数据或未验证的速度倍数
- 不创建远程 Issue；不改版本号

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-01
- Review: REV-01
- Parent Developer: DEV-01
- Developer Sub-Agents: DEV-01-SUB-1 (DEV-01-A)
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 1

## Acceptance

- python3 scripts/check_package.py 通过，npm pack --dry-run 文件清单符合白名单（research/ 与 missions/ 不入包）
- README 首屏不滚动即可看到一句话定位、三条价值、安装命令与可视化入口
- 每条对外主张在 Review 证据表中能指回仓库文件或命令输出
- 术语一致：Mission / Owner-Agent / Team Manifest 保持英文；中英文安装命令与 0.4.0 版本号一致
- push 后由人类 Owner 批准启用 GitHub Pages（main:/docs），并验证 docs/index.html 与 docs/playbook.html 在线可访问

## Approval

Status: approved by human-owner（2026-12-02，会话内明确批准）。

- 批准内容：Team Manifest、locale、A0 自治、允许/禁止路径、D1–D9 交付物，以及 D10 GitHub Pages 仓库设置变更。
- 落库方式：人类 Owner 明确批准「直接提交并 push 到 main」，不走 PR；Review 仍在 push 前完成 diff 复核。
- 闸门 2：Implementation Packet 与 VERIFY-PLAN 需记录后再开始写作。
- 变更任一条件（新增 Agent、扩大路径、改版本号、发 Release）须重新请求批准。

## D10 Pages 说明

- 方式：分支部署 `main:/docs`，不新增 `.github/` workflow；`.github/` 仍为禁区。
- 执行者：ORCH-01 在 main 推送成功后调用仓库 Pages 设置（依赖人类 Owner 在本会话对 D10 的批准）。
- 启用前：README/文档不得出现「在线 / 已上线」表述；启用并验证后再补在线入口。
- 风险控制：`research/` 移出 `docs/` 后不被 Pages 托管；`docs/index.html` 自包含，不引用仓库外资源。

## Closure（2026-12-02）

- 状态：closed。交付：README 落地页化、`docs/` 站点（index/quickstart/faq/releasing/SVG/.nojekyll）、`README.en.md`、playbook 去 Q05 与过度表述、locale 三条工作线、CONTRIBUTING/SECURITY/CHANGELOG、`research/` 归位、`main:/docs` GitHub Pages。
- 提交：`e094b91`（文档改造）与 `ffd0e48`（在线规范入口），均已 push 到 `OOOm/agent-mission-team@main`。
- 验证：GitHub Actions `validate` success；`check_package.py` OK；`npm pack` 44 files；Pages `built`，线上 `https://ooom.github.io/agent-mission-team/` 返回 200；README 架构图在 GitHub 正常渲染。
- 质量门：REVIEW-001 REVISE（5 项已修）→ REVIEW-002 APPROVE；DECISION-001/002 记录在案。
- 残余风险：`README.en.md` 随 npm 包分发（已接受）；`platform-adapters.md` 的 CodeBuddy「Verified」表述在禁区外未动；Pages 依赖仓库设置。
- 后续建议（未纳入本 Mission）：仓库 About/Topics 与社交预览图；npm 发布；把 `docs/*.md` 渲染为多页站；补「5 分钟」与「返工」的基准数据。
