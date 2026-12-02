# DOC-SYNC {{DOC_SYNC_ID}}

```text
[TEAM=][TYPE=DOC-SYNC]
Mission:
MR / PR:
Base -> Head:
Tier: full | one-line | reduced
Files changed:
```

| ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by |
|---|---|---|---|---|---|---|---|
| D1 | User entry | README.md#5-分钟上手 | SKILL.md:64-74 | changed | README.md:13 | PM+DEV | REV |
| D2 | Usage doc | docs/faq.md Q5 | none | unchanged | behavior equivalent, diff: x.py:12-20 | PM | REV |
| D3 | Protocol | skills/agent-mission-team/SKILL.md:36-50 | SKILL.md:36-50 | added | `commit <sha>` | DEV | REV |

```text
Signed (PM / Discovery): checked N rows, including X unchanged — <date>
Signed (DEV / Parent Developer): checked N rows — <date>
Reviewed (REV): APPROVE | REVISE — sampled D1, D2
Owner-Agent: recorded — <id/link>
```

Rules: keep all eight columns; `Action` is only `changed`, `unchanged`, `added`, or `removed`; every row needs a link or a checkable reason; the example rows above (D1 `changed`, D2 `unchanged`, D3 `added`) exist so a copied row has a reference shape. Save the full matrix as `missions/<id>/evidence/DOC-SYNC-00x.md` and put a 5–10 line summary plus the link in the MR/PR description.

## Not covered
