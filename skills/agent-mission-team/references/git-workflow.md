# Git Workflow

## Provider mapping

| Capability | GitLab | GitHub |
|---|---|---|
| Issue | Issue | Issue |
| Change request | Merge Request | Pull Request |
| Team status | Scoped labels | Labels |
| Mission hierarchy | Epic / Issues | Issue / Sub-issues / Projects |
| CI | GitLab CI/CD | GitHub Actions |
| Ownership | CODEOWNERS | CODEOWNERS |
| Protection | Protected Branches | Rulesets |
| Merge queue | Merge Trains | Merge Queue |
| Release | Releases | Releases |

## Branching

Use one branch per Issue unless the approved manifest says otherwise:

```text
mission/<mission-id>/<issue>-<slug>
```

Developer Sub-Agents use isolated worktrees or private branches. The Parent Developer owns the branch that becomes the external MR/PR.

## Comment protocol

```text
[MISSION=<id>][TEAM=<team>][TYPE=<type>][AGENT=<id>]
```

Types: `ASSIGN`, `ACK`, `PRODUCT-BRIEF`, `PACKET-READY`, `DECISION`, `VERIFY-PLAN`, `BLOCKED`, `IMPLEMENTATION`, `RESULT`, `EVIDENCE`, `REVIEW`, `OWNER-APPROVAL`, `MERGE`, `DOC-SYNC`, `DONE`. Use the same hyphenated spellings in templates, comments, and labels.

## Required links

Every implementation should link:

- Mission issue
- Issue being solved
- Decision ID
- Implementation Packet
- MR/PR
- CI evidence
- DOC-SYNC record (matrix or MR/PR summary)

## Merge conditions

- scope matches the Mission;
- Review approved;
- required checks passed;
- no unresolved blocking comment;
- approval envelope permits merge;
- DOC-SYNC recorded (for direct pushes, the change set counts as the MR/PR), and every matrix row has a link or a falsifiable reason;
- post-merge verification command is defined.

After merge, verify the integrated target branch. Do not infer success from PR checks alone.
