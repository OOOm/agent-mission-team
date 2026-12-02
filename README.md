# Agent Mission Team

一套平台无关的 Git-Native AI 团队协作包。一个需求创建一个 Mission：由 Owner-Agent 编排团队，Review 工作线负责技术塑形，Delivery 工作线负责实现；Developer 可以按已批准的 Team Manifest 拉起一层 Sub-Agent。

完整可视化规范：[docs/playbook.html](docs/playbook.html)。

## 包形态

这个目录同时提供三种形态：

1. **通用 Skill**：`skills/agent-mission-team/`
2. **DeepSeek Harness Bundle**：根目录的 `package.json` 和 `cordis.patch.yml`
3. **CodeBuddy Plugin/Marketplace**：根目录的 `.codebuddy-plugin/` 和 `agents/`

Skill 是核心；DSH Bundle 和 CodeBuddy Plugin 是两种一等分发形态，分别通过 `dsh plugin` 与 `codebuddy plugin` 安装。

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

本目录同时是 DSH Bundle：`package.json` 的 `dsh.bundle.patch` 指向 `cordis.patch.yml`，后者插入一行 `@deepseek-ai/dsh-skill-filesystem`，用独立 `providerName` 只扫描本包的 `skills/`，不会改变项目级或用户级 Skill 根。兼容版本由 `engines.dsh` 声明（当前 `^0.2.3-alpha.2`）。

从包含本目录的路径安装 DSH bundle：

```bash
dsh plugin --profile mission-demo add ./agent-mission-team
dsh --profile mission-demo --dump-config   # 确认 agent-mission-team-skills 行已组合
dsh --profile mission-demo
```

也可以在 DSH Web 的 Plugins 页用 Add plugin 安装本目录。安装后：

- Plugin Manager 从 `locale/en.json`、`locale/zh.json`、`icon.svg` 读取本包的标题、描述和图标。
- 会话 Skill 目录中出现 `agent-mission-team`；该 provider 与默认 provider 相互独立。
- 移除：`dsh plugin --profile mission-demo remove dsh-agent-mission-team`。

也可以先打包再安装：

```bash
npm pack
dsh plugin --profile mission-demo add ./dsh-agent-mission-team-0.4.0.tgz
```

### 用 npx 安装与自更新

仓库自带 `bin/dsh-agent-mission-team.mjs`，它把安装、更新、卸载委托给本机 `dsh plugin`（内部转发 pnpm），所以 npx 只需拉取一个无依赖的小入口，不必手工改 profile。未发布到 npm 时直接走 GitHub 源：

```bash
npx -y github:OOOm/agent-mission-team install --profile desktop
npx -y github:OOOm/agent-mission-team update  --profile desktop
npx -y github:OOOm/agent-mission-team status
npx -y github:OOOm/agent-mission-team uninstall --profile desktop
```

- `install` 在已安装时自动走更新并保持现有来源（npm 安装不会被悄悄换成 GitHub），因此首次安装和日常更新可以共用一条命令。
- `--profile` 省略时依次读取 `DSH_PROFILE`、唯一已安装的 profile、`desktop`（存在时）、`web`。
- 更新执行 `dsh plugin … update --latest`：pnpm 只在 `update` 时把 `github:` 依赖重新解析到默认分支最新 commit，重复 `add` 会沿用锁文件里的旧 commit。
- 发布到 npm 后也可以改用 `npx -y dsh-agent-mission-team@latest update --profile desktop`；自定义来源用 `--source <spec>`（例如 `--source .` 安装本地目录）。
- 由 `dsh plugin add ./agent-mission-team` 产生的 `link:` 本地安装不会被 npx 覆盖，避免误替换开发副本；确认要切换成远端源时加 `--force`：

```bash
npx -y github:OOOm/agent-mission-team install --profile desktop --force
```

更新或安装后重启对应 Harness，再用 `dsh --profile <name> --dump-config` 确认 `agent-mission-team-skills` 行。

## CodeBuddy

本目录同时是 CodeBuddy 插件与 Marketplace：`.codebuddy-plugin/plugin.json` 声明插件，`.codebuddy-plugin/marketplace.json` 提供 `agent-mission-team` 市场条目，`skills/` 与 `agents/` 是默认组件目录。已验证 CodeBuddy Code 2.188.1 的 `plugin validate`、本地 marketplace add 和 project scope install。

安装插件（推荐，团队共享）：

```bash
codebuddy plugin marketplace add OOOm/agent-mission-team
codebuddy plugin install agent-mission-team@agent-mission-team --scope project
codebuddy plugin list
```

也可以从本地目录安装：

```bash
codebuddy plugin marketplace add /path/to/agent-mission-team
codebuddy plugin install agent-mission-team@agent-mission-team --scope project
```

如果只想把 Skill 和角色 Agent 复制到项目或用户目录：

```bash
python3 scripts/install_codebuddy.py --scope project   # -> ./.codebuddy
python3 scripts/install_codebuddy.py --scope user      # -> ~/.codebuddy
python3 scripts/install_codebuddy.py --scope project --force  # 覆盖已有副本
```

安装后：

- Skill `agent-mission-team` 出现在项目/用户 Skills 中，可通过 `/agent-mission-team` 手动触发，也可被模型自动调用。
- 四个角色 Agent 出现在 `/agents`：`mission-owner`、`mission-reviewer`、`mission-developer`、`mission-subagent`；插件安装时显示为 `agent-mission-team:` 命名空间。
- 安装器会幂等更新 `.codebuddy/CODEBUDDY.md` 的 `agent-mission-team` 标记段，不覆盖其他内容。
- 移除：`codebuddy plugin uninstall agent-mission-team --scope project`，或删除复制出的 Skill/Agent 与标记段。

插件 Agent 只使用 CodeBuddy 支持的字段（`name`、`description`、`model`、`effort`、`maxTurns`、`tools`、`disallowedTools`、`skills`、`memory`、`background`、`isolation`），不使用 `hooks`、`mcpServers`、`permissionMode`。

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
├── .codebuddy-plugin/           CodeBuddy plugin.json 与 marketplace.json
├── .github/                     校验 CI 与 Mission Issue 模板
├── agents/                      CodeBuddy 角色 Agent（mission-owner 等 4 个）
├── bin/dsh-agent-mission-team.mjs  npx 安装/更新入口（转发 dsh plugin）
├── docs/playbook.html           完整可视化规范
├── locale/                      DSH 插件标题与描述（en、zh）
├── icon.svg                     DSH 插件图标
├── package.json                 DSH bundle manifest（含 engines.dsh）
├── cordis.patch.yml             DSH Skill provider 挂载层
├── paths.cjs                    bundle 内 Skill 目录解析
├── scripts/check_package.py     包结构、DSH/CodeBuddy 元数据与打包校验
├── scripts/install_codebuddy.py 安装 Skill/Agent 到 .codebuddy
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
