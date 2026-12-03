# Decision DECISION-003

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-007
Issue: N/A
Decision: ACCEPT
Decision-ID: DECISION-003
Proposed approach: 人类 Owner 在 2026-12-02 明确指示「都推送」：把 `main` 从 `ffd0e48` 快进到 `3af715e`，同时公开 `0be8ce4`（ATO-2026-005 hiring）与 `3af715e`（ATO-2026-007 DOC-SYNC）；此前 DECISION-002 的「不推 main」被本裁定取代。
Why: 人类 Owner 直接授权；两个 Mission 均已关闭/复审通过（005 测试 42 项、清单通过；007 REVIEW-001 APPROVE）；继续把 005 留在本地会造成 main 分叉与 007 无法结项。
Alternatives:
1. 继续只保留分支备份：main 与 origin 长期分叉，005 的用户文档缺口也无法通过正式合并暴露；不采用。
2. 先补 005 文档再推：更稳但违背当下明确指示；不采用（改为 ATO-2026-008 跟进）。
Tradeoffs / risks: ATO-2026-005 的 hiring 能力先公开、README/playbook/FAQ 的用户文档仍未同步（known gap，已记入 DOC-SYNC-001 D5 与 CHANGELOG）；补救路径是 ATO-2026-008 文档补齐 Mission；远程 main 现在包含两个 Mission 的提交，回滚需要 revert 而非 reset。
Affected paths: 远端 `main`（ffd0e48 → 3af715e）；`mission/ATO-2026-007/doc-sync` 分支保留。
Tests: CI `validate` success（run 46831567219）；Pages rebuild success；`https://ooom.github.io/agent-mission-team/playbook.html` 含 `id="docsync"` 与 §15；`raw.githubusercontent.com/.../main/.../doc-sync.md` 200。
Target release: 0.4.x 协议更新，不改版本号。
Owner actions: 人类 Owner 2026-12-02 指示「都推送」；ORCH-01 执行 fast-forward + push 并复验。
```
