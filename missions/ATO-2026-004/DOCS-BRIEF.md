# ATO-2026-004 文档简报：文档怎样才算「吸引人且不吹」

- 读者：REV-01 / DEV-01。这是 README 改写的唯一口径，不是终稿文案；引用时保留本文的证据行号。
- 时点：2026-12-02，`main@7cbcab1`，包版本 0.4.0，CI = `check_package.py` + `npm pack --dry-run`。
- 总原则：每句对外主张要么能指回文件/命令，要么删掉。指不回的，进第 11 节「待补证据」，不要进 README。

## 0. 事实基线（先对齐，避免吹）

| 声称 | 实测/证据 | 对外口径 |
|---|---|---|
| 公开仓库热度 | GitHub API：`stargazers_count: 0`、`forks: 0`、`open_issues: 0` | 不写任何社交证明；不用 star/下载量做卖点 |
| npm 已发布 | `registry.npmjs.org/dsh-agent-mission-team` → `{"error":"Not found"}` | 只写 GitHub 源；`@latest` 一条标注「发布后可用」 |
| 有在线首页 | GitHub API：`has_pages: false` | 不写「在线体验」；`docs/playbook.html` 在 GitHub 上是源码页 |
| 运行时 | 无调度器/队列/模型路由；脚本只写本地文件、只校验 JSON（`agent-team-os-assessment.md` 4.1） | 写「零运行时」，这是真差异，不是谦虚 |
| 分发 | 三种形态共用 `skills/agent-mission-team/`，不各自打包（README:15，`package.json` files 白名单） | 写「一份 skills/，三种宿主」 |
| 前置版本 | `engines.dsh: ^0.2.3-alpha.2`（package.json:11-13）；本机 `dsh --version` 实测为 `0.2.3-alpha.2` | 安装前必须可见，否则用户装完才炸 |

> 注意：Mission 验收与当前事实有冲突。`mission.json` 的 acceptance 要求「docs/index.html 与 docs/playbook.html 在 GitHub Pages 在线可访问」，但实测 `has_pages: false`；启用 Pages 是仓库级设置（若走 Actions 发布还需 `.github/workflows/`，而 `.github/` 在本 Mission 的 forbidden_paths 里），需 Owner 手动操作。本简报按「Pages 未启用」设计，不假设在线首页；这两条验收需 Owner 重写或另开 Mission，否则 Review 无法结项。

## 1. 一句话定位（≤24 字）

**主句：先批准团队，再让 AI 写代码的 Git 协作协议**（22 字符）

- 备选 A（搜索友好）：一个需求一个 Mission，证据留在 Git（20 字符）
- 备选 B（分发友好）：一份 skills/，装进三种宿主（17 字符）

取舍：主句选「先批准 → 再写代码」，因为这是仓库唯一难以复制、且能被文件证明的性质（`SKILL.md:14-24`、`mission-reference.md:79-93`）；「AI 团队协作」已被用滥，且暗示有运行时。「一个需求一个 Mission」适合做副标题/关键词，因为它是可检索的行业词；「三种宿主」只适合做分发段标题——把它放首屏，正是现在 README 的病。**弃用**「提升研发效率」「多 Agent 编排平台」「AI 研发 OS」：前者不可证，后两者与仓库事实相反（无运行时、不调度）。

## 2. 目标受众（按优先级）

**P1 已在用 DSH/Codex/CodeBuddy 的个人开发者（AI 编程熟手）**
他从哪来：GitHub 搜索 `agent skill`、DSH 插件目录、Release 页、同事转发。
第一分钟想看到：这是什么 + 一条能跑的命令 + 装完会话里多出什么。
什么会让他关页面：首屏先讲三种形态和目录树；命令要求先 clone 到某个目录却不说明；没有版本前置。

