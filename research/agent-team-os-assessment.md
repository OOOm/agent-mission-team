# Agent Team OS 企划借鉴评估

- Mission：`ATO-2026-001`（research / A0）
- 日期：2026-12-02
- 状态：评估完成，`DECISION-001` 待 Owner 确认
- 评估时点：`main@19c8c9b`。期间检测到并行会话的 0.4.0 安装器改动（`bin/`、`package.json` 等），不属于本 Mission，未纳入结论；它只封装 `dsh plugin`，不改变「无并发运行时」的判断。

## 0. 结论

**借方法，不并品牌。**

1. 只借鉴一件事：把「子任务 → Skill + 读写权限」做成 Mission 工件里的清单协议，不建运行时。
2. 速度主张降级为可复现实验：只报实测中位数，不写死「45 秒 / 4 倍」。
3. 不在本仓库实现并发调度器、不自研终端 Y/N UI、不与企划共用品牌或定价叙事。

一句话：企划的骨架与本仓库同源，但商品化路径与仓库定位相反；可复用的是「权限清单 + 隔离边界」，不是「极速 OS」。

## 1. 判断依据

- **骨架同源**：Owner 编排、单层 Sub-Agent、worktree/私有分支、人工闸门，在 `SKILL.md`、`operating-model.md`、`git-workflow.md` 中已有定义。
- **成本模型相反**：企划用「并行压缩等待」换速度；本仓库用「Review 前置塑形」换低返工，指标是评审周期与逃逸缺陷（`operating-model.md:74-83`）。
- **运行时为零**：`init_mission.py` 只写本地文件，`validate_mission.py` 只校验 JSON；没有 worktree 创建、并行执行、模型路由、Skill 匹配的实现。
- **付费面不成立**：仓库是 MIT、免费、平台无关的协议包；企划是付费调度器，买家、交付物、盈利方式三处不重合。

## 2. 定位对照

| 维度 | 本仓库 | Agent Team OS 企划 |
|---|---|---|
| 买家 | 使用 Git 平台的团队/个人 | 独立开发者、Tech Lead、已购 Skill 用户 |
| 交付物 | 协议、模板、角色 Agent、校验脚本 | 可运行调度器、对比 Demo、上架包 |
| 盈利 | 无（MIT） | ¥19–29 / $19–29，多平台矩阵 |
| 节奏 | Review 前置、低返工、可追溯 | 极速、先跑再修、时间指标 |
| 质量模型 | 证据链、Owner 闸门、CI | 速度对比 + 人工确认 |
| 分发 | DSH bundle / CodeBuddy / npm | WorkBuddy / 扣子 / Agensi / ZIP |
| 风险姿态 | 默认只读、外部写需授权 | 免责声明 + 用户回车 |

## 3. 借鉴映射

| # | 企划要点 | 仓库现状（证据） | 建议 |
|---|---|---|---|
| 1 | 一个需求一个 Mission；Owner 编排三线 | `SKILL.md:10-12`、`operating-model.md:14-26` | **已有**，直接复用 |
| 2 | 启动前确认团队 / locale / 权限 | `SKILL.md:18-22`、`mission-reference.md:81-93` | **已有**（Mission 级一次授权，粒度不同） |
| 3 | worktree 隔离、不碰主分支 | `operating-model.md:57`、`git-workflow.md:25` | **策略已有，执行缺失**；需父 Agent 手动建 worktree |
| 4 | 极速并发 180s → 45s（4×） | 全库无并发/耗时实现；WIP ≤2（`operating-model.md:72`） | **不建议**；先做独立基准，不写死数字 |
| 5 | 自动扫描 Skill 库并智能匹配 | `cordis.patch.yml:13-17` 只注入目录；无匹配代码 | **需新增，且高风险**；降级为 manifest 标签预筛 + 人工确认 |
| 6 | 打印清单 + 回车确认 | 无 CLI/UI；宿主 `ask_user_question` 只是软确认 | **部分**；先协议化清单，产品面另立项 |
| 7 | merge/push/删数据必须人工确认 | `SKILL.md:87-94`（A3）、`README.md:149-154` | **已有**；扩展到 JIRA 等外部系统需单独设计 |
| 8 | 免责声明作为卖点 | `SECURITY.md` 仅本地草案；MIT | **不建议**；保持内部安全说明，不做营销条款 |
| 9 | ZIP + 单脚本 <20KB + 上架定价 | 已有三种分发形态（`README.md:7-15`）；脚本 8.4–23KB | **不建议混入**；商业化另立项（A3） |
| 10 | 强模型拆解 + 快模型执行 | 本会话仅 `deepseek-flash`；subagent 支持 model/effort 参数 | **未验证**；换多模型 profile 再实测 |

