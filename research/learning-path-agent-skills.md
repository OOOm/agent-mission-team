# Agent Skill 开发学习路线（一手资料版）

- 日期：2026-12-26
- 用途：给「想知道什么才是对的、从哪学」的自己用
- 先说结论：**这个领域没有公认的正确实践，只有一手资料 + 你自己可复现的评测。**
  抖音/公众号上的「课程」不用看；下面每一条链接都比它们更接近源头。

## 0. 三条原则

1. **一手优先**：官方文档、规范、工程博客、开源样例。二手解读只用来发现入口，不用作论据。
2. **能复现的才算知识**：任何「提升 xx%」「省 xx% token」都要自己在 10 个真实用例上跑对照。
   抖音课程说自己好，是因为不用被你复测。
3. **两个声音一起读**：Anthropic 说该把子 Agent 折回主循环，Cognition 说「Don't Build Multi-Agents」。
   知道它们在什么条件下成立，比背结论有用。

## 1. 阅读顺序（约 6–8 小时，别贪多）

### 第 1 级：Skill 是什么、怎么写（必读）

| 资料 | 为什么读 |
|---|---|
| [Building agents with Agent Skills](https://claude.com/resources/articles/building-agents-with-skills-equipping-agents-for-specialized-work) | 渐进披露、三层加载、Skill 什么时候该写成 Skill |
| [Agent Skills Specification](https://agentskills.io/specification) | 目录结构、frontmatter、长度限制；仓库 `check_package.py` 校验的就是这一份 |
| [Agent Skills — Creating a skill](https://agentskills.io/skill.md) | 从 0 写一个 Skill 的步骤（含 best practices 入口） |
| [Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) | 触发靠 description；先读这篇再改 frontmatter |

### 第 2 级：Agent 与上下文怎么工作（决定架构）

| 资料 | 为什么读 |
|---|---|
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | workflow vs agent、何时加复杂度、什么时候简单循环就够 |
| [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 上下文是稀缺资源；为什么「按需披露」比「全量塞进去」好 |
| [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | 工具/参数的说明怎么写才让模型用对 |
| [Building agents: When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop) | 你转述的那段视频总结的源头；子 Agent → 主循环 + 渐进披露的迁移方法 |
| [Multi-agent research systems](https://www.anthropic.com/engineering/multi-agent-research-system) | 多 Agent 在什么场景确实值得（宽探索、并行调研）；它的成本与失败模式 |
| [Don't Build Multi-Agents — Cognition](https://cognition.com/blog/dont-build-multi-agents) | 反方观点：上下文不共享会让多 Agent 很脆；读了才知道「什么时候才该拆」 |

### 第 3 级：评测（决定你有没有变好）

| 资料 | 为什么读 |
|---|---|
| [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills) | 本仓库 `evals/README.md` 就引这篇：断言、基线、对照、迭代到平台期 |
| [Optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) | 触发率的测法：多条查询、多次运行、阈值 |
| [OpenAI evals docs](https://platform.openai.com/docs/guides/evals) | 通用评测/断言的另一种写法，可互相对照 |

### 第 4 级：看样例，不只读文章

| 资料 | 为什么读 |
|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | 官方开源 Skill 集：目录怎么分、SKILL.md 多长、脚本怎么放 |
| 本机 DSH 文档（安装目录 `docs/user/` 与 `dsh-doc` skill） | 你发的是 DSH bundle，不是纯文本 Skill；provider / 插件 / Skill 加载面以本机版本文档为准 |

## 2. 哪些东西不要学

- 标题带「三天精通」「保证提效 xx%」「内部讲师」但拿不出一手来源和复现步骤的课。
- 只讲成功的案例、不给基线、不给成本的「最佳实践」。
- 把「多 Agent 分工」当默认答案、把「角色名」当架构的教程。
- 任何没有说清「在什么情况下不适用」的规则。

## 3. 怎么把读到的变成本事（这周就能做）

1. **每读一篇只留一张卡片**：一个观点 + 一个在本项目里可验证的预测 + 去哪测。
2. **一次只改一个变量**：基线（现版）→ 新草案；同一批用例、同一模型。
3. **记四类数**：硬闸门合规（0/1）、产出质量（按 rubric）、成本（墙钟 / token / 工具轮次 / 询问次数 / 产物文件数）、失败与回滚。
4. **写下反证**：如果不成立长什么样？多少就算失败？先写再跑。
5. **能复现才写进文档**；写进对外文档要有指向命令、路径或 run 的证据（这也是仓库自己的文档纪律）。

## 4. 你目前「已证明」与「还没证明」

- 已证明（可复现）：`npm test` 104 个单测 + `check_package.py` 通过；npm pack 60 个文件；三种分发形态存在并各有检查；16 个 Mission 可被校验。
- 未证明：换上新 Skill 后模型是否少返工、少问人、更快；并行子 Agent 在真实任务上是否比单 Agent 快。
  目前只有 ATO-2026-003 的合成基准（3 个独立小任务，墙钟 1.27×，n=5）和零散的 Mission 记录。
- 所以下一阶段：**评测驱动，而不是再写一篇更长的规则。**

## 5. 一周读 + 练的节奏（建议）

| 日 | 读 | 练 |
|---|---|---|
| 1 | Skill 是什么 ×2 + 规范 | 对照本仓库 `SKILL.md`：哪些是元数据、哪些是渐进披露 |
| 2 | Building effective agents + Context engineering | 写下「当前 Skill 哪些设计是反的」3 条 |
| 3 | Fold subagents 文章 + Cognition 反方 | 写 1 条 Delegation Gate，举 3 个该开 / 3 个不该开的真实任务 |
| 4 | Evaluating skill output quality | 从 16 个 Mission 里挑 10 个用例，写 Done when |
| 5 | Optimizing descriptions | 跑现版基线（记录 5 个数） |
| 6 | anthropics/skills 样例 | 试一个 Loop 的播报格式，看是否真的能让人判断进度 |
| 7 | 回看：哪条观点没经住测 | 删掉它，更新文档 |

不贪多：**一篇一手资料 + 一个小实验** 比十篇二手文章有用。