**P2 2–8 人团队的 Tech Lead / 工程经理（已被 AI 生成代码的评审负担咬过）**
他从哪来：团队内分享、GitHub topic、技术群、博客。
第一分钟想看到：谁批准什么、越界会怎样、失败/降级路径、维护成本（有没有服务要运维）。
什么会让他关页面：「全自动 AI 团队」叙事；只有架构图没有可执行命令；不写不适用场景；门面上出现内部分析和商业化思考。

**P3 协议/工具作者与潜在贡献者**
他从哪来：README 目录、playbook、CONTRIBUTING。
第一分钟想看到：协议与宿主职责的边界、本地验证命令、目录结构、许可以及「哪些不能改」。
什么会让他关页面：README 与 CONTRIBUTING 说法冲突；无法在本地验证；产品门面混入内部 Mission 记录。

排序理由：P1 决定 star 与试用，P2 决定团队采用，P3 决定长期维护；首屏只服务 P1，P2 的信息放第二屏，P3 放文末与 CONTRIBUTING。

## 3. 三条价值主张

| # | 一句话 | 可指回的证据 | 状态 |
|---|---|---|---|
| V1 | 没有批准的 Team Manifest 和 locale，就不 spawn、不改文件；`validate_mission.py` 会拒绝未批准的 manifest。 | `SKILL.md:14-24`、`SKILL.md:37-43`、`mission-reference.md:79-93`、`skills/agent-mission-team/scripts/validate_mission.py`（approval 校验） | 已可证明（限协议与校验器，见注①） |
| V2 | Review 先交出 Implementation Packet、验收命令和测试矩阵，Delivery 只在批准的文件边界内实现。 | `operating-model.md:42-51`、`:53-61`、`SKILL.md:59-69`、`assets/templates/{ASSIGNMENT,DECISION,VERIFY_PLAN}.md`；playbook.html 第 11 节有 Implementation Packet 模板 | 已可证明（机制与工件；「少返工」需补证据，见注②） |
| V3 | 零运行时：只有 Skill、模板和两个校验脚本；没有服务、数据库、调度器，决策与证据留在 Git。 | `package.json:25-43`（files 白名单）、`scripts/init_mission.py`、`validate_mission.py`、`agent-team-os-assessment.md` 4.1/4.6 | 已可证明 |

注①：能证明的是「协议要求 + 校验器拒绝」，不能证明「所有宿主都会物理阻止」。文案写「协议要求」和「校验器会拒绝」，不写「自动阻止」。
注②：「返工更少 / 评审更快」目前无对照数据，只能写成设计意图（「把返工挡在实现之前」），不能写成结果；要写结果必须先做 `agent-team-os-assessment.md` §5 的基准。

其余主张的状态：V2 的「少返工」= **需补证据**；「比单 Agent 快 N 倍」「替代工程师」「生产级/企业级」= **不能说**。三条价值本身都只承诺机制，不承诺结果。

## 4. README 信息架构

### 4.1 首屏（1440×900 不滚动，总预算 ≤420 中文字符，含 2 行代码）