## 4. 技术核查

### 4.1 仓库是「协议 + 模板 + 校验器」

`init_mission.py` 只创建目录、渲染模板、写 `mission.json`；`validate_mission.py` 只做结构与约束校验。两者都不调用 git、不创建 worktree、不启动子进程。仓库里没有调度循环、没有任务队列、没有模型路由表。

### 4.2 并行与 worktree

- 本次会话有 `subagent` 与 `workflow` 工具，可并行拉起子 Agent；子 Agent 默认继承当前模型，树深被压到一层。
- 但工具接口未暴露 `cwd` / worktree 参数，子 Agent 与父 Agent 共享工作目录；要隔离只能父 Agent 先 `git worktree add`，再在提示里要求 `cd`。
- 沙箱只允许写 workspace 内路径；worktree 放仓外可能被拒，放仓内需写 `.git/info/exclude`（仓库的 `missions/` 已在 `.gitignore:6` 被忽略，worktree 里看不到 Mission 状态）。
- 结论：并行**可做但全手工**，没有企划说的「每个子 Agent 启动时自动 worktree」。

### 4.3 模型分层

本会话 `list_subagent_models` 实测只有 `deepseek-official/deepseek-flash`（off/low/high/max）。也就是说，此刻「强模型拆解 + 快模型执行」无法演示，连对照组与实验组同模型都只能同档。是否接入 R1/Opus 级模型，取决于 profile 配置，未验证。

### 4.4 确认闸门

仓库的闸门是 **Mission 级**：批准团队、locale、autonomy、路径白名单，之后才允许实现。企划要的是 **每次运行前** 逐子任务列出 Skill 并回车确认。前者是治理，后者是运行期交互，不能互相替代。宿主侧 `ask_user_question` / plan mode 可以提供软确认，但可被跳过；真正的硬约束仍要靠 sandbox 与 approval。

### 4.5 Skill 匹配

DSH 把 Skill 目录以 provider 形式注入（本包用 `includeDefaultRoots: false` 只暴露自己的 `skills/`），但只把目录交给模型，没有排序或匹配器。仓库也没有「扫描本地 Skill 库」的代码。全盘扫描会引入隐私暴露与提示注入面；最小可行版本是 manifest 里写标签 + 路径，由父 Agent 预筛、用户确认。

### 4.6 分发现实

已有 DSH bundle（`cordis.patch.yml`）、CodeBuddy 插件与 npm 打包三种形态。企划的 ZIP 包是第四种分发，不是技术升级；「单脚本 <20KB」只是分发预算，不是架构约束（现有脚本 8.4KB/10.0KB/23.1KB，均为标准库）。

## 5. 45s Demo 最小验证方案

设计原则：在一次性仓库做，不动本仓库；同模型同 effort；只报实测。

| 项 | 设计 |
|---|---|
| 任务 | 3 个互不重叠的单文件改动 + 各自单测（例：3 个 CLI 子命令各加 `--json`） |
| A 组 | 单 Agent 串行 3 任务，同一 worktree |
| B 组 | 3 个子 Agent 各占一个 worktree，父 Agent 合并 |
| 重复 | 预热 1 次丢弃；正式 5 次，A/B 交替 |
| 指标 | wall-clock（prompt → 合并后全测通过）、token 进出、worktree/合并/审查耗时、返工、冲突、正确性 |
| 判定 | 正确性 5/5 才有效；中位加速 ≥2× 才可对外说「快」；45s 只作观察值 |

命令草案（不执行）：

```bash
printf '.worktrees/\n' >> .git/info/exclude
git worktree add .worktrees/t1 -b mission/<id>/1-<slug> main
git worktree add .worktrees/t2 -b mission/<id>/2-<slug> main
git worktree add .worktrees/t3 -b mission/<id>/3-<slug> main
# 子 Agent prompt 首行：cd .worktrees/tN；同模型同 effort
# 合并：git diff main...<branch> → git merge --no-ff → 全量测试
git worktree remove .worktrees/t1
```

