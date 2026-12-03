# IMPLEMENTATION-PACKET-001 — ATO-2026-004 文档产品化

```text
[ROLE=REVIEWER][AGENT=REV-01][TYPE=IMPLEMENTATION-PACKET]
Mission: ATO-2026-004
Decision reviewed: DECISION-001 / D10（Pages 分支部署 main:/docs，Human Owner 已批准）
Owner rulings: 2026-12-02（8 条）；第 5 条由提交 19c8c9b 的证据裁定覆盖
Autonomy: A0（只改文档）
Base: main@7cbcab1；包版本 0.4.0；CI = check_package.py + npm pack --dry-run
Inputs: DOCS-BRIEF.md（口径）、FACTS-AUDIT-001.md（证据与约束）
```

## 1. 目标

1. README 从安装说明书改为产品落地页：首屏 3 秒说清「是什么 / 为什么不一样 / 怎么试」，第二屏给选型、上手、不适用与安全边界。
2. 新增 `docs/` 站点（index.html + 自包含 SVG + quickstart/faq/releasing + .nojekyll）；Pages 采用分支部署 `main:/docs`，由 ORCH-01 在 push 后启用；本 Packet 不假设已在线。
3. 内部分析（agent-team-os-assessment.md、agent-team-os-plan.html）用 `git mv` 归位 `research/`：不进 npm 包、不被 Pages 托管、不被对外文档链接。
4. playbook 删除 Q05 附录、去掉「任意 / 平台无关」过度表述，统一为「协议层与宿主无关，仓库提供 DSH / CodeBuddy / Codex 三种适配」。
5. 每条对外事实主张可指回证据；指不回的一律改写或删除（见 §5）。

## 2. 非目标（引用 mission non_goals）

- 不改 SKILL.md 协议语义、validator、init 脚本与 bin 入口；不新增运行时、CLI 或调度器（mission.json:46-52）。
- 不做定价、商业化或竞品品牌叙事；不伪造截图、用例数据或未验证的速度倍数；不创建远程 Issue；不改版本号 0.4.0。
- 本 Packet 增补：不改 `package.json` / `.github/` / `scripts/` / `skills/` / `agents/` / `bin/` / `cordis.patch.yml` / `paths.cjs` / `.codebuddy-plugin/` / `missions/`（禁区，见 TEAM_CHARTER.md:18）。
- 不声称 Pages 已上线、npm 已发布、CodeBuddy 本机已验证；不出现竞品名、star/下载量、「生产级/企业级」。
- 不引入外部字体、CDN、追踪脚本或前端框架；index.html 与 SVG 自包含。
- 不为 `README.en.md` 改 `package.json`（禁区）。**事实约束**：npm 会强制收录根目录 `README.en.md`（实测，见 §8），「不进 npm 包」在当前文件名下不可实现；本 Packet 按 Owner 裁决保留文件名，把实际打包行为记入 §8，是否改名待 Owner 裁决（§10）。

## 3. 文件级改动清单

### 3.1 总表（现状 → 目标 → 必须保留 → 验收）