| 序 | 区块 | 目的 | 内容（可直接用的草稿） | 字数预算 | 不要放什么 |
|---|---|---|---|---|---|
| 1 | H1 + 定位 + 一句解释 | 3 秒判断是不是同类 | `Agent Mission Team`／**先批准团队，再让 AI 写代码的 Git 协作协议**／一个需求一个 Mission（一次需求的完整工作单元）：先定实现边界与验收命令，再让 Agent 写代码，决策和证据留在 Git。 | ≤24 字 + ≤65 字 | 三种形态、目录树、版本史、Owner-Agent 等未解释术语 |
| 2 | 事实条（纯文本，非徽章） | 去魅 + 建立可信 | `v0.4.0 · MIT · 零运行时 · DSH / CodeBuddy / Codex` | ≤48 字符 | star 徽章、下载量、CI 徽章墙（0 star 暴露短板） |
| 3 | 三条价值 | 让 P1/P2 各自命中一行 | ① 批准后才动手：未确认团队与语言，不 spawn、不改文件。② 评审在前：先有 Implementation Packet（实现包）和验收命令。③ 零运行时：没有服务、数据库或调度器，证据留在 Git。 | 3 × ≤32 字 | 未验证倍数、「提效」、竞品名 |
| 4 | 唯一安装命令 | 让「现在就能试」成立 | `npx -y github:OOOm/agent-mission-team install --profile ato-demo`<br>`dsh --profile ato-demo --dump-config \| grep agent-mission-team-skills`<br>看到 `agent-mission-team-skills` 行即为装好；需 DSH `^0.2.3-alpha.2`。 | 代码 2 行 + ≤32 字 | nightly、`--force`、tarball、本地目录安装、npm 未发布渠道 |
| 5 | 次入口（一行三链） | 分流，不让首屏变目录 | 5 分钟上手 · 三种形态怎么选 · 规范全文（`docs/playbook.html`；锚点按最终标题自动生成） | 3 个链接 | 5 个以上链接；无标题的裸链接 |
| 6 | （条件）在线预览 | 仅在 Pages 启用后加 | 在线规范：`https://ooom.github.io/agent-mission-team/`（若启用） | 1 行 | Pages 未启用时出现任何「在线」字样 |

首屏纪律：只出现 1 条安装命令（+1 行校验）、1 个版本号、3 个链接；`Mission`、`Implementation Packet`、`spawn` 首次出现必须同位括注；英文 token 不翻译（见第 9 节）。

### 4.2 第二屏顺序（折叠前）

1. **30 秒差异化**：3 句，见第 6 节。
2. **三种形态怎么选**：3 行判断表，见第 5 节；「Codex 是 Skill 的一种落地方式，不是第四种形态」写在这里。
3. **5 分钟上手（DSH 主路径）**：见第 7 节；CodeBuddy/Codex 各自折叠成 2 行备选。
4. **它不做什么 / 什么情况下别用**：3 条，见第 10 节（放折叠之前，这是可信度最高的部分）。
5. **前置与降级**：DSH 版本、Git 平台、无 subagent 时按顺序扮演角色（`SKILL.md:24`）。
6. **工作方式**：8 阶段生命周期折叠图，链到 playbook，不在 README 复述全文。
7. **安全边界**：保留现有 4 条（README:240-245），一字不改也够。
8. **附录**：术语表、目录结构，均折叠。
9. **贡献 / License**：两行，链 CONTRIBUTING。

### 4.3 必须移出首屏（去处与理由）

| 内容 | 去处 | 理由 |
|---|---|---|
| 版本与发版 6 步、tag、`gh release create`（README:160-189） | `CONTRIBUTING.md` 或 `docs/releasing.md` | 贡献者信息；消费者读了只会以为要自己发版 |
| Nightly 全段（README:111-122） | `docs/releasing.md`，README 留 1 行「尝鲜用 nightly，生产用 Release」 | 移动 tag、prerelease 语义是内部维护知识 |
| npx 语义细节：`--force`、`link:` 保护、`pnpm update --latest` 解析（README:78-86） | `docs/releasing.md` | 解释器内部机制，不是使用步骤 |
| `install_codebuddy.py` 三种 scope、Agent 字段白名单（README:143-158） | CodeBuddy 折叠段或 CONTRIBUTING | 第二形态的细节，不该和主路径同权 |
| 目录树（README:210-238，约 25 行） | 折叠，或 `docs/architecture.md` | 首屏外仍占一屏，且多数行与读者无关 |
| `cordis.patch.yml`、`engines`、files 白名单的内部解释（README:42） | `docs/architecture.md` | 实现细节；README 只留「需 DSH ^0.2.3-alpha.2」 |

### 4.4 不可动的硬约束（改写时逐条核对）

