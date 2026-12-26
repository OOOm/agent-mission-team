# 快速上手（v0.8）

v0.8 的默认形态只有一句话：**一次授权，一个主 Agent，一串看得见的 Loop。**

## 1. 安装

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills
```

看到 `agent-mission-team-skills` 行即为装好（DSH `^0.2.3-alpha.2 || ^0.3.0-rc.2 || ^0.4.0-alpha.1`）。

- CodeBuddy：`codebuddy plugin marketplace add OOOm/agent-mission-team` → `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`。`/agents` 里只有一个可选的只读 `mission-reviewer`。
- Codex：`cp -R skills/agent-mission-team <repo>/.agents/skills/`（示例；以客户端文档为准）。

**有两种记忆后端**：目标项目有 GitHub / GitLab remote → `memory.backend: github|gitlab`，Issue 为主存；没有 remote → `memory.backend: local`，用本地 `missions/<id>/`。

## 2. 让 Agent 起一个 solo Mission

在仓库里对 Agent 说：

> 用 agent-mission-team：把这件需求做成一个 Mission。先给我看交付合同，我批一次；之后按 Loop 自主做完，在会话里报进度。

Agent 会生成 `missions/<id>/mission.json`、`DELIVERY_CONTRACT.md`、`LOOP-LOG.md`。合同上要有：

- 交付物与 **Done when**（命令 / 测试 / 文件 / 证据指针）；
- allowed / forbidden paths、non-goals；
- 验收命令、语言、autonomy；
- `timebox_minutes`、`max_attempts`；
- 什么情况下必须回来问。

**你只需要批这一次。** 批准后 Agent 不再为常规选择问你；只在改范围、不可逆/公开动作、超时、同一验收连续失败 `max_attempts` 次时停下来。

## 3. Loop 播报长什么样

```text
[Loop 1/3] 复现失败 — Done when: pytest tests/test_retry.py -q 红 — 预计 5 分钟
[Loop 1/3] PASS — 证据：FAILED test_retry_waits_for_previous — 用时 3 分钟 — 下一个：Loop 2/3 修复
```

进度是广播，**不用回复**。每个 Loop 只有 PASS/FAIL；最后一个 Loop PASS、证据入库，才算完成。

## 4. 用脚本自查

```bash
python3 skills/agent-mission-team/scripts/validate_mission.py missions/<id>/mission.json
python3 skills/agent-mission-team/scripts/check_delivery.py missions/<id>/mission.json
```

`check_delivery.py` 会查：改动是否都在 `scope.allowed_paths`、是否踩 `forbidden_paths`、合同未批准时是否改了项目文件、关闭时是否每个 Loop 都 PASS 且有证据。非零退出就是没过。

## 5. 旧 team 形态（legacy）

旧 manifest（带 `team_manifest`）仍然可以通过校验。新建旧形态用 `init_mission.py --team`；新 Mission 不需要它。

```bash
python3 skills/agent-mission-team/scripts/init_mission.py --help
```

## 6. 这个包自己怎么校验

```bash
npm test              # check_package.py + unittest discover（当前 124 个单测）
npm pack --dry-run    # 包内容
```
