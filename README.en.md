# Agent Mission Team

**One approval. One Agent. Visible Loops.**

A Git-native protocol for trusted autonomous delivery. Write down what will be delivered, what counts as done, where the boundaries are, and when the Agent must come back — a **Delivery Contract** approved once. Then **one main Agent**, in one shared context, delivers it in **Loops**: each Loop has a checkable `Done when`, in-session progress broadcasts, PASS/FAIL, and evidence. Decisions and evidence stay in Git.

`v0.9.2` · MIT · zero runtime · DSH / CodeBuddy / Codex

- **One main Agent by default.** No role-per-agent org chart. Owner-Agent, Steward, Discovery, Review and Developer become stage checkpoints in the same context.
- **Approve once.** The Contract carries the deliverable and definition of done, allowed/forbidden paths, non-goals, acceptance commands, language, autonomy, timebox, and stop-and-ask conditions. After approval, routine choices are decided with the smallest safe change and recorded — no repeated questions.
- **Loop delivery.** Every Loop has one goal and one checkable `Done when`. Broadcast start, checkpoints and end; derive an ETA range from completed Loops; when the timebox is reached or the same check keeps failing, stop and return done / blocked at / next options.
- **Subagents are the exception.** Delegation Gate: context isolation, independent checkable work, net time saved. Purposes are only `explore`, `implement`, `review`; default zero, depth one.
- **Legacy team shape stays valid.** `execution.mode: team` and old manifests still validate; they are no longer the default.
- **Executable checks.** `validate_mission.py` validates the manifest; `check_delivery.py` fails when changed files leave the approved scope, product files change before approval, or a closed Mission still has a Loop that is not PASS or has no evidence.

- **Issue-first memory (v0.9)** — if the target project has a GitHub/GitLab remote, the Issue body is the Delivery Contract, its comments are Loop/Decision/evidence, and PR/MR + CI are code and acceptance. A new session resumes from the Issue, latest comments, PR/MR and CI. No remote = local `missions/`. Record `memory.backend` and `memory.issue` in `mission.json`.

```bash
npx -y github:OOOm/agent-mission-team install --profile ato-demo
dsh --profile ato-demo --dump-config | grep agent-mission-team-skills

npx -y github:OOOm/agent-mission-team update --profile ato-demo
```

The `agent-mission-team-skills` row confirms the install. Requires DSH `^0.2.3-alpha.2 || ^0.3.0-rc.2 || ^0.4.0-alpha.1`.

[Quickstart](docs/quickstart.md) · [FAQ](docs/faq.md) · [Playbook](https://ooom.github.io/agent-mission-team/playbook.html)

## A solo Mission in 30 seconds

1. **Intake** — read `DELIVERY-PROFILE.md`, `missions/WORK-INDEX.md`, branch and CI; write a one-line dedup verdict yourself.
2. **Delivery Contract** — `mission.json` + `DELIVERY_CONTRACT.md`: deliverable and done-when, acceptance commands, allowed/forbidden paths, non-goals, language, autonomy, `timebox_minutes`, `max_attempts`, and **when you must come back to ask**.
3. **One approval** — the user nods once; scope, language and permissions are not confirmed separately afterwards.
4. **Loop** — `L1 reproduce → L2 fix → L3 evidence/DOC-SYNC`. Broadcast start, checkpoints and end; PASS moves on, FAIL retries at most `max_attempts` times and then stops.
5. **Close** — evidence, `LOOP-LOG.md`, DOC-SYNC, a WORK-INDEX row, plus done / blocked / residual risk.

```text
[Loop 2/3] Fix retry race — Done when: pytest tests/test_retry.py -q passes — ETA 10 min
[Loop 2/3] checkpoint: new test is green → running full regression (4 min elapsed)
[Loop 2/3] PASS — evidence: tests/test_retry.py::test_retry_waits — 8 min — next: Loop 3/3 evidence and DOC-SYNC
```

Progress is a **broadcast; it needs no reply**. The user is interrupted only for: a scope change, an irreversible/public/credential-touching action, the timebox being reached, or the same acceptance check failing `max_attempts` times. Everything else: choose the smallest safe default, record the assumption, continue.

## Executable boundaries

- `skills/agent-mission-team/scripts/validate_mission.py` — structural validator for scope, approval, autonomy, `execution` (mode, timebox, attempts, loop log, delegations), and legacy team/flow/hiring gates.
- `skills/agent-mission-team/scripts/check_delivery.py` — deterministic delivery check: diff outside `allowed_paths` or inside `forbidden_paths`, product changes before contract approval, a closed Mission with a non-PASS Loop or no evidence → exit non-zero.
- `npm test` / CI and `quality_gates.commands` remain the judge of "done". A Skill is a prompt layer; hard enforcement comes from host sandboxing, approvals and CI. Markdown states intent; it is not evidence.

## What it is not for

1. Teams that only want more agents running in parallel without approval: v0.8 is one main Agent; subagents only isolate context. It is not a scheduler.
2. Local projects with no Git host, Issue/PR or CI: half the evidence chain is missing.
3. One-off questions or edits the user wants done directly.
4. Compliance certification, audit reports or SLAs.

## Installing other ways

- Local directory: `dsh plugin --profile ato-demo add ./`.
- Pack first: `npm pack`, then `dsh plugin --profile ato-demo add ./dsh-agent-mission-team-0.9.2.tgz`.
- CodeBuddy: `codebuddy plugin marketplace add OOOm/agent-mission-team`, then `codebuddy plugin install agent-mission-team@agent-mission-team --scope project`. `/agents` shows one optional read-only `mission-reviewer`.
- Codex: `cp -R skills/agent-mission-team <repo>/.agents/skills/` (example; consult the client's docs).

## Repository layout

```text
agent-mission-team/
├── skills/agent-mission-team/
│   ├── SKILL.md                     # contract → Loop → Delegation Gate → hard boundaries
│   ├── references/                  # loop-delivery.md is the v0.8 core; read the rest on demand
│   ├── assets/templates/            # DELIVERY_CONTRACT / LOOP_LOG / DECISION / EVIDENCE …
│   ├── assets/examples/solo-mission.json
│   ├── evals/                       # trigger and output fixtures (no model results recorded yet)
│   └── scripts/                     # validate / check_delivery / init / unit tests
├── agents/mission-reviewer.md       # the only remaining Agent: optional read-only fresh-context reviewer
├── bin/ scripts/                    # npx entry, package checks, CodeBuddy installer
├── docs/                            # quickstart / faq / playbook / releasing / index
├── missions/                        # historical Mission records (v0.7 and older)
├── research/                        # internal: v0.8 plan, learning path (not shipped)
└── DELIVERY-PROFILE.md / CONTRIBUTING.md / CHANGELOG.md
```

## Contributing and license

- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [LICENSE](LICENSE) (MIT)
- Package checks: `npm test` (= `python3 scripts/check_package.py` + `unittest discover`) and `npm pack --dry-run`.
