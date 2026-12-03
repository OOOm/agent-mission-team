# ATO-2026-005 产品简报 PRODUCT-BRIEF-001

- 作者：DISC-02｜日期：2026-12-02｜状态：待 Human Owner 审核
- 事实基线：`main@75f24cc`，工作区干净，包版本 0.4.0
- 标注：**事实**＝可在仓库内指回；**假设**＝无基线，需试点验证

## 0. 结论先行

值得做，但卖点不是更多 Agent，而是可审批、可解散的岗位合同。MVP 只做协议与模板；最大风险是审批疲劳与角色泛滥，不是实现难度。建议先协议 MVP，用一次 UI 岗位 dry run 验收；请 Owner 先答第 9 节。

## 1. 一句话定义

**事实**：仓库已有 Mission → Team Manifest → assignments 协议链，`assignments` 只声明 Skill 与 read/write，write 不等于授权（`mission-reference.md:126`）。

临时专家雇佣是写入 Git 的岗位合同：Owner-Agent 在预批的 `hiring_policy`（人数、角色白名单、写路径阈值）内，为单一任务雇佣一层、限权、限时的专家，产出、验收、解散都进 Git。

它不是自动招聘引擎、运行时调度器或新 Agent 体系，也不改变「Team Manifest 先批准」与「Git 是证据总线」。

## 2. 目标用户与场景

用户（**假设**：1–8 人团队中兼任 Human Owner 与编排者的人）——偶发跨专业需求，但不愿为每个专业常设岗位。

- **UI 升级**：设计系统换版，3 个页面要改。雇 UI 专家，只写指定前端路径，交付截图对比与构建通过。
- **架构升级**：拆模块或引入队列。雇架构师，只读仓库，交付 ADR（≥2 方案、迁移顺序、回滚），不改代码。
- **数据库优化**：慢查询治理。雇 DBA，只读脱敏 schema 与 explain，交付迁移/回滚 SQL，先在 staging 验证，永不拿生产写权限。

## 3. 痛点与现有替代

没有它：跨专业需求要么 Owner-Agent 自己做（上下文与专业性都不够），要么随手拉 Sub-Agent。但 **事实**上 Sub-Agent 只在 Delivery lane、Packet 之后、向 Parent Developer 汇报（`SKILL.md:33`、`operating-model.md:53-61`），没有简报、验收、时间盒与解散语义；权限靠口头，产出散在会话里。

Team Manifest 不够：**事实**上它按 Mission 批固定阵容（`mission-reference.md:93`），加人是审批事件，不是额度事件。

assignments 不够：它只回答「用什么 Skill、读还是写」，不回答「干什么、做到什么算完、何时散、产出在哪」。二者互补：assignments 管工具面，hire 管合同面。

## 4. 价值主张与差异化

相对「随手拉一个 subagent」，差四件事：

- **授权**：policy 先批人数、角色、写阈值；额度内自主，超额才升级。
- **边界**：简报写死 allowed paths、read/write、禁止动作、一层汇报。
- **审计**：HIRE + assignments + evidence + 解散记录，可回放。
- **解散**：明确 term 与移交，身份不复用；模板沉淀为组织记忆。

不承诺更快：**事实**上 3 个独立小任务并行墙钟中位仅 1.27×，固定开销约 13s（`missions/ATO-2026-003/reports/BENCHMARK-001.md`），雇佣同样有启动与集成成本。

## 5. MVP 范围

**Must**
- `hiring_policy`：角色白名单、同时在岗上限、写路径阈值、默认 timebox、升级条件。
- `hires`：记录 role、brief、acceptance、timebox、evidence、dismissed_at；与 `assignments` 交叉引用（owner=专家 ID，skills 带 read/write）。
- HIRE 模板 + UI/架构/DBA 三个岗位模板。
- validator：有 hires 时 policy 缺失即 ERROR；角色越白名单、超编、写路径越界、嵌套、缺解散记录均 ERROR；9 条 assignment 测试不回归。
- 一次 UI 岗位 dry run（只产工件，不改产品代码）。

**Should**：一句话升级模板；岗位默认 timebox；解散复盘字段。

**Could**：岗位库扩展（安全/性能/文档）；由 Git 记录生成雇佣度量；模板 lint。

**Won't**：自动识别需求并 hire、嵌套、生产写权限或凭据、token 计费、运行时调度、专家合并 PR（**事实**：`SKILL.md:43`）。