- README 必须原样出现 `dsh-agent-mission-team-0.4.0.tgz`（`check_package.py:171-179`）。发版段可移走，但固定版本安装那一行连同 tarball 名要留在 README。
- 必须原样出现 `npx -y github:OOOm/agent-mission-team install` 与 `npx -y github:OOOm/agent-mission-team update`（`check_package.py:507-510`）。首屏命令正好复用前者。
- 三种形态共用一份 `skills/`，不得为写文档新增副本；`docs/` 已在 `package.json` files 白名单内，新增 md 不必改打包，但 `check_packed_files` 只校验既有必需项，不校验新文件（`check_package.py:428-471`）。

## 5. 三种形态选择指南

| 你的情况 | 选它 | 动作 | 成功标志 |
|---|---|---|---|
| **默认**：已装 DSH，想跟着仓库更新 | DSH Bundle | `npx -y github:OOOm/agent-mission-team install --profile <名字>`（已装则自动走 update） | `--dump-config` 出现 `agent-mission-team-skills` 行 |
| 团队统一用 CodeBuddy Code（2.188.1 验证过），要团队共享 | CodeBuddy 插件/Marketplace | `codebuddy plugin marketplace add OOOm/agent-mission-team` → `codebuddy plugin install agent-mission-team@agent-mission-team --scope project` | `codebuddy plugin list` 显示已启用；`/agents` 出现 4 个 `mission-*` |
| 用 Codex，或要把规范随仓库版本化、不装宿主插件 | Skill 复制（同一份 skills/） | `cp -R skills/agent-mission-team <repo>/.agents/skills/` | 新会话 Skill 列表出现 `agent-mission-team` |

写一句选择原则即可：「三种形态共享同一份 `skills/`，选一个装；重复安装不会多出能力，只会让排障多一个变量。」

当前 README 让用户困惑的点：

1. 标题说「三种形态」，正文却列出四个入口（Codex 单列一章），读者以为要装两遍。→ 明确 Codex 属于 Skill 形态，并把三个入口并排。
2. DSH 一节给了 6 种装法（本地目录、`npm pack`+tgz、`gh release download`、npx main、固定 Release、nightly），没有一句「你现在该用哪条」。→ 首屏只留 npx main，其余折叠为「其他装法」。
3. `--profile mission-demo` 与 `--profile desktop` 混用（README:47、72），读者不知道自己的 profile 叫什么。→ 全文统一 `<profile>`，并给一句「不确定就先跑 `npx -y github:OOOm/agent-mission-team status`」。
4. 「未发布到 npm 时走 GitHub 源」（README:67）让读者以为可能已发布；实测 registry 404。→ 直接写「当前只从 GitHub 源安装；npm 发布后再加 `@latest` 一条」。
5. 首屏没写 DSH 版本要求，装完才可能不兼容。→ 把 `^0.2.3-alpha.2` 放进命令块下方一行。
6. 「可视化规范」链接指向 `docs/playbook.html`，但无 Pages 时 GitHub 只显示源码。→ 链接文案改为「规范全文（HTML 源文件，下载后浏览器打开）」，或补一份 `docs/playbook.md` 供 GitHub 直接渲染（由 Review 定）。

## 6. 30 秒差异化（≤3 句，可直接贴）

> 普通 multi-agent 编排解决的是「怎么让多个 Agent 同时跑」；它解决的是「跑之前谁批准、跑的时候边界在哪、跑完证据在哪」。它不带运行时，也不抢你的聊天窗口——同一份 Mission 可以在 DSH、CodeBuddy 或 Codex 里执行，结果留在 Git。你得到的不是更快的 Agent，而是更少返工、可审计的交付。

注意：末句「更少返工」目前是设计意图而非实测结论；若 Review 要求更严，改为「你得到的不是更快的 Agent，而是一条能回放的决策与证据链」。

## 7. 5 分钟上手（主路径只有 DSH）

