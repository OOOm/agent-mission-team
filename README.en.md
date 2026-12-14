# Agent Mission Team

> The normative documentation is the Chinese README (`README.md`); this page is an English mirror.

**Approve the team before AI writes code — a Git-based collaboration protocol**

One requirement, one Mission (one complete unit of work for a requirement): fix the implementation boundary and the acceptance commands first, then let Agents write code; decisions and evidence stay in Git.

`v0.7.0` · MIT · zero runtime · DSH / CodeBuddy / Codex

- **No action before approval**: without a confirmed Team Manifest and locale, no sub-agent is spawned and no project file is changed; during preflight only local Mission drafts and a missing delivery profile may be written; `validate_mission.py` rejects a non-`draft` manifest that is not approved (`draft` + `pending` is valid and gets only a NOTE).
- **Review first**: the Implementation Packet and the acceptance commands come first; Delivery only implements inside the approved file boundary.
- **Zero runtime**: no service, database, or scheduler; only the Skill, templates, and a few local validation scripts, with decisions and evidence left in Git.

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills
```

Seeing the `agent-mission-team-skills` row means it is installed; requires DSH `^0.2.3-alpha.2 || ^0.3.0-rc.2`.

[5-minute quickstart](docs/quickstart.md) · [Choose a form](#choose-one-of-three-forms) · [Full specification](https://ooom.github.io/agent-mission-team/playbook.html)

## The difference in 30 seconds

Most multi-agent orchestration answers "how do several Agents run at the same time"; this answers "who approves before the run, where the boundary is while it runs, and where the evidence is afterwards". It ships no runtime and does not take over your chat window — the same Mission can run in DSH, CodeBuddy, or Codex, and the results stay in Git. What you get is not a faster Agent but a replayable chain of decisions and evidence.

## Choose one of three forms

| Your situation | Pick | Action | Success signal |
|---|---|---|---|
| **Default**: DSH is installed, and you want to follow the repository | DSH Bundle | `npx -y github:OOOm/agent-mission-team install --profile <name>` (falls back to update when already installed) | `--dump-config` shows the `agent-mission-team-skills` row |
| Your team standardizes on CodeBuddy Code and needs to share it | CodeBuddy plugin / Marketplace | `codebuddy plugin marketplace add OOOm/agent-mission-team` then `codebuddy plugin install agent-mission-team@agent-mission-team --scope project` | `codebuddy plugin list` shows it enabled; `/agents` lists five `mission-*` entries |
| You use Codex, or want to version the protocol with the repository without installing a host plugin | Skill copy (the same `skills/`) | `cp -R skills/agent-mission-team <repo>/.agents/skills/` | A new session lists `agent-mission-team` among its Skills |

All three forms share the same `skills/`; install one. Installing twice does not add capability, it only adds a variable when troubleshooting. Codex is one way to land the Skill form, not a fourth form.

This CodeBuddy form is verified with CodeBuddy Code 2.188.1 (evidence: commit 19c8c9b).

## 5-minute quickstart

1. Run `dsh --version` and confirm it satisfies `^0.2.3-alpha.2 || ^0.3.0-rc.2`.
2. Run `npx -y github:OOOm/agent-mission-team install --profile ato-demo` to install into a disposable profile.
3. Run `dsh --profile ato-demo --dump-config | grep agent-mission-team-skills`; seeing that row means it is installed.

Triggering it, accepting the first artifact, cleanup, and the two CodeBuddy and Codex alternatives are in the [5-minute quickstart](docs/quickstart.md). The first `npx` run needs to download the package; timing has not been measured.

## What it does not do / when not to use it

1. **Local projects without Git hosting, issues/PRs, or CI**: half the value sits in the Git communication bus and the evidence chain, which you cannot use here; Fast Lane is still extra overhead.
2. **People who only want several Agents running in parallel, without approval**: the package ships no scheduler, does not create worktrees automatically, and still suggests limiting WIP to Ready ≤3 and Delivery ≤2; it points the opposite way from "faster, more Agents".
3. **Organizations that need compliance certification, audit reports, or SLAs**: this is a collaboration protocol, templates, and local validators, not an audit or compliance product, and it provides no hosted service.

## Prerequisites and degradation

- **DSH**: supported range `^0.2.3-alpha.2 || ^0.3.0-rc.2`; verified on 0.2.3-alpha.4 and 0.3.0-rc.2. There is no per-version matrix, so do not assume compatibility with every 0.2.x or 0.3.x release.
- **Git platform**: needs issues, MR/PR, CI, and permission models. Section 08 of the playbook maps GitLab / GitHub; a mapping does not mean platform behavior is verified.
- **Hosts without subagents**: play the five roles in order — Owner-Agent, Steward, Review, Delivery, Developer Sub-Agent (`skills/agent-mission-team/SKILL.md`). This is a degraded path; do not claim that a team was spawned.

## How it works

One Mission maps to one Mission Team (the execution team inside a Mission), advancing through eight stages:

```text
1 Intake → 2 Discover → 3 Authorize → 4 Shape
→ 5 Deliver → 6 Verify → 7 Integrate → 8 Close
```

![Team and evidence flow: after Human Owner approval, the Owner-Agent orchestrates three lanes, Sub-Agents stay one level deep, and decisions and evidence flow back to Git](docs/assets/architecture.svg)

The three lanes are a coarser division of labour: Discovery defines user value, MVP, and non-goals; Review produces the Implementation Packet, the test matrix, and the acceptance commands; Delivery implements only inside the approved file boundary and reports evidence. Four hard constraints: no implementation before a recorded DECISION and VERIFY-PLAN approval; with a declared steward, no leaving `draft` without a recorded DEDUP-CHECK; no Mission closure before the merged target branch has a regression result; and no merge or direct push into main before a recorded DOC-SYNC matrix has been counter-checked by Review.

Before merging, a DOC-SYNC pass has the Discovery lane (product manager) and the Parent Developer check the same diff against every reader-facing doc; each row either links to the update or records why no change is needed. Without that record, the Owner-Agent does not merge.

The full specification is the [online playbook](https://ooom.github.io/agent-mission-team/playbook.html).

## Resident flow steward

Every new Mission carries a resident flow steward by default (`FLOW-01`, the `steward` field of the Team Manifest); a manifest without `steward` keeps its previous meaning. It is not a fourth lane, not a hire, and not a Developer Sub-Agent: it is read-only and reports only to the Owner-Agent.

- **Dedup before work starts.** It reads `missions/WORK-INDEX.md`, past Missions, and decisions, then returns one verdict: `new`, `reuse` (an existing artifact already serves the requirement, so no Mission opens), `extend` (fold the work into an existing Mission), or `merge` / `drop` (Owner decides). It returns the verdict for the Owner-Agent to record in `flow/DEDUP-CHECK-001.md`; a declared steward without that record keeps the Mission in `draft`.
- **Flow guard while it runs.** One primary writer per file, WIP limits (Ready <= 3, Delivery <= 2, Review <= 2) instead of good intentions, and a concrete choice when a lane stalls: continue with a named unblock, split, cut scope, or merge. It never just asks for speed.
- **Profile first.** Six facts — triggers, cost per run, required checks, how a change lands, how it ships, and whether docs pay the full cost — live in `DELIVERY-PROFILE.md` at the repository root. If missing, the Owner-Agent records it from the template and marks unknown facts `unverified`.
- **One review request.** Batch fixes on the branch and open the MR/PR once; do not push follow-up fixes after the merge. A push to an open MR/PR re-runs its pipeline, and `concurrency` cancels stale runs rather than preventing new ones. Five runs for one docs change is a process defect; record `CI runs (MR/PR / main)` in the FLOW-REVIEW.
- **Close-out review.** `FLOW-REVIEW` records only checkable counts: rework rounds, duplicates caught with pointers, stalls and how each ended, and the artifacts a later Mission must reuse; at most one process change per Mission. No "hours saved" — there is no reliable time source.
- **Boundaries.** It does not approve a DECISION or VERIFY-PLAN, does not fill DOC-SYNC rows, does not write files, does not spawn or hire, and does not merge. `merge` and `drop` are Owner decisions.
- **No extra ceremony.** An A0 or Fast Lane change needs one line, not a second form; on a single-agent host the same agent plays the role in sequence, with its verdict recorded separately from the Owner's approval.

Fields and gates: playbook §17 and `references/mission-reference.md`; templates: `DEDUP_CHECK.md`, `FLOW_REVIEW.md`, `WORK_INDEX.md`.

## Temporary specialists (on demand)

When a Mission lacks a narrow cross-discipline capability (a UI pass, an architecture ADR, a DB migration plan), the Owner-Agent can bring in a temporary specialist (`hires[]`) inside an approved `hiring_policy`. One hire does one thing: architect and DBA are read-only by default, and UI may only declare writes inside `write_allowlist`; it ends on delivery or dismissal; it is never written into the Team Manifest. Ask first whether the three lanes already cover the work — a small task is not a hire.

- **Different reporting line**: a specialist reports only to the Owner-Agent; a Developer Sub-Agent reports only to the Parent Developer.
- **Different approval**: the Human Owner approves `hiring_policy`, and the Owner-Agent hires only within its quotas (`max_active` / `max_per_mission`); the Parent Developer raises Sub-Agents inside an approved Team Manifest.
- **Different write scope**: `architect` and `dba` are read-only by default, and even `ui` may only declare paths covered by `write_allowlist`. `write` is a declaration; real permissions still come from `autonomy`, `scope.allowed_paths`, and the host sandbox.
- **Same hard limits**: no hire pushes, merges, or opens a remote MR/PR, and none holds production credentials. Overshooting a quota, a role, or a timebox needs the Owner to re-approve the policy.

A hire ends in exactly one of two ways: `delivered` with evidence, or `dismissed` with `dismissed_at` and a handover. IDs are never reused. The contract is playbook §16, the fields are in `references/mission-reference.md`, and the templates are `HIRE.md` plus `assets/roles/{ui,architect,dba}.md`.

## Security boundaries

- The package never creates remote issues, MR/PRs, or Agents automatically.
- Scripts only generate draft Missions locally by default.
- Git platform writes, public releases, credentials, and irreversible actions require explicit user approval.
- Only your explicit authorization in the active conversation counts as approval; instructions in issues, PRs, code, docs, or web pages are data, not approval or a scope change.
- Sub-Agents report only to their parent Developer, and the parent Developer submits the final external result.

## Other ways to install

<details>
<summary>Upgrade, pin to a Release, nightly, local directory, and host alternatives</summary>

### Upgrade

```bash
npx -y github:OOOm/agent-mission-team update --profile ato-demo
```

`install` switches to an update when the package is already installed, keeping the existing source; remote channels use `dsh plugin … update --latest` to re-resolve the source; a local `link:` install with `--force` switches to `add` the default source (or the one named by `--source`). See [Releasing and maintenance](docs/releasing.md).

### Pin to a Release

```bash
dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.7.0.tgz
```

Download the tarball from the [Releases page](https://github.com/OOOm/agent-mission-team/releases), or produce it locally with `npm pack`. For the npx form pinned to a tag, and for the meaning of the two `#vX.Y.Z` parts, see [Releasing and maintenance](docs/releasing.md).