## 6. 用户故事与验收示例

**UI**：输入改版需求 + 允许路径 `web/src/pages/**` → 简报写 3 页、design token 版本、禁改路由/API、交付截图与 a11y → 产出 commit、截图、构建日志 → 验收构建通过、3 页视觉对比、无越界文件。

**架构**：输入拆分目标与约束 → 简报只读、交付 ADR（≥2 方案、决策矩阵、迁移步骤、回滚）→ 产出 ADR 与风险清单 → 验收 Review 接受、代码 diff 为空、结论可被后续 Packet 引用。

**DBA**：输入慢查询清单与脱敏 schema → 简报只读、交付 explain 前后对比、迁移与回滚 SQL、staging 记录、禁生产凭据 → 产出 SQL 与 staging 证据 → 验收回滚演练成功、无生产连接、迁移由人类执行。

## 7. 成功指标

1. **越权写入 0**：hire 的 write path 出 policy allowlist 的实例为 0（validator 拒绝 + 事后抽样）。
2. **五件套 100%**：brief/acceptance/timebox/evidence/dismissal 齐全，缺一即 ERROR。
3. **Owner 手动审批 ≤2 次/Mission**：1 次 policy + 至多 1 次例外，按 approval/DECISION 计数。
4. **Timebox 命中或按时升级 ≥90%**（**假设**：无基线，MVP 后回填）。
5. **模板复用 ≥1 次/Mission**：同岗位第二次 hire 由模板派生。

## 8. 风险与反例

1. **角色泛滥**：什么都像需要专家。对策：先问现有 lane 能否覆盖；policy 设上限，统计 hires/Mission。
2. **质量不稳**：短上下文易产出「看着专业」的错 ADR/迁移。对策：验收前置、Review 抽检、只读岗位给反例与回滚；不承诺质量提升。
3. **审批疲劳**：policy 太细天天批，太粗失控。对策：只批 policy，例外用一句话模板。
4. **成本**：每次 hire 都有启动、交接、集成开销。对策：timebox + 小任务禁止 hire。
5. **安全**：`mode: write` 只是声明（`mission-reference.md:126`），拦截靠 autonomy/scope/sandbox；只读也可能带走数据。对策：脱敏、禁凭据、禁 push 保护分支。
6. **责任归属**：专家产出出错谁负责？对策：Owner-Agent 唯一对外负责；专家不对外、不合并；解散记录写移交。
7. **协议自相矛盾**（**事实**）：schema 把 `subagents_report_to` 固定为 `parent-developer`，本能力却要专家向 Owner-Agent 汇报；`assignments.owner` 只收 team_manifest 内 ID（`validate_mission.py:125`）。不先解决，复用 assignments 会直接 ERROR。

## 9. 待 Owner 决策

1. **审批粒度**：每 Mission 批一次 policy（建议），还是按 lane/阶段批？
2. **专家身份放哪**：进 `team_manifest`（复用校验，改动小但混淆 sub-agent 与 specialist），还是独立 `hires` 命名空间（干净但需新校验与迁移）？
3. **写阈值**：路径 allowlist（建议）还是操作类型？是否一律禁止专家 push 与合并？
4. **默认额度**：同时在岗人数（建议 2）与单次 timebox（建议 1 个工作日），Owner 定基线。
5. **岗位记忆**：是否跨 Mission 复用？若复用，模板放 `assets/roles/` 还是 Mission 内？

## 10. 推荐路线

**先协议 MVP，再试跑。**

理由：没有 policy，试跑只是临时 prompt，无额度与审计；协议改动小，能被 validator 立即证明；试跑真正回答「验收标准写对没有」，放进 MVP 做一次 UI dry run 即可；审批疲劳与角色泛滥要在使用中看，MVP 后用指标决定是否扩岗位。

工作量：2 个可选字段 + validator 约 5 条规则 + 4 个模板 + 测试，像一个普通 Mission 的交付量，一个 Developer 一轮可完成（不承诺天数）；dry run 只是多一个任务与一次 Review，不新增运行时。

反面：若 Owner 担心模板脱离实际，可先试跑一个 UI 岗位，但额度与解散要手工记录，成本更高，n=1 也不足以定阈值。

请 Owner 拍板第 9 节后，Review 出 Implementation Packet。
