# DOC-SYNC

DOC-SYNC is a merge gate: before any merge into the target branch, and per MR/PR, the product manager (Discovery lane) and the Parent Developer judge every reader-facing doc against the same code diff, Review counter-checks the result, and the Owner-Agent records it. The record is a matrix, not a narrative.

## Where it sits

```text
5 Deliver → 6 Verify → 7 Integrate
                        ├─ 0. DOC-SYNC   (this gate, per MR/PR)
                        ├─ 1. merge
                        └─ 2. post-merge verification on the target branch
→ 8 Close
```

It is not a ninth stage and it does not replace Review or CI. It runs inside Integrate, after Verify APPROVE and a green pipeline, before the merge or push. The unit is the MR/PR, not the Mission: a Mission with three MR/PRs records three times, and a docs-only MR/PR still records one row. A hire's deliverable that contains reader-visible changes is folded into the matrix by whoever lands it (normally the Parent Developer); a hire never opens or signs a row.

When a platform integrates by direct push instead of a pull/merge request, treat the push as the merge and the change set as the MR/PR; the matrix still goes to Mission evidence and the summary goes into the push/commit description.

## Who does what

| Role | Must do | Must not |
|---|---|---|
| Product manager (Discovery lane) | Read the diff for "which reader sees what change"; list the affected docs and anchors; judge whether each "change / no change" reason holds; check commands, terms, and promises against the evidence; sign PM | Judge whether the technical behavior is correct; change code or protocol semantics; sign "no impact" on the developer's behalf; write "fix later" without an owner and trigger |
| Parent Developer (DEV) | Give the diff list (path + line + behavior delta); list command, parameter, output, field, packaging, and version changes; update the docs in the same MR/PR (single writer); run the checks and paste the output; sign DEV | Label a behavior change "no doc impact" by itself; document work that is planned but not implemented; widen scope; sign reader impact on the PM's behalf |
| Review (REV) | Counter-check independently from the diff: sample at least one unchanged and one changed or added row and demand the `path:line`; confirm every row has a link or a reason; run `check_package.py` and `npm pack --dry-run`; give APPROVE or REVISE | Make product tradeoffs for the PM; change the implementation; approve a row it wrote itself |
| Owner-Agent | Confirm the MR/PR has a DOC-SYNC summary and an evidence link; record `DOC-SYNC` and the link; merge only when the record exists; route a missing row back to the lanes | Fill the matrix; edit docs; sign for either side; treat verbal agreement as a record |

Two signers are mandatory because they hold different knowledge: the developer knows what changed, the product manager knows who reads it and what the docs promised. A single signer always degrades into implementation notes (the protocol moves, no reader notices) or a wish list (the docs promise what the code does not do).

## When it runs

Must run (the change lands on a surface a reader can observe):

1. Command, parameter, environment variable, output, error message, or exit code.
2. Behavior, boundary, default, security, or permission model.
3. Install, upgrade, distribution shape, profile, source, tarball, tag, or nightly.
4. Schema, fields, or validation rules (a manifest passes or fails).
5. Copy, terminology, role names, lane names, or protocol tokens.
6. Directory moves, package allowlists, docs site structure, or anchors.
7. Version numbers, release boundaries, or `CHANGELOG` classification.
8. Examples, templates, or Agent role prompts (people copy them whole).
9. New or changed external promises, compatibility, or prerequisites.

One row is enough (no doc change, but write the reason):

- pure internal refactor with identical input, output, and error behavior (point at the hunk);
- tests, comments, or internal variable names only;
- CI internals that do not change user commands or artifacts;
- dependency upgrades with no user-visible impact;
- changes under `missions/` or `research/` (the former is gitignored, the latter is not shipped);
- docs-only changes (still run the link and packaging checks).

When in doubt, treat it as must-run. "Probably no impact" is not a one-line reason.

## Where to look

Scan with `git ls-files` and `git grep`; this table is a starting point, not the full list.

| Category | Examples in this repository | What trips it |
|---|---|---|
| User entry | `README.md`, `README.en.md`, `docs/index.html` | positioning, first-screen commands, prerequisites, distribution shape, non-goals, any public number; Chinese and English must agree |
| Usage docs | `docs/quickstart.md`, `docs/faq.md`, `docs/releasing.md` | steps, commands, failure and degradation paths, upgrade and version behavior |
| Host adapters | `docs/playbook.html` §08, `agents/mission-*.md`, `.codebuddy-plugin/`, `scripts/install_codebuddy.py`, `locale/*.json` | host capability, install path, Agent role boundaries, plugin metadata |
| Protocol and templates | `SKILL.md`, `references/*.md`, `references/mission.schema.json`, `assets/templates/*`, `CONTRIBUTING.md`, `SECURITY.md` | lifecycle, roles, events, gates, field rules, contribution and security boundaries |
| Examples and Agents | `assets/examples/minimal-mission.json`, `assets/roles/*.md`, `agents/*.md` | field additions, role duties, prompt constraints; examples must still pass the validator |
| Packaging and version | `package.json`, `docs/releasing.md`, the README tarball name, `CHANGELOG` sections | version, packed file list, engines, release steps, size of the packed `docs/` |
| Change log | `CHANGELOG.md` | any user-visible change: one line each, with commit, under the right version and heading |

