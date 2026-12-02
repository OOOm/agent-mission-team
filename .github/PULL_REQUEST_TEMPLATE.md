<!-- 协议 token 保持英文，正文用中文。提交前删掉本注释。 -->

## 关联

- Mission Issue: #
- Decision: DECISION-
- Implementation Packet:
- 解决的 Issue: #

## 变更

- 分支: `mission/<mission-id>/<issue>-<slug>`
- 文件数: N（全部在 `allowed_paths` 内）
- 行为变化: 无 / 有（一句话说明）

## 证据

- Commit:
- 命令与退出码:
- CI:
- Review: REV-<id>，结论 APPROVE / REVISE（链接）

## 检查清单

- [ ] 范围与已批准 Mission 一致，没有夹带无关改动
- [ ] 每条验收命令都实跑过，退出码为 0
- [ ] CI 全绿（不是「稍后重跑」）
- [ ] Review 已在最终补丁上给出 APPROVE
- [ ] 批准人不是作者；A3 动作已由 Human Owner 批准
- [ ] 已写 DOC-SYNC 行：改了哪几个读者可见文件，或为什么没有
- [ ] 回滚方式已写明

## 回滚

<!-- 一行说清如何干净撤回：revert 哪个 commit / 恢复哪个文件 / 关哪个开关。 -->

## 未覆盖与残余风险

<!-- 已知不做的、留给后续 Issue 的。没有就写 none。 -->

## 合并后

- [ ] 合并后已在主分支跑回归，不是只看 PR 检查
- [ ] Mission Issue 已回贴 `MISSION-EVIDENCE` 后再关闭（不由机器人代关闭）