| # | 文件 | 现状 | 目标（章节级） | 必须保留 | 验收 |
|---|---|---|---|---|---|
| 1 | README.md | 245 行安装说明书；首屏先讲三形态与目录树；发版/nightly 在正文；CodeBuddy「已验证」、Codex 路径写成事实 | 见 §3.2 章节序列与 §4 首屏文案 | `dsh-agent-mission-team-0.4.0.tgz`（B1）；`npx -y github:OOOm/agent-mission-team install`、`npx -y github:OOOm/agent-mission-team update`（B2）；`agent-mission-team-skills` 行名 | check_version_docs、check_cli；人工首屏 |
| 2 | README.en.md | 不存在 | 英文镜像：同 §3.2 结构、同事实、同 docs 链接；顶部注明「规范性文档为 zh-CN，本页为英文摘要」 | B1/B2 字符串原样（CI 不查，人工核对） | 逐条对照中文版，无新增事实；打包行为见 §8（会随 npm 包分发，不作失败项） |
| 3 | docs/quickstart.md | 不存在 | DSH 主路径 6 步（版本检查 → 安装 → status → dump-config → 触发 → 验收工件）+ 清理；CodeBuddy/Codex 各 2 行备选；链 faq/releasing | 安装、status、dump-config 命令原样 | 人工按步骤走查；命令与 `--help` 一致 |
| 4 | docs/faq.md | 不存在 | 10 问：前置版本 / npm 未发布 / 是否自动写远程 / 能否跳过批准 / 无 subagent / GitLab 映射 / 与编排框架区别 / 能否替代评审 / 如何本地校验 / 版本兼容 | 不出现竞品名、倍数、「已验证」 | 禁区词 grep；链接有效 |
| 5 | docs/releasing.md | 不存在（内容散在 README:78-86、111-122、160-189） | 版本源与三处同步 / 发布前校验 / tag 与 Release 干净构建 / 固定版本安装 / nightly（UTC 日期说明）/ npx 可观察行为 | 0.4.0、tarball 名、`gh release create` 示例 | 人工对照 check_package 与 nightly.yml 行号 |
| 6 | docs/index.html | 不存在 | 见 §3.3 页面结构；单文件自包含 | 无（新文件） | grep 外链；浏览器检查 |
| 7 | docs/assets/architecture.svg | 不存在 | 见 §6 视觉规格 | 无 | XML 合法、无外链、深色底可读 |
| 8 | docs/.nojekyll | 不存在 | 空文件；随 `docs/` 提交与发布，使 Pages 不改写文件（md 以原文返回） | 无 | `ls -a docs` 可见；实测 `npm pack` 会把 `docs/.nojekyll` 打进包 |
| 9 | docs/playbook.html | 580 行；含 Q05 附录、页脚「任意」、侧栏/徽章「平台无关」、2 个死链 | 见 §3.4 精确编辑点；01-14 节与样式不动 | `<!doctype html>`、非空 `<title>`、全部 `#id` 锚点、路径 `docs/playbook.html` | check_playbook；grep 搜索 Q05、任意 Git、平台无关 均无命中 |
| 10 | locale/en.json | description 未提三条工作线 | 只改 `meta.description`：Discovery / Review / Delivery lanes | `meta.title`、`meta.description` 非空 | check_dsh_bundle；JSON 合法 |
| 11 | locale/zh.json | 写「两条工作线」 | 只改 `meta.description`：Discovery、Review、Delivery 三条工作线 | 同上 | 同上 |
| 12 | CONTRIBUTING.md | 10 条贡献检查；无文档纪律 | 追加「文档纪律」小节（证据、B1/B2、docs 全量入包、research 不对外、发版见 releasing.md） | 现有 1-10 条，尤其第 3、9、10 条 | 人工；不改变 check_package 结果 |
| 13 | SECURITY.md | 两段英文安全说明 | 追加一段英文：站点为静态 HTML、无服务端/凭据/遥测；research 不发布 | 现有两段语义 | `git diff` 仅新增 |
| 14 | CHANGELOG.md | 不存在 | Keep-a-Changelog 风格：Unreleased（assignments、nightly、文档产品化）+ 0.4.0（npx 入口）+ 0.3.0 未打 tag 注记 | 版本 0.4.0、日期 2026-12-02 | 人工对照 `git log` 与 tag |
| 15 | research/ | 不存在；两份内部文档在 docs/ | `git mv` 两份文件 + 新增 `research/README.md`（内部分析声明） | 原文件名不变 | `git status` 显示重命名；`ls docs/agent-team-os-*` 无输出 |

### 3.2 README 目标章节序列