| 步 | 做什么 | 命令 | 成功标志（可验证） |
|---|---|---|---|
| 0 | 前置检查 | `dsh --version` | 版本满足 `^0.2.3-alpha.2`；不满足就停在「备选」段，别往下走 |
| 1 | 装到一次性 profile | `npx -y github:OOOm/agent-mission-team install --profile ato-demo` | 退出码 0，输出来源 `github:OOOm/agent-mission-team` 与版本 0.4.0 |
| 2 | 核对安装 | `npx -y github:OOOm/agent-mission-team status --profile ato-demo` | 显示 profile、来源、版本三行 |
| 3 | 重启 Harness，确认组合 | `dsh --profile ato-demo --dump-config \| grep agent-mission-team-skills` | 输出一行含 `agent-mission-team-skills` |
| 4 | 触发 Skill | `dsh --profile ato-demo`，输入 `Use agent-mission-team for this requirement: <一句需求>` | 它先给 Mission 草案、Team Manifest 和语言确认，明确「等你批准」；此步不应改任何文件 |
| 5 | 验收第一份工件 | 批准后观察 | 先出现 DECISION / VERIFY-PLAN 或 Implementation Packet，且含可复制的验收命令；不是直接开写 |
| 6 | 清理（可选） | `dsh plugin --profile ato-demo remove dsh-agent-mission-team` | `--dump-config` 不再出现该行 |

- 标题写「5 分钟上手」可以，但下面必须补一行：「首次 `npx` 需下载，网络慢时会更久；上述步骤不含下载等待。」时间要实测后再承诺（第 11 节）。
- 备选一（CodeBuddy，2 行）：`codebuddy plugin marketplace add OOOm/agent-mission-team` → `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`；成功标志：`/agent-mission-team` 可手动触发。
- 备选二（Codex，2 行）：`cp -R skills/agent-mission-team <repo>/.agents/skills/`；成功标志：新会话能看到 Skill，且先产出 Mission 草案而非直接改码。

## 8. 语气与禁区

**可以这么说**（每条都给动作和对象，不给形容词）：

- 「生成 Mission 草案」「校验 approval 状态」「拒绝未批准的 Team Manifest」——动词可执行、可复现。
- 「宿主没有 subagent 时，按顺序扮演四个角色」——写降级路径，不装全能。
- 「0.4.0（2026-12-02）：`engines.dsh` 为 `^0.2.3-alpha.2`」——数字带时点和出处。
- 「它不并行调度 Agent，也不创建 worktree」——主动划界，比补十句优点有用。

**不能这么说**：

| 类型 | 反例 | 替代写法 |
|---|---|---|
| 未验证倍数/时间 | 「比单 Agent 快 3 倍」「45 秒交付」「返工减少 60%」 | 「把返工挡在实现之前；具体收益取决于任务，暂不承诺倍数」 |
| 竞品点名对比 | 「不像 Agent Team OS / Cursor / Devin 那样……」 | 不提名字，只描述机制差异（「不提供调度器」） |
| 夸张体 | 「一键拥有 AI 研发团队」「重新定义协作」「无限扩展」「生产级/企业级」 | 「一条命令装上 Skill；团队配置仍要你批准」 |
| 虚假社交证明 | 「社区活跃」「已被众多团队采用」 | 删掉；改用「MIT、脚本可本地校验、无外部服务」 |
| 能力越界 | 「自动并行多个 Agent」「自动创建 Issue/PR」 | 「子 Agent 需宿主支持；远程写入需显式授权（`SECURITY.md`）」 |
| 渠道误导 | 「npm 一键安装」「在线体验」 | 「GitHub 源安装」「仓库内 HTML 规范，Pages 未启用」 |
| 把内部判断当卖点 | 引用 `agent-team-os-assessment.md` 里的「4× 不成立」或竞品定价 | 内部分析不进产品门面；README 不链接该文件 |

格式纪律：不用感叹号，不堆 emoji，不用「最/唯一/首个」，除版本号外不写没出处的数字。表中竞品名仅作内部反例，不得出现在 README 或任何对外文案。

## 9. 术语表（固定译法，全文一致）