Terminology is a global constraint: change one word and `git grep` the whole repository, not just one category.

## Acceptable "no change" reasons

These four are valid when written so Review can falsify them:

1. Behavior equivalent: point at the hunk and state that input, output, and errors are unchanged.
2. The docs do not promise this layer: name the doc that owns it, or state it is out of scope (`research/`, `missions/`).
3. An authoritative description already exists and still holds: give `file:line` and let Review re-read it.
4. Registered deferral: non-user-visible items only, with an owner, a trigger, and where it lives. A user-visible item is never deferred past the merge.

These are lazy and Review returns REVISE immediately: "no impact", "it is a small change", "the docs are already current", "fix everything in one pass later", "the README does not need it", "the PM said so", "same as the last Mission"; a conclusion without a file, line, or hunk; a reason copied from the row above; an empty cell.

If the content is correct but a version number or anchor moved, still record "confirmed, no change needed (`file:line`)"; never leave the row blank.

## The matrix

Template: `assets/templates/DOC_SYNC.md`. Eight columns, none dropped:

`ID | Category | Doc and anchor | Triggering diff (path:line) | Action | Evidence (link or reason) | Author | Checked by`

- `Action` is one of `changed`, `unchanged`, `added`, `removed`.
- Every row carries a link or a checkable reason.
- Evidence for `changed` is the file line after the change or the commit; for `unchanged` it is the diff hunk or `git grep` output; for a command change it is the command plus the expected output.
- Sign-off: PM and DEV each state how many rows they checked and how many were unchanged; Review states APPROVE or REVISE plus the sampled row IDs.

Where it lives: the full matrix goes to `missions/<id>/evidence/DOC-SYNC-00x.md`. The MR/PR description carries a 5–10 line summary plus a link. `missions/` is gitignored, so the matrix cannot live only there; if the MR/PR description is the only durable place, paste the summary rows and the link into it.

## Tiers

- Full matrix: Shaped and Governed work, and anything that touches a public promise.
- One-line: A0 and Fast Lane work; one row plus the reason the other categories are not affected.
- Reduced (2–3 rows): at most two files and no reader-visible behavior; one row per affected category plus a closing reason. Any uncertainty cancels the reduction.

A public promise always uses the full matrix, even for a two-file change.

Review never counts rows. It only asks whether anything is missing and whether each reason is falsifiable. An all-"unchanged" matrix across several Missions means the trigger list is too narrow, not that the gate works.

## Counter-check

Review runs these from the diff, never from the matrix:

1. Every row has a link or a falsifiable reason. Empty rows, "no impact", and "fix later" are a REVISE.
2. Sample at least one `unchanged` and one `changed`/`added` row; demand the `path:line` or the commit on the spot. If the author cannot point at it, REVISE.
3. Take two random rows and reverse-check against `git diff --name-status main...HEAD`: every file in the diff has a row, and the matrix has no changed or added row without a diff hunk.
4. Forbidden paths are untouched: `git status --porcelain locale package.json scripts/check_package.py skills/agent-mission-team/scripts skills/agent-mission-team/references/mission.schema.json .codebuddy-plugin .github` must be empty.
5. The release condition reads the same in four places: `references/git-workflow.md` merge conditions, `references/operating-model.md` merge authority, `docs/playbook.html` hard gate, and `README.md` plus `README.en.md`.
6. Structure intact: `python3 scripts/check_package.py` ends in `OK`, no broken playbook anchor, and `agents/*.md` is still four files.

## Boundaries and known gaps

- No new manifest field, no new script, no new CI step. `mission.schema.json` and `validate_mission.py` reject unknown fields; this gate is protocol text, one template, and the existing checks.
- Record fields are `EVIDENCE.md` (`Doc sync:`) and `VERIFY_PLAN.md` (`DOC-SYNC required:` / `Doc impact matrix (recorded at merge):`), plus this matrix.
- Known gap: commit `0be8ce4` added the hire protocol without any reader-facing docs (no `README`, `docs/*`, or `CHANGELOG` hit). This reference does not fix that gap; the follow-up doc-completion Mission (suggested id ATO-2026-008) is not chartered yet, and the gap is recorded as one factual `CHANGELOG` line.
- Residual, out of scope by decision: `docs/quickstart.md`, `docs/index.html`, and `locale/*.json` are not updated by the DOC-SYNC change itself; they lie outside the approved allowed paths.
- The gate is not a runtime. A missing matrix is caught by Review and the Owner-Agent, not by a machine check; the mechanical items (tarball name, anchors, packed list) stay with `scripts/check_package.py`.
