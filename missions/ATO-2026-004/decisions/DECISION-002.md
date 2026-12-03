# Decision DECISION-002

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-004
Issue: N/A
Decision: MODIFY
Decision-ID: DECISION-002
Proposed approach: 1) 将 README.en.md 从 DEV-01-A 划归 DEV-01，DEV-01-A 只保留 docs/assets/architecture.svg；2) 首屏字符预算按「CJK 字符 ≤420」解释，不按含代码块的原始字符总数；3) SVG 内两处措辞（spawn → 派发；批准前：不拉起子 Agent、不改文件）由 DEV-01-A 统一。
Why: DEV-01-A 的 lane 首轮指令只含 SVG，英文版未交付导致 README.md 的 [English](README.en.md) 死链；DEV-01 已掌握全部文案与硬约束，改由它镜像成本最低且不改文件边界。Packet §4 与 VERIFY-PLAN M2 的「420 字符」口径不一致（CJK 184 / 原始 679），按简报 §4.1「≤420 中文字符」解释。
Alternatives:
1. 本轮不交付英文版并删链接：违反 Packet §3.2-13，且国际入口是 D6 目标；不采用。
2. 保留死链：违反 VERIFY §7 死链清单；不采用。
3. 改文件名 README-en.md 规避 npm 收录：仍需 Owner 批准新路径，且链接更差；不采用。
Tradeoffs / risks: README.en.md 与中文版存在漂移风险（CI 不校验英文版），靠逐条对照 + Review 人工检查兜底；SVG 措辞改动需重跑 XML 校验。assignments 与 TEAM_CHARTER 已同步，Sub-Agent 未扩权。
Affected paths: README.en.md（新增，DEV-01 写）；docs/assets/architecture.svg（DEV-01-A 措辞）；missions/ATO-2026-004/{mission.json,TEAM_CHARTER.md}（Owner 记录）。
Tests: check_package.py；npm pack --dry-run；B1/B2 grep；VERIFY-PLAN-001 §2 全套；README→README.en.md 链接存在性。
Target release: 0.4.x 文档更新，不改版本号。
Owner actions: ORCH-01 记录；人类 Owner 未提出新范围，仍在本会话已批准的 A0/D6 内。
```
