# Mission ATO-2026-006

## Objective

用新落地的 hiring_policy/hires 协议真实跑一次 UI 岗位：写 HIRE 简报、拉起临时专家、交付玩具设置页改版、记录证据并按 delivered 结束。

## Repository

- Provider: github
- Repository: OOOm/agent-mission-team
- Base ref: main
- Mission type: research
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

- .bench/dryrun/
- missions/ATO-2026-006/

### Forbidden paths and actions

- skills/
- docs/
- bin/
- package.json
- README.md
- .github/

### Non-goals

- 不改本仓库产品代码
- 不做真实 UI 设计系统升级
- 不 push / 不合并远程

## Team

- Owner-Agent: ORCH-01
- Discovery: DISC-01
- Review: REV-07
- Parent Developer: DEV-05
- Developer Sub-Agents: none
- Communication topology: owner-agent-hub
- Sub-Agents report to: parent developer
- Maximum recursion depth: 0

## Acceptance

- HIRE-001 简报与 hiring_policy/hires 字段通过 validator
- UI 专家只改 index.html 与 styles.css，check.py 通过
- 产出证据并按 status=delivered 结束，Mission 关闭

## Approval

Status: pending user confirmation.

Implementation and Agent spawning must not start until the user confirms:

1. the complete team configuration;
2. language preferences and timezone;
3. autonomy and approval boundaries;
4. allowed and forbidden scope.

## Progress

| Date | Actor | Event |
|---|---|---|
| 2026-12-02 | ORCH-01 | Mission created; hiring_policy + hires declared |
| 2026-12-02 | UI-SPEC-01 | UI dry run delivered; check.py OK |
| 2026-12-02 | ORCH-01 | hire marked delivered; Mission closed |

## Result

- HIRE-001 + `assets/roles/ui.md` used end-to-end.
- Only `index.html` and `styles.css` changed; `check.py` passes.
- `hires[0].status=delivered` with evidence path; manifest validates.
