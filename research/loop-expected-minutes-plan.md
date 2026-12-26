# 小计划：Loop 预期执行时间可设置（默认 5 分钟）

- 日期：2026-12-26
- 状态：待实施的小计划
- 目标：每个 Loop 的「预计执行时间」是一个可设置的值，**默认 5 分钟**；按**所用模型的能力**与**任务难度**由主 Agent 估，并显示给用户，用来判断「快了 / 拖了」。

## 1. 要加的东西

### Manifest

`execution.default_loop_minutes`（可选，默认 5）：

```json
"execution": {
  "mode": "solo",
  "timebox_minutes": 60,
  "max_attempts": 2,
  "default_loop_minutes": 5
}
```

- integer，范围 1–240，默认 5；`validate_mission.py` 与 schema 同步校验。
- 这是「没有单独估计时的默认值」，不是硬截止。

### 每个 Loop 的预计

`LOOP-LOG.md` 表格加一列 **预计**（分钟），例如：

```
| Loop | Goal | Done when | 预计 | Status | Attempts | Evidence / next | Time used |
|---|---|---|---|---|---|---|---|
| 1 | 复现 | 新单测在 main 红 | 5 | PASS | 1 | … | 2m |
| 2 | 实现 | 新单测绿 + check.py 全绿 | 15 | PASS | 1 | … | 20m |
```

- 省略 = 用 `execution.default_loop_minutes`（默认 5）。
- 允许按任务难度覆盖：小（文档/复现）2–5；中（单模块 + 测试）5–15；大（跨模块/浏览器/集成）20–40。
- **模型能力**：开工前按当前模型/推理等级做一次粗校准——同一个人跑 2–3 个 Loop 后，用实际用时更新剩余 Loop 的预计；强模型不自动减半，要有自己的数据。
- 估计写成一句理由也可以（可选，`预计理由:`），不强迫。

### 播报

Loop 开始/结束照旧，但用这个值：

```text
[Loop 2/4] 实现空白宽松兜底 — Done when: … — 预计 15 分钟（模型：DeepSeek-V4.1-Flash High）
[Loop 2/4] PASS — … — 预计 15 分钟 / 实际 20 分钟 — 下一个：Loop 3/4 …
```

## 2. 它怎么被用（规则，不是新表单）

- **预计只是估计**：`execution.timebox_minutes` 仍是硬停；预计不替代它。
- 超过预计 2 倍仍未 PASS → 会话里说一句「超出预计」；超过 3 倍 → 按停问规则给「继续/换方案/停」选项。
- 连续 2 个 Loop 的实际 > 预计 → 调整剩余 Loop 的预计，并在下一条播报里说。
- 连续 2 个 Loop 的实际 < 预计 的一半 → 可以下调剩余预计，但别虚报。
- 用户看得到「预计 / 实际」，不需要回复。

## 3. 改动文件（很小）

| 文件 | 改什么 |
|---|---|
| `references/mission.schema.json` | `execution.default_loop_minutes`：integer 1–240，optional |
| `scripts/validate_mission.py` | 新常量 + `check_execution()` 校验（默认 5，越界报错） |
| `scripts/init_mission.py` | 新增 `--loop-minutes`（默认 5），写入 `execution.default_loop_minutes`；模板值 `LOOP_MINUTES` |
| `assets/templates/LOOP_LOG.md` | 表格加「预计」列（默认渲染 5） |
| `assets/templates/DELIVERY_CONTRACT.md` | Loop 表加「预计」列 |
| `references/loop-delivery.md` + `SKILL.md` | 规则：默认 5、按模型/难度可改、超时播报与调整 |
| `scripts/check_delivery.py`（可选） | 读 LOOP-LOG 时可检查「预计」是正整数，空 = 默认值；不影响 status 判定 |
| `scripts/test_validate_mission.py` | 新增 4–6 个单测：默认值、边界 1/240、0/241/布尔拒绝、init 参数生效 |
| `CHANGELOG.md` | 记一个新增项；版本随下次（如 v0.9.2） |

## 4. 验收

- 旧 manifest（没有 `default_loop_minutes`）仍合法，等效 5。
- 新 `init_mission.py` 默认产出 `default_loop_minutes: 5`，LOOP-LOG 预计列有 5。
- 设 1 / 240 接受；0 / 241 / `true` 报可读错误。
- `npm test`（当前 124 单测 + 新增）与 `npm pack --dry-run` 绿。
- 真实会话中：Loop 播报和 LOOP-LOG 都能看到「预计」；超出 2×/3× 会说话/停下。

## 5. 待定（先按默认走）

- 字段名：`default_loop_minutes`（全局）/ `预计`（每 Loop 列）。
- 是否给模型能力加一个枚举（fast / standard / reasoning）：**先不加**——没有跨模型校准数据前，只作为主 Agent 的估计依据，不写死公式。
- 是否把每 Loop 预计放进 `mission.json`：**先不加**，放 LOOP-LOG 表列即可，避免两处同步；要机检时再由 `check_delivery.py` 读表。

## 6. 不做的事

- 不再增加审批/表单；用户不看也不回。
- 不把预计当承诺（不写「保证 5 分钟」）。
- 不单独立项做大版本；随下一次小修发布即可。
