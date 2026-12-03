# FACTS-AUDIT-001 — ATO-2026-004 第一轮事实与约束审计

- Mission：ATO-2026-004（文档产品化，A0，只改文档）
- 审计角色：Review lane / REV-01
- 审计时点：`main@7cbcab1`，工作区干净（`git status --short` 无输出）
- 范围：只读仓库与本地命令；未改任何仓库文件，未做 git/远程操作
- 判定口径：**有据**＝能指回文件行或命令输出；**需改写**＝方向成立但表述超出证据；**删除**＝无证据且对外有风险；**未验证**＝本机/本仓库无法确认，不猜测

现场命令结果：

```text
node bin/dsh-agent-mission-team.mjs --help        → exit 0，含 install/update/uninstall/status
python3 scripts/check_package.py                  → OK（全项通过）
npm pack --dry-run                                → dsh-agent-mission-team-0.4.0.tgz，39 files，204.0 kB unpacked
dsh --version                                     → 0.2.3-alpha.2
git tag -l                                        → v0.4.0
command -v codebuddy                              → 空（本机未安装）
ls docs/                                          → playbook.html、agent-team-os-plan.html、agent-team-os-assessment.md
ls research/                                      → 不存在
```

## A. 主张-证据表

下表覆盖 README 与 playbook 的对外可感知主张（42 条）。