| 术语 | 固定写法 | 说明 / 禁用 |
|---|---|---|
| Mission | 保留英文 | 一个需求的完整工作单元；不译「任务/项目」 |
| Human Owner | 人类 Owner | 不写「老板/客户」 |
| Owner-Agent | 保留英文 | 编排角色；不写「主 Agent/总控 Agent」 |
| Mission Team | 保留英文 | 不写「任务团队」 |
| Team Manifest | 保留英文，首现括注「团队清单」 | 不写「团队配置单/花名册」 |
| lane | 工作线 | `Discovery lane` = Discovery 工作线；不译「泳道」 |
| Discovery / Review / Delivery | 保留英文，首现各注一次（发现/评审/交付） | 之后不再夹注，避免中英混排 |
| Implementation Packet | 保留英文，首现括注「实现包」 | 不写「实现方案包/开发包」 |
| Developer Sub-Agent | 开发者子 Agent（Sub-Agent） | 不写「子代理/下级 Agent」 |
| autonomy | 自治等级 A0–A3 | A0–A3 原样；不译「自主权」 |
| Evidence / DECISION / VERIFY-PLAN | 保留大写 token | 作为协议字段不译；解释用中文句子包裹 |
| Git-Native | 保留英文 | 不把「Git 原生」当名词用 |

规则：协议 token（`mission_id`、`A0`、`read/write`、`v0.4.0`）一律原样；中文只包裹解释，不改 token。

## 10. 不适用场景（放在第二屏，不藏进 FAQ）

1. **没有 Git 托管、Issue/PR、CI 的本地项目**：协议一半价值在 Git 通信总线和证据链，用不上；Fast Lane 也仍是额外开销。
2. **只想让多个 Agent 并行跑、不要审批的人**：本包不含调度器，不自动建 worktree，WIP 还限制在 Ready ≤3、Delivery ≤2；它和「更快更多 Agent」是反方向。
3. **需要合规认证、审计报告、SLA 的组织**：这里只有协作协议、模板和本地校验器，不是审计/合规产品，也不提供任何在线服务。

为什么写「不适合」反而增加可信度：它提前排除错误买家，减少「装了发现不是想要的」的失望；0 star 阶段，可信度只能来自「作者知道边界」，而不是「什么都能」；把非目标写在前面，等于替读者做完了判断，也会反衬出适用场景是真的成立；最后，它和 SKILL 自身「先批准再动手」的气质一致——文档自己遵守同一套规则。

## 11. 落地检查清单与待补证据

改写完成的判定（逐条勾）：

- [ ] 1440×900 首屏不滚动，能看到定位、3 条价值、1 条安装命令（+1 行校验）、3 个链接，总字符 ≤420。
- [ ] 全文只有一条主安装路径；其余装法折叠并标「进阶/其他装法」。
- [ ] 每条价值主张能指回第 3 节的文件行号；指不回的一律删。
- [ ] `Mission / Owner-Agent / Mission Team / Team Manifest` 未被翻译，首现括注一致（第 9 节）。
- [ ] `dsh-agent-mission-team-0.4.0.tgz` 与两条 npx 命令原样保留（`check_package.py`）。
- [ ] 无竞品名、无倍数、无 star/下载量、无「生产级」。
- [ ] 「不适用」在第 4.2 节第 4 位，不在文末 FAQ。
- [ ] Codex 被写成 Skill 形态的落地方式，不占「第四种形态」。
- [ ] npm 未发布、Pages 未启用两处状态如实；两点均已实测。
- [ ] `docs/playbook.html` 链接带「HTML 源文件」说明，或已补 Markdown 版。

待补证据（补齐前只能按第 8 节的替代表述写）：

1. 「返工更少 / 评审更快」需要对照基准（`agent-team-os-assessment.md` §5 的设计），当前无数据。
2. 「5 分钟」需要一次含 `npx` 冷启动的实测计时；未测前按第 7 节加免责一行。
3. DSH 兼容性目前只有下界 `^0.2.3-alpha.2`，没有实测版本矩阵；不要写「兼容所有 0.2.x」。