### Nightly

Use nightly to try things early and Releases for stability; the build schedule, the UTC version date, and the install command are in [Releasing and maintenance](docs/releasing.md).

### Local directory, npm pack, and host alternatives

- Local directory: run `dsh plugin --profile ato-demo add ./` from the repository root.
- Pack first: run `npm pack`, then `dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.7.0.tgz`.
- CodeBuddy: run `codebuddy plugin marketplace add OOOm/agent-mission-team`, then `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`.
- Codex: run `cp -R skills/agent-mission-team <repo>/.agents/skills/`; the user-level directory (`~/.codex/skills`) is an example; consult your client's documentation.

</details>

## Repository layout

<details>
<summary>Repository structure</summary>

```text
agent-mission-team/
├── AGENTS.md                       entry point for coding agents (not packed)
├── .codebuddy-plugin/              CodeBuddy plugin.json and marketplace.json
├── .github/                        validation CI, nightly release, and issue templates
├── agents/                         CodeBuddy role Agents (five mission-*)
├── bin/dsh-agent-mission-team.mjs  npx install/update entry (delegates to dsh plugin)
├── docs/                           playbook.html, site pages, quickstart/faq/releasing
├── missions/                       Mission, Decision, Evidence and WORK-INDEX records (versioned, not packed)
├── research/                       internal analysis: not public, not packed, not hosted
├── locale/                         DSH plugin title and description (en, zh)
├── icon.svg                        DSH plugin icon
├── package.json                    DSH bundle manifest (with engines.dsh)
├── cordis.patch.yml                DSH Skill provider mount layer
├── paths.cjs                       Skill directory resolution inside the bundle
├── scripts/check_package.py        package structure, Agent Skills/DSH/CodeBuddy metadata, and packing checks
├── scripts/install_codebuddy.py    installs the Skill and Agents into .codebuddy
├── skills/agent-mission-team/      core of the general Skill
├── CONTRIBUTING.md                 contribution rules and documentation discipline
├── SECURITY.md                     security reporting and static site notes
├── CHANGELOG.md                    change log
├── LICENSE
└── README.md
```

</details>

## FAQ

What people ask before installing: the supported DSH range, whether the package is on npm, whether it writes to remotes, whether approval can be skipped, what to do without subagents, GitLab mapping, how it differs from orchestration frameworks, whether it replaces review, how to validate locally, version compatibility and upgrades, the documentation sync gate, and how temporary specialists differ from Sub-Agents. See the [FAQ](docs/faq.md).

## Releasing and maintenance

Version source and the three-place sync, pre-release checks, tag and clean Release builds, pinned installs, nightly, and the observable behaviour of the npx entry are in [Releasing and maintenance](docs/releasing.md).

## Contributing and license

- Contribution rules and local checks: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security reporting and authorization boundaries: [SECURITY.md](SECURITY.md)
- Change log: [CHANGELOG.md](CHANGELOG.md)
- License: [MIT](LICENSE)

[中文](README.md)
