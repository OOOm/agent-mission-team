# Agent Mission Team

一套平台无关的 Git-Native AI 团队协作包。一个需求创建一个 Mission：由 Owner-Agent 编排团队，Review 工作线负责技术塑形，Delivery 工作线负责实现；Developer 可以按已批准的 Team Manifest 拉起一层 Sub-Agent。

完整可视化规范：[docs/playbook.html](docs/playbook.html)。

## 包形态

这个目录同时提供两种形态：

1. **通用 Skill**：`skills/agent-mission-team/`
2. **DeepSeek Harness Bundle**：根目录的 `package.json` 和 `cordis.patch.yml`

Skill 是指令和资源目录；DSH Plugin/Bundle 是 npm 包装层，负责把本包中的 Skill 挂载到 DSH。

## Codex

把技能目录复制到项目级或用户级 Skill 目录：

```bash
mkdir -p <project>/.agents/skills
cp -R skills/agent-mission-team <project>/.agents/skills/
```

如果使用的是用户级 Codex Skill 目录，可改为：

```bash
mkdir -p ~/.codex/skills
cp -R skills/agent-mission-team ~/.codex/skills/
```

在支持项目记忆的客户端中，可把以下约定加入 `AGENTS.md`：

```text
Use the agent-mission-team skill for requirements that need a multi-agent Mission.
Do not spawn teams until the user approves the Mission Team Manifest and locale.
```

## DeepSeek Harness

从包含本目录的路径安装 DSH bundle：

```bash
dsh plugin --profile mission-demo add ./agent-mission-team
dsh --profile mission-demo --dump-config
dsh --profile mission-demo
```

也可以先打包再安装：

```bash
npm pack
dsh plugin --profile mission-demo add ./dsh-agent-mission-team-0.1.0.tgz
```

DSH 插件通过 `cordis.patch.yml` 挂载 `@deepseek-ai/dsh-skill-filesystem`，并把 `skills/` 注册为 Skill 目录。

## CodeBuddy

把通用 Skill 复制到项目级目录：

```bash
mkdir -p <project>/.codebuddy/skills
cp -R skills/agent-mission-team <project>/.codebuddy/skills/
```

如果 CodeBuddy 需要子代理定义，可把 `references/agent-prompts.md` 中的角色提示配置为 `.codebuddy/agents/` 下的 Agent，并在 Mission 启动时只启用已批准的团队。

## 使用方式

对 Agent 说：

```text
Use agent-mission-team for this requirement:
<需求原文>
```

Owner-Agent 会先：

1. 检查当前仓库和平台能力。
2. 形成 Mission 草案和完整 Team Manifest。
3. 确认用户语言偏好、Git 产物语言、代码注释语言和时区。
4. 列出 Owner-Agent、Review、Delivery、Developer Sub-Agent 和权限边界。
5. 等待用户明确批准。

未获批准前，不得创建子 Agent、扩展团队或开始实现。

## 目录

```text
agent-mission-team/
├── .github/                     校验 CI 与 Mission Issue 模板
├── docs/playbook.html           完整可视化规范
├── package.json                 DSH bundle manifest
├── cordis.patch.yml             DSH Skill provider 挂载层
├── paths.cjs                    bundle 内 Skill 目录解析
├── scripts/check_package.py     包结构与示例校验（本地与 CI）
├── skills/agent-mission-team/   通用 Skill 核心
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   ├── scripts/
│   └── assets/
│       ├── templates/
│       └── examples/minimal-mission.json
├── CONTRIBUTING.md              贡献约定
├── SECURITY.md                  安全报告流程
├── LICENSE
└── README.md                    接手说明
```

## 安全边界

- 本包不会自动创建远程 Issue、MR/PR 或 Agent。
- 脚本默认只在本地生成 Mission 草案。
- Git 平台写入、公开发布、凭据和不可逆动作必须获得用户明确授权。
- Sub-Agent 只向父 Developer 汇报，最终对外结果由 Parent Developer 统一提交。