1. 首屏：标题 + 定位 + 一句解释；事实条；三条价值；安装与自检；三个入口（文案见 §4）。
2. 30 秒看懂差异（brief §6 三句；末句用「可回放的决策与证据链」，不写「更少返工」）。
3. 三种形态怎么选（表格；写明 Codex 是 Skill 的一种落地方式，不是第四种形态）。
4. 5 分钟上手（3 步摘要 + 链 `docs/quickstart.md`，不重复全文）。
5. 它不做什么 / 什么情况下别用（3 条，放折叠前）。
6. 前置与降级（DSH `^0.2.3-alpha.2`；无 subagent 时按顺序扮演角色，`SKILL.md:24`）。
7. 工作方式（8 阶段一行图 + 链 playbook）。
8. 安全边界（保留现有 4 条）。
9. 安装的其他方式（折叠）：9.1 升级（B2-update）；9.2 固定到 Release（B1 tarball）；9.3 Nightly（1 行 + 链 releasing）；9.4 本地目录 / npm pack / CodeBuddy / Codex。
10. 目录（折叠；含 `research/` 一行，注明「内部分析，不对外、不入包、不被 Pages 托管」，不给链接）。
11. 常见问题（链 `docs/faq.md`）→ 12. 发版与维护（链 `docs/releasing.md`）→ 13. 贡献与许可（CONTRIBUTING、SECURITY、LICENSE、CHANGELOG、`README.en.md`）。

### 3.3 docs/index.html 页面结构（自包含）

header（标题 + 同一句定位 + `v0.4.0 · MIT · 零运行时 · 三种适配`）→ 三条价值卡片 → 安装代码块（与 README 相同的两条命令）→ 链接行（playbook.html 相对；quickstart 与 faq 用 GitHub blob；仓库首页）→ 架构图（`assets/architecture.svg`，带 alt）→ 三种形态表 → 不适用 3 条 → footer（版本、MIT、文档源文件在 GitHub）。无 JS、无外部资源；CSS 内联。

### 3.4 docs/playbook.html 精确编辑点

| 行 | 现状 | 改为 |
|---|---|---|
| 69 | `<a href="#appendix">附录 Q05 案例</a>` | 删除整行 |
| 71 | `平台无关规范<br>适用于 GitLab、GitHub 以及提供 Issue、MR/PR、CI 和权限模型的 Git 托管平台。` | `协议层与宿主无关<br>仓库提供 DeepSeek Harness / CodeBuddy / Codex 三种适配；Git 平台映射见第 08 节。` |
| 79 | `<span class="chip">平台无关</span>` | `<span class="chip">宿主无关</span>` |
| 546-558 | `<section id="appendix">…Q05…（含 2 个死链）…</section>` | 删除整节 |
| 562 | `适用于 GitLab / GitHub / 任意 Git 协作平台` | `协议层与宿主无关 · 三种适配：DSH / CodeBuddy / Codex` |

删后自检：无 `href="#appendix"`、无 `id="appendix"`、无 `Q05`、无 `任意 Git`；`check_playbook` 只兜底 `#` 锚点，必须再跑一次 grep。

### 3.5 research/ 移动

```bash
git mv docs/agent-team-os-assessment.md research/agent-team-os-assessment.md
git mv docs/agent-team-os-plan.html research/agent-team-os-plan.html
```

新增 `research/README.md`：「# 内部分析（不对外）——本目录是内部研究与规划材料，不进 npm 包、不被 GitHub Pages 托管、不被 README 或 docs/ 对外链接；内容可能含未验证假设，请勿作为产品承诺引用。」两份文件内容不改（内部互引保持文件名）；README 目录树加 `research/` 一行；对外正文零链接。

## 4. README 首屏最终文案（可直接落地）

````markdown
# Agent Mission Team

**先批准团队，再让 AI 写代码的 Git 协作协议**

一个需求一个 Mission（一次需求的完整工作单元）：先定实现边界与验收命令，再让 Agent 写代码，决策和证据留在 Git。

`v0.4.0` · MIT · 零运行时 · DSH / CodeBuddy / Codex

