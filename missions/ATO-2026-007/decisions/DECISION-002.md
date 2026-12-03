# Decision DECISION-002

```text
[ROLE=OWNER][AGENT=ORCH-01][TYPE=DECISION]
Mission: ATO-2026-007
Issue: N/A
Decision: MODIFY
Decision-ID: DECISION-002
Proposed approach: 不推 main；把 `mission/ATO-2026-007/doc-sync` 推到 origin 同名分支作为备份与审阅入口；main 合并延后，等 ATO-2026-005 的 hiring 用户文档补齐（ATO-2026-008）或人类 Owner 另行决定后再 fast-forward。
Why: 本地 main = origin/main(ffd0e48) + 0be8ce4（ATO-2026-005 hiring，已关闭、测试通过），但 005 的用户文档（README/playbook/FAQ）未同步且 005 自己未 push。推 main 会连带公开 005 及其未文档化能力，超出本 Mission 的批准边界；人类 Owner 2026-12-02 在会话中选择「先不推 main，只推分支备份」。
Alternatives:
1. 005 与 007 一起 push main：一次公开两个已关闭 Mission，但先公开未文档化能力；不采用。
2. rebase 到 origin/main 只推 007：会丢掉 005 上下文、破坏 doc-sync 对 0be8ce4 的引用，且 005 后续需再次 rebase；不采用。
3. 等 005 的会话先推：不可控；不采用。
Tradeoffs / risks: origin/main 暂不含 DOC-SYNC；分支备份可能过期；远程分支 `mission/ATO-2026-007/doc-sync` 是公开可见的（public repo），但它是分支不是 main，可随时删除；005 文档补齐后需要把 007 rebase 到新 main 再推。
Affected paths: 仅远端分支 `mission/ATO-2026-007/doc-sync`；`main` 不变。
Tests: 推分支后 `git ls-remote origin refs/heads/mission/ATO-2026-007/doc-sync` 与本地 HEAD 一致；本地 main 仍为 0be8ce4。
Target release: 0.4.x 协议更新，不改版本号。
Owner actions: 人类 Owner 2026-12-02 选择「先不推 main，只推分支备份」；ORCH-01 执行并记录。
```