| # | 原文位置 | 主张 | 证据（文件:行 / 命令输出） | 判定 |
|---|---|---|---|---|
| A1 | README.md:3 | 一套**平台无关**的 Git-Native 团队协作包 | CONTRIBUTING.md:7 要求 provider-neutral；skills/agent-mission-team/references/platform-adapters.md:19-52 只覆盖 Codex/DSH/CodeBuddy | 需改写（加“协议层平台无关”限定） |
| A2 | README.md:3 | 一个需求一个 Mission，Owner-Agent 编排，Review 塑形、Delivery 实现，可拉一层 Sub-Agent | SKILL.md:10-12、33、41；operating-model.md:14-28 | 有据 |
| A3 | README.md:5 | `docs/playbook.html` 是完整可视化规范 | 文件存在；scripts/check_package.py:140 强制要求该文件 | 有据 |
| A4 | README.md:9-15 | 同一目录提供三种形态（通用 Skill / DSH Bundle / CodeBuddy Plugin） | package.json:53-57、cordis.patch.yml:8-17、.codebuddy-plugin/plugin.json、marketplace.json | 有据 |
| A5 | README.md:15 | 三形态共享同一份 `skills/` 与同一个版本号 | paths.cjs:6；check_package.py:343-344、368-369 校验三处版本一致 | 有据 |
| A6 | README.md:23 | Codex 项目级 Skill 放 `<project>/.agents/skills` | platform-adapters.md:21 同述 | 有据（文档内一致；宿主未实测） |
| A7 | README.md:30 | Codex 用户级目录是 `~/.codex/skills` | 仓库内仅 platform-adapters.md:21 泛指 “client's user-level skill directory”，无该具体路径 | 未验证 |
| A8 | README.md:42 | `engines.dsh` 当前为 `^0.2.3-alpha.2` | package.json:11-13；`dsh --version` → 0.2.3-alpha.2 | 有据 |
| A9 | README.md:42 | 独立 `providerName` 只扫本包 `skills/`，不改项目级/用户级 Skill 根 | cordis.patch.yml:12-17（`providerName: agent-mission-team`、`includeDefaultRoots: false`、仅一个 `customSkillDirs`） | 有据 |
| A10 | README.md:48 | `dsh --profile … --dump-config` 可确认 `agent-mission-team-skills` 行 | cordis.patch.yml:9 的 id；bin/dsh-agent-mission-team.mjs:185 提示同一行名 | 有据（未在隔离 profile 实跑，组合结果未验证） |
| A11 | README.md:54 | Plugin Manager 从 `locale/*.json`、`icon.svg` 读标题/描述/图标 | package.json:47-52 exports；check_package.py:230-266 | 有据（机制；实际渲染未验证） |
| A12 | README.md:62 | 包名 `dsh-agent-mission-team-0.4.0.tgz` | `npm pack --dry-run` 输出同名；check_package.py:177-179 强制 README 含该名 | 有据 |
| A13 | README.md:67 | npx 入口无依赖，把安装/更新/卸载委托本机 `dsh plugin` | package.json 无 dependencies；bin/dsh-agent-mission-team.mjs:171-181 | 有据 |
| A14 | README.md:72-75 | `npx -y github:OOOm/agent-mission-team install/update/status/uninstall` | check_package.py:499-501、507-510 校验；`--help` 实测含四命令 | 有据（命令存在；GitHub 端拉取未验证） |
| A15 | README.md:79 | 省略 `--profile` 时按 DSH_PROFILE→唯一已安装→desktop→web | bin/dsh-agent-mission-team.mjs:154-165 | 有据 |
| A16 | README.md:80 | pnpm 只在 `update` 时把 `github:` 依赖重解析到默认分支最新 commit | bin/dsh-agent-mission-team.mjs:13-15 注释；check_package.py:563-599 用假 dsh 验证转发参数，未验证 pnpm 行为本身 | 未验证 |
| A17 | README.md:82 | `link:` 本地安装不会被 npx 覆盖，需 `--force` | bin/dsh-agent-mission-team.mjs:209-211；check_package.py:531-533 断言会拒绝 | 有据 |
| A18 | README.md:88 | 更新/安装后重启 Harness，并用 `--dump-config` 确认 | bin/dsh-agent-mission-team.mjs:183-186 | 有据 |
| A19 | README.md:113 | nightly 每天 01:30（Asia/Shanghai）从 main 构建，可手动触发 | .github/workflows/nightly.yml:4-7（cron `30 17 * * *` = 17:30 UTC） | 有据 |
| A20 | README.md:120 | 版本形如 `0.4.1-nightly.20261202.912bce7` | nightly.yml:40-47：patch+1，日期取 `date -u +%Y%m%d`（UTC），sha 取短 hash；示例日期与同段“01:30 Asia/Shanghai”表述混用，UTC 12-02 对应 01:30 CST 12-03 | 需改写（注明日期为 UTC） |
| A21 | README.md:120 | 发布为覆盖式 prerelease tag `nightly`，附 tarball 与 `SHA256SUMS.txt` | nightly.yml:69、93-99 | 有据 |
| A22 | README.md:122 | `releases/latest` 不返回 prerelease | GitHub 平台行为，仓库无断言；本机未联网验证 | 未验证 |
| A23 | README.md:126 | **已验证** CodeBuddy Code 2.188.1 的 `plugin validate`、本地 marketplace add、project scope install | 仓库与 missions/ 内均无该版本证据；`command -v codebuddy` 为空 | 未验证（保留“已验证”须补证据） |
| A24 | README.md:146-148 | `install_codebuddy.py --scope project` / `--scope user` / `--force` 可用 | scripts/install_codebuddy.py:56-60 等；check_package.py:396-425 实测幂等/拒绝覆盖/`--dry-run` | 有据 |
| A25 | README.md:153 | Skill 可通过 `/agent-mission-team` 手动触发 | 仓库无证据（CodeBuddy 未安装） | 未验证 |
| A26 | README.md:155 | 安装器幂等更新 `CODEBUDDY.md` 标记段，不覆盖其他内容 | scripts/install_codebuddy.py:38-51；check_package.py:413-418 | 有据 |
| A27 | README.md:158 | 插件 Agent 只用 CodeBuddy 支持字段，不用 hooks/mcpServers/permissionMode | platform-adapters.md:44；check_package.py:382-392 | 有据 |
| A28 | README.md:162 | 三处版本号由 `check_package.py` 校验 | check_package.py:343-344、368-369 | 有据 |
| A29 | README.md:164 | 发版第 1 步要同步版本并更新 README 里的 tarball 名 | check_package.py:171-179 | 有据 |
| A30 | README.md:189 | Release 资产与 `main` 相互独立 | 流程描述；本地仅 `v0.4.0` tag，远程 Release 未验证 | 未验证 |
| A31 | README.md:210-238 | 目录树列出仓库结构 | 实际 `docs/` 有 3 个文件，目录树只列 `docs/playbook.html`（缺 assessment.md、plan.html）；其余条目与 `find` 结果一致 | 需改写 |
| A32 | README.md:242-245 | 本包不会自动创建远程 Issue/MR/PR 或 Agent，脚本只在本地生成草案 | SECURITY.md:5；SKILL.md:85；init_mission.py 无网络调用 | 有据 |
| A33 | playbook.html:71、91 | 平台无关规范，适用于 GitLab、GitHub 及具备 Issue/MR/CI/权限模型的托管平台 | 仓库只有 playbook.html:286-301 的映射表，无 GitLab 实测；README 只覆盖三家宿主 | 需改写（“可映射”≠“已适用”） |
| A34 | playbook.html:250 | 硬门禁：无 Decision+Verify Plan 不实现；无合并后主分支回归不关闭 | SKILL.md:37-38；operating-model.md:46-50 | 有据 |
| A35 | playbook.html:302 | 平台缺 Epic/Sub-issue/Merge Queue 时可用 Parent Issue/Link/Milestone 替代，协议不变 | 文档建议，无实现代码 | 有据（作为建议） |
| A36 | playbook.html:320-322 | WIP 建议 Ready≤3、Delivery≤2、Review≤2 | operating-model.md:72 同值 | 有据 |
| A37 | playbook.html:428 | 成功标准：审批次数下降、等待/返工下降、首次通过率上升、合并后事故下降 | 无任何基线或实测数据 | 需改写（改为“用这些指标观测”，不作结果承诺） |
| A38 | playbook.html:443 | 更深层级“必须写入 Team Manifest 并获得 Owner-Agent 批准” | SKILL.md:41 写的是 “unless the **user** explicitly expands the manifest”（主体是用户） | 需改写（批准主体不一致） |
| A39 | playbook.html:548 | Q05 近场 KVM 项目用于验证本规范，“已实际验证的模式”列表 | 仓库内无 Q05 任何文件或记录 | 未验证（对外应删除或改述） |
| A40 | playbook.html:557 | 链接 `Q05_CODE_REVIEW_2026-12-01.html`、`Q05_CODE_EVOLUTION_PLAYBOOK.html` | `ls docs/` 无此二文件；check_playbook 只校验 `#锚点`，不校验相对链接 | 删除/修复（现为死链） |
| A41 | playbook.html:562 | 页脚“适用于 GitLab / GitHub / **任意 Git 协作平台**” | 同 A33，无跨平台实测 | 需改写 |
| A42 | playbook.html:303 | Skill 与 DSH Plugin/Bundle、CodeBuddy Plugin 的关系说明 | package.json:53-57、cordis.patch.yml、.codebuddy-plugin/*、locale/*.json | 有据 |

## B. CI 硬约束清单（改 README/docs 时绝对不能破坏）

| # | 不可破坏项 | 校验函数（scripts/check_package.py） |
|---|---|---|
| B1 | README.md 必须含当前 tarball 名 `dsh-agent-mission-team-0.4.0.tgz`（现于 README.md:62、102、183） | `check_version_docs`（:171-179） |
| B2 | README.md 必须含字面子串 `npx -y github:OOOm/agent-mission-team install` 与 `npx -y github:OOOm/agent-mission-team update`（现于 README.md:72-73；子串须连续出现，`update` 前的单空格不能改成多空格，`update` 后的双空格保留即可） | `check_cli`（:507-510） |
| B3 | `README.md` 必须在打包清单内（package.json `files` 含 "README.md"） | `check_packed_files`（:454） |
| B4 | `docs/playbook.html` 必须存在、含 `<!doctype html>`、有非空 `<title>`、所有 `href="#x"` 都有对应 `id="x"` | `check_files`（:140）、`check_playbook`（:208-220） |
| B5 | package.json 的 `files` 必须保留 `locale/*.json`、`icon.svg`；`exports` 必须保留 `./locale/*.json`、`./icon`（package.json 属禁区，README 不得诱导改动） | `check_dsh_bundle`（:233-241） |
| B6 | packed 必须包含：package.json、cordis.patch.yml、paths.cjs、icon.svg、locale/en.json、locale/zh.json、.codebuddy-plugin/plugin.json、marketplace.json、agents/mission-owner.md、agents/mission-subagent.md、scripts/install_codebuddy.py、README.md、docs/playbook.html、skills/…/SKILL.md、skills/…/mission.schema.json、bin/dsh-agent-mission-team.mjs | `check_packed_files`（:442-463） |
| B7 | packed 不得含 `__pycache__`、`*.tgz`、`missions/`、`.dsh-home/` | `check_packed_files`（:465-471） |
| B8 | `npm pack --dry-run --json` 必须成功且返回 JSON（README 不参与，但打包失败会连带红） | `check_packed_files`（:432-440） |
| B9 | `docs/` 无白名单：package.json:36 使 docs/ 全量入包；新增任何 docs 文件都会进 tarball，CI 只要求 playbook.html 在包内，**不拦截新增** | `check_packed_files` 仅做 required/forbidden 断言 |
| B10 | locale 的 `meta.title`、`meta.description` 必须非空字符串 | `check_dsh_bundle`（:243-252） |
| B11 | 若动 icon.svg：≤256KiB、36×36 viewBox、无 script/style/image/foreignObject/onload、XML 合法 | `check_dsh_bundle`（:254-266） |
| B12 | CI 不校验 `README.en.md`（不存在）；英文版即使新增也不在 `files`，且不会触发任何断言 → 版本/命令漂移无 CI 兜底 | 无（`check_version_docs` 只读 README.md） |

## C. 事实错误 / 过期项

1. **目录树过期**（README.md:210-238）：`docs/` 实际有 `agent-team-os-assessment.md`、`agent-team-os-plan.html`、`playbook.html` 三个文件，树里只列 playbook.html。`find docs -type f` 可复现。
2. **nightly 版本日期口径**（README.md:120 vs nightly.yml:47）：构建计划是 01:30 Asia/Shanghai，但版本里的日期取 `date -u`（UTC）。示例 `20261202` 对应 UTC 12-02，即 CST 12-03 01:30（或手动触发），与同段“每天 01:30（Asia/Shanghai）”并读会误判一天。
3. **“已验证 CodeBuddy 2.188.1”无证据**（README.md:126）：仓库、missions/、本机均无法指认该版本；若确曾手工验证，需补可定位记录；否则不能写“已验证”。
4. **Codex 用户级路径未验证**（README.md:30）：仓库只泛指 “user-level skill directory”。
5. **斜杠命令未验证**（README.md:153）：`/agent-mission-team`。
6. **playbook 死链**（playbook.html:557）：两个 Q05 相对链接指向不存在的文件，GitHub 与 Pages 都会 404。
7. **Q05 案例无据**（playbook.html:548）：外部项目名 + “已实际验证”，仓库内零证据。
8. **远程产物未验证**（README.md:93、101、108）：本地只有 `v0.4.0` tag；远程 Release、`nightly` tag、`gh release download` 均未在本次审计中验证。
9. **`docs/index.html` 不存在**：acceptance 要求其在线可访问，当前 `ls docs/` 无此文件；`.github/workflows/` 只有 validate.yml、nightly.yml，没有 Pages 部署工作流。
10. **示例目录名**（README.md:47）：示例用 `./agent-mission-team`，本工作区实际目录名是 `agentteam`；照抄会失败，属示例可移植性提示，非仓库错误。
11. 版本号本身一致：package.json:3、.codebuddy-plugin/plugin.json、marketplace.json、README 多处均 0.4.0，`git tag -l` 有 v0.4.0。

## D. 一致性缺口

1. **中英**：Mission allowed paths 列了 `README.en.md`，但文件不存在；package.json `files` 只含 `README.md`，即便新增英文版也不会入包（package.json 为禁区，A0 改不了）。
2. **“工作线”数量**：locale/zh.json:4 写“编排 Review 与 Delivery **两条**工作线”；README.md:3 也只提 Review/Delivery 两条、未提 Discovery；但 playbook.html:124 与 SKILL.md:30-32 是 Discover/Review/Delivery **三条**。对外描述需统一（建议统一为三条，locale 在 allowed paths 内可一并改）。
3. **lane/工作线混用**：playbook 中 “Review lane”“Delivery lane” 与“Review 工作线”交替出现；README 只用“工作线”。术语表需固定一套。
4. **链接风格**：README 用仓库相对路径 `docs/playbook.html`（GitHub 可渲染），Pages 站点内需 `/playbook.html`；playbook 用 hash 锚点 + 2 个失效相对链接。上 Pages 前必须统一为站点根相对或全 hash。
5. **语言分布**：README/playbook/locale/zh 中文，CONTRIBUTING/SECURITY/locale/en 英文；对外首屏语言策略需在 README 明确（zh-CN 为主，链到英文说明）。
6. **定位口径**：locale/en.json 描述只说 “Git-native Mission Team workflow”，未提“三种分发形态”，与 README 首屏定位不一致（非错误，但首屏改写应让 locale 与 README 同一句定位）。
7. 已一致、无需改的项：WIP 3/2/2（operating-model.md:72 ↔ playbook:320-322）；A0–A3 定义（SKILL.md:88-95 ↔ playbook:330-338）；日期格式 ISO-8601（playbook 页脚 2026-12-02）。

## E. 不可承诺项

1. playbook.html:428 的“成功标准”（审批↓/等待↓/返工↓/通过率↑/事故↓）——无基线数据，只能作为观测指标，不能写成承诺。
2. playbook.html:548 的“已实际验证”——仓库无证据，不能对外。
3. playbook.html:562 / README.md:3 的“任意 Git 平台”“平台无关”——未验证任何第三方托管平台，须限定为“协议层可映射”。
4. README.md:126 的“已验证 CodeBuddy Code 2.188.1”——无仓库证据时不得用“已验证”。
5. README.md:30、153 的 Codex 用户级目录与 CodeBuddy 斜杠触发——平台行为承诺，未验证。
6. 现状无速度/倍率数字：README 与 playbook 内 `grep` 无 45 秒/4×/180 秒；但 `docs/agent-team-os-plan.html:76,222,270` 与 `docs/agent-team-os-assessment.md:44,92,108` 含“45 秒 / 4× / 180s→45s”。一旦 docs/ 上 Pages，这些数字即成事实上的对外承诺，与 MISSION non_goals 冲突。
7. Mission 目标里的“5 分钟可验证上手”当前无任何计时证据；README 改写时不得写成已达成，除非留下一次实测记录。

## F. 打包与 Pages 风险

1. **docs/ 全量入包**：package.json:36 的 `"docs/"` 让整个目录入 tarball。`npm pack --dry-run` 实测：playbook 39.7kB + plan 27.3kB + assessment 11.4kB = 78.4kB，占 unpacked 204.0kB 的约 38%。
2. **research/ 移出后的影响**：`research/` 不在 package.json `files` 白名单，故移入的 assessment 不会入包（.npmignore 未列 research/ 也不影响，`files` 优先）。`check_packed_files` 不要求 assessment，移动不会破坏 CI；但必须同步 README 目录树（见 C 第 1 条）与 docs 内的链接/引用。
3. **Pages 从 docs/ 托管会暴露什么**（当前 docs/ 三文件全部会被公开）：
   - `playbook.html`：Q05 外部项目案例、两个 404 链接、对外“任意平台”表述；
   - `agent-team-os-plan.html`：内部 Mission 编号（ATO-2026-001）、决策仍标“MODIFY（待批准）”（plan.html:53）、竞品品牌 “Agent Team OS”、商业化/定价讨论、“与 Agent Team OS 共用品牌”待决项、以及并行会话 0.4.0 改动说明——属过程与未定路线泄露；
   - `agent-team-os-assessment.md`：竞品定价（¥19–29 / $19–29）、内部风险清单、“本会话仅 deepseek-flash”等环境细节。
   这三份合起来与 MISSION non_goals（不做定价/商业化/竞品品牌叙事）直接冲突。
4. **index 缺失**：`docs/index.html` 不存在，Pages 根路径将无首页（404 或目录索引），acceptance 的“docs/index.html 在线可访问”当前不可能满足；需新建 index.html（docs/ 在 allowed paths）。
5. **启用 Pages 不是仓库内动作**：仓库无 Pages workflow，也无 CNAME；启用需仓库 Settings 或远程操作，A0 无法完成，需 Owner 执行并确认。README 在启用前不得写“已上线/在线可访问”。
6. **CI 不设防**：`check_package.py` 只校验 docs/playbook.html（:140、:208-220），不校验 docs/ 其他文件、不校验相对链接、不校验 README 中“已验证”类措辞 → 内部文档与死链可静默发布。
7. **package.json 是禁区**：若要让 `README.en.md` 入包、或给 docs/ 加打包白名单，本 Mission 无权改 package.json，必须另立 Mission；本条应写入 README 改写任务的约束说明。

## G. 结论

当前文档最大的事实风险是：README 把一串**未经仓库证据支撑的宿主/远程行为**（Codex 用户级路径、CodeBuddy 2.188.1 “已验证”、斜杠命令、远程 Release/nightly 示例日期）写成既成事实，同时目录树已与 docs/ 实际不符；而 docs/ 全量入包 + Pages 从 docs/ 发布，会把内部计划与竞品速度数字（45 秒、4×、¥19–29）变成对外承诺，直接撞上本 Mission 的 non_goals。