- **批准后才动手**：未确认团队清单（Team Manifest）与语言，不 spawn、不改文件；`validate_mission.py` 会拒绝未批准的 manifest。
- **评审在前**：先有 Implementation Packet（实现包）和验收命令，Delivery 只在批准的文件边界内实现。
- **零运行时**：没有服务、数据库或调度器；只有 Skill、模板和两个本地脚本，决策与证据留在 Git。

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills
```

看到 `agent-mission-team-skills` 行即为装好；需 DSH `^0.2.3-alpha.2`。

[5 分钟上手](docs/quickstart.md) · [三种形态怎么选](#三种形态怎么选) · [规范全文](docs/playbook.html)（HTML 源文件）
````

B1/B2 落地位置（一字不改、不换行、不插空格）：
- **B2-install**：首屏代码块第 1 行。
- **B2-update**：§9.1 升级行 `npx -y github:OOOm/agent-mission-team update --profile ato-demo`。
- **B1-tarball**：§9.2 固定版本行 `dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.4.0.tgz`。

首屏纪律：约 400 字符（含 2 行代码），1440×900 不滚动；只 1 条安装命令 + 1 行校验 + 3 个链接；`Mission`、`Implementation Packet`、`spawn` 首现已括注；不出现 nightly、`--force`、tarball、本地目录、npm、在线预览。英文入口 `[English](README.en.md)` 放文末。

## 5. 主张-证据映射

| # | 新文案主张 | 位置 | 证据 | 处理 |
|---|---|---|---|---|
| 1 | 未确认团队与语言不 spawn 不改文件；校验器拒绝未批准 manifest | 首屏价值①、quickstart | SKILL.md:14-24、37-43；mission-reference.md:79-93；validate_mission.py approval 校验 | 有据（协议+校验器；不写「物理阻止」） |
| 2 | 一个需求一个 Mission；8 阶段 | 定位、工作方式 | SKILL.md:10-12；operating-model.md:42-51 | 有据 |
| 3 | Review 先出 Implementation Packet 与验收命令 | 价值② | operating-model.md:42-61；SKILL.md:59-69；assets/templates/ | 有据（机制；不写「少返工」结果） |
| 4 | 零运行时：无服务/DB/调度器；只有 Skill、模板、两个本地脚本 | 价值③、faq | init_mission.py 与 validate_mission.py 只写/校验本地文件；package.json 无 dependencies | 有据 |
| 5 | 三种形态共用一份 skills/ | 形态表 | package.json:25-43；paths.cjs；.codebuddy-plugin/ | 有据 |
| 6 | 需 DSH `^0.2.3-alpha.2` | 首屏、quickstart 第 0 步 | package.json:11-13；本机 `dsh --version` = 0.2.3-alpha.2 | 有据 |
| 7 | 装好后 dump-config 出现 `agent-mission-team-skills` 行 | 首屏、quickstart | cordis.patch.yml:9；bin:185；check_cli:512-537 | 有据（行名与提示；未在真实 profile 实跑，文案只说「出现该行即为装好」） |
| 8 | v0.4.0 / MIT | 事实条、footer | package.json:3；LICENSE；tag v0.4.0（cc0738c） | 有据 |
| 9 | 已在 CodeBuddy Code 2.188.1 上验证 plugin validate、marketplace add、project scope install | 形态表、faq | commit 19c8c9b 提交说明原文；platform-adapters.md:45 同述 | 有据（提交说明级）；**不写「本机已验证/可复现」** |
| 10 | Codex 用户级目录 `~/.codex/skills` | 备选段 | 无仓库证据；platform-adapters.md:21 泛指 | 未验证 → 写「示例，以客户端文档为准」 |
| 11 | npm 未发布，只从 GitHub 源安装 | 安装段、faq | DOCS-BRIEF §0（registry 404）；package.json name | 有据（简报实测）→ `@latest` 注「发布后可用」 |
| 12 | Pages 未启用 | 链接文案、index footer | DOCS-BRIEF §0（has_pages:false）；仓库无 Pages workflow | 有据 → 不写「在线/已上线」；playbook 标「HTML 源文件」 |
| 13 | GitLab 映射 | playbook 08 | playbook.html:286-301（映射表，无实测） | 有据（映射）→ 不写「已支持/已测试」 |
| 14 | 5 分钟上手 | quickstart 标题 | 无计时数据（brief §11-2） | 未验证 → 标题可用，正文加「首次 npx 含下载，时间未实测」 |
| 15 | 更少返工 / 更快 | 30 秒段 | 无对照数据（brief §3 注②） | 需补证据 → 改「把返工挡在实现之前 / 可回放的决策与证据链」 |
| 16 | DSH / CodeBuddy / Codex 三种适配 | 全篇 | README、platform-adapters.md:19-52、.codebuddy-plugin/ | 有据（机制） |

未验证项统一处理：Codex 路径标「示例」；npm 只写 GitHub 源；Pages 不预写（启用后由 ORCH-01 追加一行，本 Packet 不留 TODO）；远程 Release/nightly 只写命令与机制，不写「已发布/已下载」；pnpm 解析只在 releasing.md 写 CLI 可观察行为并标「以 pnpm 文档为准」；「5 分钟」保留标题 + 免责；GitLab 只写映射；star/下载量不出现。

**CodeBuddy 裁定修正（覆盖 FACTS-AUDIT-001 A23）**：Owner 于 2026-12-02 裁定，`git log -1 19c8c9b` 提交说明明确记录「已用 CodeBuddy Code 2.188.1 验证 plugin validate、marketplace add、project scope install」；README 可保留「已在 CodeBuddy Code 2.188.1 上验证」。证据是该提交说明，本机当前未安装 codebuddy（`command -v codebuddy` 为空），不可现场复现；禁止写「本机已验证/可复现」。

## 6. 视觉规格

- 调色板取自 playbook.html:7：`#172231` 主文字、`#c44a31` 批准/强调、`#fffdf8` 纸面、`#e7e3d9` 页面底色；辅助 `#657384`、`#d9d1c4`、`#4c5968`。
- `docs/assets/architecture.svg`：`viewBox="0 0 1200 640"`、`width="1200" height="640"`、`role="img"`、含 `<title>`/`<desc>`；圆角 8-12、描边 2px、无渐变/滤镜/位图/外部字体；`font-family="-apple-system, 'PingFang SC', 'Segoe UI', 'Microsoft YaHei', sans-serif"`；体积 <20KB、手写 XML。
- 布局：Human Owner → 批准闸门（`#c44a31` 虚线框 + 「Owner 批准」标签）→ Owner-Agent → 三条工作线（Discovery / Review / Delivery）→ Parent Developer → Sub-Agent（虚线框，标「仅一层」）→ 右侧 Git 总线（Mission / Decision / Evidence）→ 回流箭头。图注：「实线=授权与编排，虚线=证据与状态回报」。
- 浅深色可读：SVG 纸面不透明；正文 `#172231`（对比 ≥12:1）、小字 `#4c5968`（≥7:1）；不依赖透明背景或 `prefers-color-scheme`（`<img>` 上下文不保证生效）。
- `docs/index.html`：单文件、内联 CSS、正文宽 ≤960px；`prefers-color-scheme: dark` 只改页面底色，SVG 仍用不透明纸面；表格窄屏横向滚动；打印单列；无 hover-only 信息。

