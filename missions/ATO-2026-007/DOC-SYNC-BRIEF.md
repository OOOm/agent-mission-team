# DOC-SYNC 简报：合并前的文档同步闸门

- Mission：ATO-2026-007 ｜ 作者：DISC-01（Discovery，产品经理线）｜ 基线：`main@0be8ce4`，2026-12-02
- 读者：ORCH-01、REV-01、DEV-01。本文定「闸门长什么样」，不写实现代码。
- 结论：Integrate 内、merge 之前加一次双人文档核对，按 MR/PR 跑；不新增阶段、字段、脚本或 CI。

## 1. 问题陈述：文档漂移的成本，本仓库已经付过三次

文档不是「一个 README」，而是一组可执行承诺：命令能跑、字段能过校验、链接能打开、术语指同一件事。漂移的成本落在具体的人身上：新用户照旧命令装、装完才炸；贡献者照 CONTRIBUTING 提交、CI 红一轮；已合并的能力在用户文档里不存在，等于没发布；维护者只能从 git log 反推「当时为什么这么写」。

本仓库最近三个案例就是三种漂移：

| 案例 | 事实（文件/提交级） | 漂移在哪 |
|---|---|---|
| ATO-2026-004 `e094b91` | 17 文件、+822/−204：README.md 282 行增删、新增 `README.en.md` 与 quickstart/faq/releasing/index 四个 docs 页、`locale/{en,zh}.json` 各 1 行、CONTRIBUTING +11、SECURITY +4、CHANGELOG +32、2 个文档 `git mv` 到 `research/` | 一次「写文档」同时改了分发面（locale、入包 docs）与贡献流程；「只改 README」的直觉不成立 |
| ATO-2026-005 `0be8ce4` | 10 文件、+1272/−17：SKILL、operating-model、mission-reference、schema、validator、测试、HIRE 模板、3 个角色 brief；README / README.en / docs/*.md / playbook / CHANGELOG **0 文件** | 协议能力合并了，用户侧不可见：HEAD 上 `grep -i hiring README* docs CHANGELOG.md` 无命中；005 证据自己写着「未修改 docs/playbook.html（按 P1）」，但没有后续 owner 与时间 |
| nightly `75f24cc` | `.github/workflows/nightly.yml` +16/−2、README.md 4 行、`scripts/check_package.py` +3；CHANGELOG 的 nightly 条目落在第二个 `### Changed`（CHANGELOG.md:18），而 :13 已有同名标题 | 内容同步了，结构没同步；同一个 Unreleased 下两个 Changed，发版时没人知道该信哪个 |

所以问题不是「文档很重要」，而是：**漂移发生在文件之间，不发生在某个文件里**。只靠写代码的人顺手改 README，会漏掉 005 这种「协议改了、用户文档没动」，也会漏掉 75f24cc 这种「内容改了、结构坏了」。

## 2. 一句话定义与位置

**DOC-SYNC：在 Integrate 阶段、合并到 main 之前，产品经理（Discovery）与 Parent Developer 对照同一份代码 diff，逐份判定相关文档「改 / 不改并给理由」，矩阵与签署写进 Mission evidence 和 MR/PR 描述；Owner-Agent 未见记录不放行合并。**

位置（不新增第 9 阶段）：

```text
… 5 Deliver → 6 Verify（Review APPROVE）→ 7 Integrate
                                               ├─ 0. DOC-SYNC（本闸门，按 MR/PR 跑）
                                               ├─ 1. merge
                                               └─ 2. 合并后主分支回归
→ 8 Close
```

- 触发粒度是 **MR/PR**，不是 Mission：一个 Mission 多个 MR，每个都记录；文档-only MR 也记一行（diff 只含 docs + 链接/打包检查）。
- 上游依赖 Verify APPROVE 与 CI 绿；DOC-SYNC 不替代两者，只补「用户可见面」。
- 下游硬门禁：`git-workflow.md` 的 merge conditions 增加一条「DOC-SYNC recorded」；没有它，Owner-Agent 不执行 merge。

## 3. 角色分工

| 角色 | 必须做 | 不能做 |
|---|---|---|
| 产品经理（Discovery，DISC-01） | 从 diff 读出「哪个读者会看到什么变化」；按 §5 列出受影响文档与锚点；判定每行「改/不改」的理由是否成立；核对命令、术语、承诺没有超出证据；在矩阵上签 PM | 不判断技术行为对不对（Dev/Review 的事）；不改代码或协议语义；不替 Dev 签「无影响」；不写「以后补」而不给 owner/触发条件 |
| 开发者（Parent Developer，DEV-01） | 给出 diff 清单（路径 + 行 + 行为差异），指出命令/参数/输出/字段/打包/版本变化；在同一个 MR 里改文档（单写者）；跑 §7 的检查并贴输出；在矩阵上签 DEV | 不自行把行为变更标成「无文档影响」；不写「打算实现但还没实现」的文档；不扩大 scope；不替 PM 签读者影响 |
| Review（REV-01） | 独立反查：抽样（含至少 1 行「不改」）要求指到 diff 行；核对每行有链接或理由；跑 `check_package.py`、`npm pack --dry-run`、playbook 锚点与中英一致性；给 APPROVE/REVISE | 不替 PM 做产品取舍，不替 Dev 改实现；不批准自己写的矩阵行 |
| Owner-Agent（ORCH-01） | 确认 MR/PR 里有 DOC-SYNC 摘要与 evidence 链接；无记录不 merge；把 `DOC-SYNC`/`MERGE` 写进 MR；冲突时路由给对应角色 | 不填矩阵、不改文档、不替任何一方签字；不把「口头同意」当记录 |

**为什么必须两个人**：diff 到读者影响需要两种知识——Dev 知道「什么变了」，PM 知道「谁在读、文档承诺了什么」。单方签字必然退化成一种：Dev 单独签 → 文档写成实现说明（005 把 `hiring_policy` 写进 references/schema，用户入口一字未动，能力等于没发布）；PM 单独签 → 文档写成愿望清单，无法验证 merge 后的真实输出与边界。任一方批准自己的行，也与「实现者不批准自己的实现」同构。

## 4. 触发条件

命中任一「必跑」，全量走矩阵；只命中「一行」的，矩阵仍留一行，写明为什么其余类不受影响。

**必跑（改动落在用户可观察面）**

1. 命令 / 参数 / 环境变量 / 输出 / 错误文案 / 退出码。
2. 行为、边界、默认值、安全或权限模型。
3. 安装、升级、分发形态、profile、来源、tarball、tag、nightly。
4. schema / 字段 / 校验规则（manifest 能过或不能过）。
5. 文案、术语、角色名、工作线名、协议 token。
6. 目录移动、打包白名单、docs 站点结构或锚点。
7. 版本号、Release 边界、CHANGELOG 归类。
8. 示例、模板、Agent 角色 prompt（有人会整段复制）。
9. 新增或修改对外承诺、兼容性、前置条件。

**只记一行（不改文档，但要写理由）**

- 纯内部重构，输入输出与错误行为不变（指到 diff hunk）。
- 只改测试、注释、内部变量名。
- CI 内部步骤变化，不影响用户命令与产物。
- 依赖升级且无用户可见影响。
- `missions/`、`research/` 内的改动（前者被 gitignore，后者不对外、不入包）。
- 只改文档本身（仍跑链接与打包检查）。

**判不准就按必跑处理**；「可能没影响」不是一行理由。

## 5. 文档清单的分类法（按读者与承诺，不按目录穷举）

扫描用 `git ls-files` + `git grep` 实测；下表是「去哪找」，不是「只改这些」。

| 类别 | 本仓库实例（非穷举） | 什么改动会波及 |
|---|---|---|
| 用户入口 | `README.md`、`README.en.md`、`docs/index.html` | 定位、首屏命令、前置版本、分发形态、不适用场景、任何对外数字；中英必须同事实 |
| 使用文档 | `docs/quickstart.md`、`docs/faq.md`、`docs/releasing.md` | 步骤、命令、失败/降级路径、升级与版本、nightly 行为 |
| 宿主适配 | `docs/playbook.html` 08 节、`agents/mission-*.md`、`.codebuddy-plugin/`、`scripts/install_codebuddy.py`、`locale/*.json` | 宿主能力、安装方式、Agent 角色边界、插件元数据 |
| 协议与模板 | `skills/agent-mission-team/SKILL.md`、`references/*.md`、`references/mission.schema.json`、`assets/templates/*`、`CONTRIBUTING.md`、`SECURITY.md` | 生命周期、角色、事件、门禁、字段规则、贡献/安全边界 |
| 示例与 Agent | `assets/examples/minimal-mission.json`、`assets/roles/*.md`、`agents/*.md` | 字段增删、角色职责、prompt 约束；示例必须能被 validator 跑过 |
| 打包与版本 | `package.json`（version/engines/files/exports）、`docs/releasing.md`、README 的 tarball 名、CHANGELOG 版本节 | 版本、打包清单、engines、发布步骤、`docs/` 全量入包的体积 |
| 变更记录 | `CHANGELOG.md` | 任何用户可见变更；一条一行、带 commit、归到正确版本与标题下 |

跨类规则：术语表（004 §9）与 `CONTRIBUTING.md` 文档纪律是**全局约束**；改一个词就 `git grep` 全仓，不只看本类。

## 6. 「不改」的判定规则

每一行「不改」都必须写理由；没有理由的行，Review 按「必须改」处理。

**有效理由（必须可证伪）**

- 行为等价：指到 diff hunk，说明输入/输出/错误未变，如「仅提取内部函数，CLI 输出不变（diff: xxx.py:12-20）」。
- 文档不承诺该层：说明该细节由哪份文档负责，或明确不在对外文档范围（`research/`、`missions/`）。
- 已有权威描述且仍成立：给 `file:line`，Review 复核该行仍然正确。
- 登记延期：仅限**非用户可见**项，且必须有 owner、触发条件、存放位置；用户可见项不允许延期合并。

**偷懒（Review 直接 REVISE）**

「无影响」「改动很小」「文档已是最新」「下次统一改」「README 不用改」「PM 说不用」「同 004/005」；只有结论没有文件/行/hunk；复制上一行理由；空行。

补充：文档内容正确但版本号/锚点变了，也要记「已确认，无需改（file:line）」，不能留空。

## 7. 产出物最小规格

矩阵（`assets/templates/DOC_SYNC.md`，落盘 `missions/<id>/evidence/DOC-SYNC-00x.md`）：

```text
ID | 类别 | 文档与锚点 | 触发改动（diff path:line） | 动作 | 证据（链接/理由） | 作者 | 复核
D1 | 用户入口 | README.md#5-分钟上手 | SKILL.md:64-74 | 改 | commit <sha> / README.md:13 | PM+DEV | REV
D2 | 使用文档 | docs/faq.md Q5 | 无 | 不改 | 行为等价，diff 仅内部函数 x.py:12-20 | PM | REV
```

- 列不删；「动作」只有 `改` / `不改` / `新增` / `删除`；每行必须有链接或可核对理由。
- 证据：改 → 合并后文件行或 commit；不改 → diff hunk / grep 输出；命令变化 → 命令 + 期望输出各一行。
- 签署：PM、DEV 各一行「已核对 N 行，含 X 行不改」+ 时间；REV 一行 `APPROVE/REVISE` + 抽样行号。
- 位置：完整矩阵进 Mission evidence；MR/PR 描述放 5–10 行摘要 + 链接。**`missions/` 被 gitignore，不能只写在那里**。
- 同步落点：`git-workflow.md` 的 merge conditions、`EVIDENCE.md` 增加 DOC-SYNC 链接行、`VERIFY_PLAN.md` 增加「DOC-SYNC 是否已记录」。

**照做顺序（Dev 起手，PM 接）**

1. `git diff --stat main...HEAD` 与 `git diff -U0 main...HEAD`（本地 main 落后时先 fetch），产出 diff 清单。
2. `git diff --name-status main...HEAD` 对照 §4 标必跑项；`git grep -n '<变更的 token>' -- README* docs skills agents` 找现存提及。
3. PM 按 §5 建行；Dev 补 diff 行；不确定的行按必跑。
4. Dev 在同一个 MR 改文档；PM 核对文案与术语；跑 `python3 scripts/check_package.py` 与 `npm_config_cache=/tmp/ato-npm-cache npm pack --dry-run`。
5. Review 抽样反查（至少 1 行不改 + 1 行新增/修改），看是否指得到 diff 行。
6. Owner-Agent 记录 `DOC-SYNC` 与 evidence 链接后才 merge；合并后复跑检查。

## 8. 失败模式与防线

| 失败模式 | 具体表现 | 防线（可执行） |
|---|---|---|
| 橡皮图章 | PM/Dev 没看 diff 就签；矩阵全是「不改」 | Review 随机抽 2 行（含 1 行不改），要求现场指到 `path:line`；指不到 → REVISE，不接受「看 MR 就行」 |
| 文档膨胀 | 每个改动都新增一页，`docs/` 越装越大 | 先改现有锚点；新增文件必须说明「新读者/新承诺」；`docs/` 全量入包（CONTRIBUTING §3），新增页要在 MR 写体积影响 |
| PM/Dev 互相等 | Dev 等 PM 看 diff，PM 等 Dev 改完 | Dev 开工即贴 diff 清单，DOC-SYNC 与 MR 打开同一轮完成；一个 review round 未闭环，Owner-Agent 指定 owner，不设「等对方」状态 |
| 只在最后才发现 | 合并前 10 分钟才发现 FAQ 要改 | 第一笔 commit 就按 §4 标 doc-impact；改动跨 3 类以上时 Shape 阶段就拉 PM；DOC-SYNC 草稿随 MR 打开，不随 merge 开始 |
| 形式主义 | 7 类各写一行「无影响」，或小改也走全套 | 允许整类合并成一行「本类不涉及，因为…」；一行代码改动允许 2–3 行矩阵；Review 只看「有没有漏」与「理由是否可证伪」，不数行数 |

## 9. 与非目标的边界

- 不做运行时、调度器、文档生成器；DOC-SYNC 是一份记录，不是新服务。
- 不加 `mission.schema.json` 字段、不改 validator、不加 Team Manifest 角色字段；产品经理 = Discovery 工作线。
- 不写「猜 diff 影响」的脚本/CI：机械项（tarball 名、锚点、打包清单）已由 `check_package.py` 覆盖，其余靠人判断。
- 不承诺固定时长、文档覆盖率、效率提升；不把「文档写得好」当验收，验收的是「该改的改了、不改的有理由」。
- 不改合并后的发布流程；`Close` 只引用 DOC-SYNC 记录，不重复执行。

## 10. 可直接落地的文案草稿

**SKILL 边界（Non-negotiable boundaries 增加一句）**
> 合并到 main 前必须有 DOC-SYNC 记录：产品经理（Discovery）与 Parent Developer 逐份核对受影响文档；没有记录的 MR/PR 不放行。

**Workflow（插在 Review 之后、Merge 之前，原 8/9 顺延）**
> 8. 在 Integrate 内执行 DOC-SYNC：Parent Developer 给 diff 清单，Discovery 完成文档矩阵，Review 反查，Owner-Agent 记录后才合并。

**playbook 第 15 节（标题 + 3 句导语）**
> 15　DOC-SYNC：合并前的文档同步
> 代码合并了，README、FAQ、模板和 Agent prompt 可能还停在上一版。
> 它在 Integrate 内、合并之前按 MR/PR 跑，不新增阶段：产品经理列出受影响的读者面，开发者给出 diff 行，Review 反查漏项。
> 产出一张矩阵，每行要么有更新链接，要么有不改的理由；没有记录不合并。

**README「工作方式」增加一段（中文 2 句）**
> 合并前还有一道 DOC-SYNC：产品经理与开发者对照同一份 diff，逐份确认 README、FAQ、模板和 Agent 角色是否需要改；每行要么给出更新链接，要么给出不改的理由。没有这份记录，Owner-Agent 不放行合并。

**README.en「How it works」对应（英文 2 句）**
> Before merging, a DOC-SYNC pass has the Discovery lane (product manager) and the Parent Developer check the same diff against every reader-facing doc; each row either links to the update or records why no change is needed. Without that record, the Owner-Agent does not merge.

## 11. 成功信号（可观察，不设数字指标）

- 矩阵每一行都能点开链接，或指到一条 `path:line` 的理由；没有空行。
- Review 随机抽的行都能在 diff 里找到对应 hunk；抽不到就说明闸门在走形式。
- MR/PR 描述里有 DOC-SYNC 链接；`git log` 能回答「这次为什么没改某文档」。
- 合并后 `python3 scripts/check_package.py` 通过，playbook 无死链，README 中英链接与事实一致。
- 用户可见变更没有「以后再补」的遗留行；非用户可见的延期项都有 owner 与触发条件。
- 首次 dogfood（本 Mission）就能抓出至少一处别人漏掉的文档行；若连续多次空矩阵，回看 §4 是否过窄，而不是宣布流程有效。
