# 5 分钟上手（DSH 主路径）

目标：在一个一次性 profile（本文用 `ato-demo`）里装好 Agent Mission Team，并看到它在写文件之前先给出 Mission 草案、Team Manifest 和语言确认。

前提：已安装 DeepSeek Harness，且版本满足 `^0.2.3-alpha.2 || ^0.3.0-rc.2`。

> 时间说明：「5 分钟」是步骤预算。首次 `npx` 需要下载，网络慢时会更久；下列步骤不含下载等待，时间未实测。

## 0. 确认前置版本

```bash
dsh --version
```

期望：输出满足 `^0.2.3-alpha.2 || ^0.3.0-rc.2`。不满足就先停下，改走文末的 CodeBuddy 或 Codex 路径。

## 1. 装到一次性 profile

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
```

期望：退出码 0，打印当前版本 `0.7.0`；来源在下一步 status 核对。

## 2. 核对安装

```bash
npx -y github:OOOm/agent-mission-team status --profile ato-demo
```

期望：输出一行，含 profile、来源与版本。

## 3. 重启 Harness，确认组合

```bash
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills
```

期望：输出一行含 `agent-mission-team-skills`；有这一行即为装好。

## 4. 触发 Skill

```bash
dsh --profile ato-demo
```

在会话里输入：

```text
Use agent-mission-team for this requirement: <一句需求>
```

期望：它先给 Mission 草案、Team Manifest 和语言确认，并明确等你批准。它可以生成本地 Mission 草案或补齐缺失的交付画像，但不应修改其他项目文件、创建远程工件或拉起 agent。

## 5. 验收第一份工件

批准团队与语言后观察输出：先出现 DECISION、VERIFY-PLAN 或 Implementation Packet，且含可复制的验收命令，而不是直接开始写代码。

## 6. 清理（可选）

```bash
dsh plugin --profile ato-demo remove dsh-agent-mission-team
```

期望：`dsh --profile ato-demo --dump-config` 不再出现 `agent-mission-team-skills` 行。

## 其他形态（各两行）

CodeBuddy（团队共享）：

```bash
codebuddy plugin marketplace add OOOm/agent-mission-team
codebuddy plugin install agent-mission-team@agent-mission-team --scope project
```

成功标志：`codebuddy plugin list` 显示已启用，`/agents` 出现 5 个 `mission-*`。该流程已在 CodeBuddy Code 2.188.1 上验证（证据：提交 19c8c9b 提交说明）。

Codex（把同一份 Skill 随仓库版本化）：

```bash
mkdir -p <repo>/.agents/skills
cp -R skills/agent-mission-team <repo>/.agents/skills/
```

成功标志：新会话的 Skill 列表出现 `agent-mission-team`。用户级目录（示例，以客户端文档为准）：`~/.codex/skills`。

## 下一步

- 概念、边界与常见疑问：[FAQ](faq.md)
- 版本、Release 与 nightly：[发版与维护](releasing.md)
- 完整规范：[playbook.html](playbook.html)