## 7. 链接策略与死链清单

| 场景 | 规则 |
|---|---|
| GitHub README / docs/*.md | 仓库相对路径：`docs/quickstart.md`、`docs/faq.md`、`docs/releasing.md`、`docs/playbook.html`、`CONTRIBUTING.md`、`SECURITY.md`、`LICENSE`、`CHANGELOG.md`、`README.en.md` |
| README 内跳转 | 仅 `#三种形态怎么选`（GitHub 渲染后人工点验；失败则把标题改为 `## 三种形态` 并同步链接） |
| playbook.html | 只用同页 `#id`；禁止外链 md、research 或内部文档；删除 Q05 后无 `#appendix` |
| Pages docs/index.html | 站内相对：`playbook.html`、`assets/architecture.svg`；md 一律链 GitHub blob（`.nojekyll` 下 Pages 返回原文不渲染）：`https://github.com/OOOm/agent-mission-team/blob/main/docs/quickstart.md` 等 |
| 不可链接 | `research/**`、`docs/agent-team-os-*`、任何内部 Mission 记录 |
| 外链 | 仅 `github.com/OOOm/agent-mission-team` 与 releases 页；不引第三方站点 |

死链检查清单（实现后逐条勾）：
- [ ] README 所有相对链接目标存在（quickstart / faq / releasing / playbook / CONTRIBUTING / SECURITY / LICENSE / CHANGELOG / README.en.md）
- [ ] README 锚点 `#三种形态怎么选` 渲染后可点
- [ ] playbook：每个 `href="#…"` 都有对应 `id`（check_playbook 兜底），且无 `Q05_CODE_*`、无 `#appendix`
- [ ] index.html：两个相对路径正确；GitHub blob 链接逐条打开
- [ ] docs/*.md 互链只用本目录文件名；无 `../` 越界
- [ ] `grep -rn 'agent-team-os' --include='*.md' --include='*.html' --exclude-dir=research --exclude-dir=missions .` 为空
- [ ] README.en.md 与中文版链接一一对应

## 8. 风险与停止条件

| 风险 | 影响 | 缓解 |
|---|---|---|
| B1/B2 字符串被删或换行 | check_version_docs / check_cli 红，无法合并 | §4 标注位置 + 验收 grep 断言 |
| 首屏超 420 字符或滚动 | 首屏验收不达标 | 只 1 命令 + 3 链接；目录树折叠 |
| 删 Q05 后留死锚点 | check_playbook 红 | 同 PR 删 TOC 行与 section；grep 复核 |
| Pages 未启用却写「在线」 | 事实错误、验收冲突 | 全篇不写；启用后由 ORCH-01 追加 |
| docs 全量入包（package.json:36） | tarball 增大（新增 md/html/svg/.nojekyll），无体积预算 | 无 CI 体积门；不引图片/字体；SVG 控制 <20KB |
| md 在 Pages 显示原文 | 体验差、误判 404 | index 与 README 的 md 一律走 GitHub blob |
| research 移动留旧引用 | 死链或内部链接外泄 | 全局 grep；README 目录树同步 |
| README.en 与中文漂移 | 口径不一致（CI 不查） | 英文版只翻译不新增事实；逐条对照 |
| locale 改坏 | check_dsh_bundle 红 | 只改 description；保持 JSON 与 title |
| CHANGELOG 写错版本/日期 | 事实错误 | 只写 0.4.0（tag cc0738c，2026-12-02）与 Unreleased；依据 git log |
| README.en.md 被 npm 强制收录 | 与 ruling 8 的「不进包」预期不符 | 实测：根目录 `README.en.md` 无论 `files` 白名单与 `.npmignore` 都入包（`README-en.md`、`EN.md`、`research/README.en.md` 才不入）；保留文件名并记录，或由 Owner 批准改名（§10） |
| SVG 深色底不可读 | 视觉缺陷 | 不透明纸面 + 高对比文字 |
| CJK 锚点不生效 | 首屏第三链接 404 | 渲染后点验；失败改 ASCII 标题并同步 |

停止条件（任一出现即停，回 Owner/Review）：① 必须改 `package.json`/`.github`/`scripts`/`skills`/`bin` 才能过校验；② 需要写未验证倍数、时间、社交证明或「在线/已发布/本机已验证」；③ check_package 失败且修复只能落在禁区文件；④ 需要新增第四种形态或运行时叙事；⑤ research 移动导致公开面出现内部链接；⑥ Pages 启用要求仓库设置或 workflow 变更（超出 A0）；⑦ 版本号需要变动。

## 9. 交付顺序与分工

1. DEV-01：`git mv` research 两份 + 新建 research/README.md（先做，后续文档不再引用旧路径）。
2. DEV-01：playbook 五处编辑（§3.4）→ 跑 `check_playbook` 相关校验。
3. DEV-01：docs/quickstart.md、faq.md、releasing.md、index.html、.nojekyll；DEV-01-A：architecture.svg + README.en.md（按 TEAM_CHARTER.md:43-47 的文件所有权）。
4. DEV-01：README 重构（§3.2 + §4）、locale 两处、CONTRIBUTING/SECURITY/CHANGELOG。
5. 合并前：`python3 scripts/check_package.py` + `npm pack --dry-run` + §7 死链清单；证据写回 EVIDENCE-001.md。

## 10. 待 Owner 裁决（不阻塞实现，阻塞结项）

1. `mission.json` acceptance 仍要求「docs/index.html 与 docs/playbook.html 在 GitHub Pages 在线可访问」，与「Pages 未启用、push 后由 ORCH-01 启用」冲突；需 Owner 重写该条（例如「push 后由 Owner 启用 Pages 并验证」）。
2. `README.en.md` 的打包行为：npm 强制收录该文件名（§8）。选择 A（默认）：保留文件名，接受它随包分发；选择 B：改名为 `README-en.md` 并同步 README 链接（需 Owner 批准新增路径）。