记录列：`run_id, arm, rep, model, effort, wall_s, t_exec, t_merge, t_review, tokens_in, tokens_out, tests, rework, conflicts, load1`。固定冷/热 session、网络与机器负载。

并行上限：3 个等长子任务 → 理论上限约 3×（未计 worktree/合并/审查开销）；180/45 = 4× 需要 ≥4 个独立单元且零开销。仓库 WIP 又限制 active Delivery ≤2、Review ≤2，实际并行度更低。所以「4×」在当前设计下不成立。

## 6. 建议的最小切片

| 切片 | 内容 | 落点 | 前置 | 估算 |
|---|---|---|---|---|
| A 协议化 Skill 清单 | manifest 增 `assignments[].skills[{path, mode: read\|write, reason}]`；validator 校验；示例 | 本仓库（新 Mission，A1） | DECISION 批准 | 0.5–1 天 |
| B 并行基准 | 第 5 节实验，一次性仓库 | 独立仓库（A0） | 无 | 0.5–1 天 |
| C 产品化 | 打包、上架、定价、品牌 | 另立项（A3，Owner） | A/B + 商业决策 | 未估 |

Non-goals：调度器、终端 TUI、全盘扫描、45s 承诺、ZIP 上架。

## 7. 风险

- **P0 数字承诺**：4× 越过 3 并行上限；对外即翻车。
- **P0 工作区冲突**：子 Agent 共享 cwd；worktree 需在 workspace 内并排除；`missions/` 被 ignore。
- **P1 Skill 全盘扫描**：隐私 + 提示注入；需 allowlist、只读、人工审核。
- **P1 软确认当硬闸门**：`ask_user_question` 可跳过；副作用必须靠 sandbox/approval。
- **P1 合并返工吞噬收益**：三个分支冲突时，加速变负。
- **P2 双轨漂移**：ZIP 无 `engines.dsh`、无安装/卸载/watch。
- **P2 品牌稀释**：协议包与付费 OS 混名，损害现有免费用户的信任。

## 8. 路线

| 阶段 | 内容 | 状态 |
|---|---|---|
| 0 评估 | 本文 + DECISION | 完成，待 Owner |
| 1 协议扩展 | 切片 A | 需新 Mission（A1） |
| 2 基准 | 切片 B | 可立即做（独立仓库） |
| 3 商业化 | 切片 C | 需 A3 + 商业决策 |

## 9. 待 Owner 决策

1. 定位：仓库保持免费协议层，还是并入 Agent Team OS 品牌？能否共用名字？
2. 运行时：是否允许本仓库出现 CLI/调度器？一旦引入，包形态、`check_package.py` 与 CI 边界都要改。
3. 闸门粒度：Mission 级一次授权，还是每次运行回车 Y？二者不能并存。
4. 速度门槛：是否坚持「同任务、可复现、脚本公开」后才对外写倍数？
5. 免责：第三方 Skill 风险是否对外作卖点，还是只在 SKILL 内部提示？

## 附录 A：证据清单

- `SKILL.md:18-22`（preflight / approval）、`:37-43`（边界）、`:87-94`（autonomy）
- `operating-model.md:53-61`（Sub-Agent 规则）、`:72`（WIP）、`:74-83`（指标）
- `git-workflow.md:19-25`（分支/worktree）、`:46-55`（合并条件）
- `mission-reference.md:81-93`、`mission.schema.json:111-120`（approval）
- `cordis.patch.yml:13-17`（Skill provider 隔离）
- `README.md:7-15`（三形态）、`:149-154`（安全边界）
- `scripts/init_mission.py`、`skills/agent-mission-team/scripts/validate_mission.py`（无运行时）
- `.gitignore:6`（`missions/` 不入库）
- 本次会话实测：`list_subagent_models`、`git worktree list`、`validate_mission.py`、`check_package.py`

## 附录 B：复现命令

```bash
python3 skills/agent-mission-team/scripts/validate_mission.py missions/ATO-2026-001/mission.json
npm_config_cache=/tmp/ato-npm-cache python3 scripts/check_package.py
```

> 说明：本机 `~/.npm` 存在 root 属主缓存，直接跑 `check_package.py` 会报 npm EPERM；用临时缓存可绕过。这是环境问题，不是仓库问题。
>
> 范围声明：本文只做仓库与本次会话能力评估，未做市场调研；企划中的平台、定价、用户规模假设未经独立验证。
